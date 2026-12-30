# Μετρό Θεσσαλονίκης τώρα

Ανεπίσημη σελίδα που διαβάζει κάθε μισή ώρα την ανακοίνωση λειτουργίας του thessmetro.gr. Ανοίγει χωρίς λογαριασμό.

## Πώς ανεβαίνει (μία φορά, από υπολογιστή)

1. Φτιάξε λογαριασμό στο github.com και πάτα **New repository**. Όνομα `metro-skg`, επιλογή **Public**, και **Create repository**.
2. Πάτα **uploading an existing file** και σύρε μέσα αυτά τα έξι αρχεία: `index.html`, `status.json`, `update.py`, `manifest.webmanifest`, `icon.png`, `README.md`. Πάτα **Commit changes**.
3. Πήγαινε **Settings → Pages** και στο **Source** διάλεξε **GitHub Actions**.
4. Στην καρτέλα **Code** πάτα **Add file → Create new file**. Γράψε για όνομα ακριβώς `.github/workflows/update.yml`, επικόλλησε το περιεχόμενο του `update.yml` και πάτα **Commit changes**.
5. Στην καρτέλα **Actions** περίμενε να γίνει πράσινο. Η σελίδα είναι στο `https://ΤΟ-ΟΝΟΜΑ-ΣΟΥ.github.io/metro-skg/`.

Ο κύριος κλάδος πρέπει να λέγεται `main`, που είναι η προεπιλογή.

## Αν κάτι δεν πάει καλά

- **Κόκκινο στο «Διάβασμα του thessmetro.gr»**: το site δεν απάντησε, αρνήθηκε την πρόσβαση ή άλλαξε μορφή. Η σελίδα κρατά τα παλιά στοιχεία και μετά από 3 ώρες γράφει ότι δεν υπάρχει πρόσφατη ενημέρωση.
- **Κόκκινο στο «deploy-pages» ή στο «configure-pages»**: έλεγξε το βήμα 3 και μετά πάτα **Re-run jobs**.
- **Για έλεγχο αμέσως**: Actions → Ενημέρωση κατάστασης → **Run workflow**.
