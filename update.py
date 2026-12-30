#!/usr/bin/env python3
"""Διαβάζει την ανακοίνωση λειτουργίας του thessmetro.gr και γράφει το status.json.
Μόνο βασική Python. Αν η σελίδα δεν διαβαστεί σωστά, δεν αλλάζει τίποτα και βγάζει σφάλμα."""
import json, os, re, sys, time, unicodedata, urllib.request
from datetime import datetime, timedelta
from html import unescape
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

SITE = "https://www.thessmetro.gr/"
API = SITE + "wp-json/wp/v2/posts?per_page=10&_fields=date,link,excerpt"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "status.json")
STATIONS = ["Νέος Σιδηροδρομικός Σταθμός", "Δημοκρατίας", "Βενιζέλου", "Αγίας Σοφίας", "Σιντριβάνι",
            "Πανεπιστήμιο", "Παπάφη", "Ευκλείδης", "Φλέμινγκ", "Ανάληψη", "25ης Μαρτίου", "Βούλγαρη",
            "Νέα Ελβετία", "Νομαρχία", "Καλαμαριά", "Αρετσού", "Νέα Κρήνη", "Μίκρα"]
VOID = {"img", "br", "input", "hr", "meta", "link", "source", "wbr"}


def plain(s):
    s = unicodedata.normalize("NFD", s)
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).upper().split())


def tidy(s):
    return " ".join(unescape(s).split())


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.box, self.title, self.text, self.lifts, self.lift = [], None, "", "", {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if a.get("id") == "eventbox":
            self.box = cls
        if "elevator-status" in cls:
            self.lift = "ektos" not in cls
        name = a.get("data-bs-stationname")
        if name and self.lift is not None:
            self.lifts[tidy(name)] = self.lift
            self.lift = None
        if tag in ("br", "p", "li"):
            self.handle_data(" ")
        if tag not in VOID:
            mark = ("title" if "eventbox-header-operation-name" in cls else
                    "text" if a.get("id") == "collapseEventBody" else
                    "skip" if tag in ("script", "style") else None)
            self.stack.append((tag, mark))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        marks = {m for _, m in self.stack}
        if "skip" in marks:
            return
        if "title" in marks:
            self.title += data
        elif "text" in marks:
            self.text += data


def parse(html):
    p = Page()
    p.feed(html)
    title, text = tidy(p.title), tidy(p.text)
    if p.box is None or not (title or text):
        raise ValueError("Δεν βρέθηκε η ανακοίνωση λειτουργίας. Ίσως άλλαξε η μορφή του thessmetro.gr.")
    level = next((c for c in ("red", "yellow", "green") if c in p.box), "unknown")
    up = plain(title + " " + text)
    closure = bool(re.search(r"ΚΛΕΙΣΤ|ΚΛΕΙΝ|ΚΛΕΙΣ|ΑΝΑΣΤ|ΑΝΑΣΤΟΛ|ΔΙΑΚΟΠ|ΕΚΤΟΣ ΛΕΙΤ|ΕΚΤΟΣ ΥΠΗΡ|ΧΩΡΙΣ ΝΑ ΣΤΑΜΑΤ", up)) and "ΕΠΑΝΑΛΕΙΤ" not in up
    return {"level": level, "title": title, "text": text, "closure": closure,
            "stations": [s for s in STATIONS if plain(s) in up],
            "lifts_out": [n for n, ok in p.lifts.items() if not ok]}


def pick_posts(raw, now):
    out = []
    for p in raw:
        when = datetime.fromisoformat(p["date"]).replace(tzinfo=now.tzinfo)
        text = tidy(re.sub(r"<[^>]+>", " ", p["excerpt"]["rendered"]))
        if now - when < timedelta(days=21) and re.search(r"24ΩΡ|ΔΙΑΚΟΠ|ΚΛΕΙΣΤ|ΑΝΑΣΤ|ΩΡΑΡΙ|ΔΡΟΜΟΛΟΓΙ|ΕΠΑΝΑΛΕΙΤ", plain(text)):
            short = text if len(text) <= 130 else text[:130].rsplit(" ", 1)[0] + "…"
            out.append({"date": p["date"][:10], "text": short, "url": p["link"]})
    return out


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "metro-skg-status/1.0 (unofficial status page)"})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if i == 2:
                raise
            time.sleep(10)


def merge(old, new, posts, now):
    stamp = now.strftime("%Y-%m-%dT%H:%M")
    hist = list(old.get("history", []))
    key = lambda x: (x.get("title"), x.get("text"))
    if not hist or key(hist[0]) != key(new):
        hist.insert(0, {"at": stamp, "level": new["level"], "title": new["title"], "text": new["text"]})
    return {"checked": stamp, **new, "posts": old.get("posts", []) if posts is None else posts, "history": hist[:30]}


def main():
    now = datetime.now(ZoneInfo("Europe/Athens"))
    try:
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    new = parse(get(SITE))
    try:
        posts = pick_posts(json.loads(get(API)), now)
    except Exception as e:
        print("::warning::Δεν διαβάστηκαν οι ανακοινώσεις:", e)
        posts = None
    data = merge(old, new, posts, now)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    same = {k: v for k, v in data.items() if k != "checked"} == {k: v for k, v in old.items() if k != "checked"}
    save = not same or old.get("checked", "")[:10] != data["checked"][:10]
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"save={'yes' if save else 'no'}\n")
    print(data["checked"], data["level"], data["title"], "|", data["text"])


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        sys.exit(f"::error::{e}")
