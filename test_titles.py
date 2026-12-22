import csv
import tempfile
import unittest
from pathlib import Path

import pymupdf as pdf
from PIL import Image
import main


class TitleTests(unittest.TestCase):
    def test_prompts(self):
        folder = main.ROOT / "prompts"
        with (folder / "prompts.csv").open(encoding="utf-8-sig") as src:
            rows = list(csv.DictReader(src))
        weeks = list(main.mondays(2027))
        self.assertEqual(len(rows), len(weeks))
        self.assertEqual(len({r['prompt'] for r in rows}), 53)
        for n, (r, day) in enumerate(zip(rows, weeks), 1):
            self.assertEqual(r['monday'], day.isoformat())
            self.assertEqual(r['image'], f"{n:02}.png")
            self.assertEqual((folder / f"{n:02}.txt").read_text(encoding="utf8").strip(), r['prompt'])

    def test_all_captions(self):
        titles = main.read_titles(main.ROOT / "data/titles.csv")
        with pdf.open() as doc:
            for n in range(1, 54):
                page = doc.new_page(width=210*main.MM, height=148*main.MM)
                era, title = titles[n]
                main.caption(page, era, title)
                self.assertIn(title, page.get_text())
                self.assertIn(era, page.get_text())

    def test_optional(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            Image.new("RGB", (240, 120), "navy").save(folder/"01.png")
            path = folder / "test.csv"
            path.write_text("Seite;Zeit;Titel\n01;;Probe\n02;163;Solva\n", encoding="utf8")
            for opt in (None, path):
                with pdf.open() as doc:
                    main.calendar_pdf(doc, 2027, folder, "contain", opt)
                    self.assertEqual("Probe" in doc[1].get_text(), opt is not None)
                    self.assertNotIn("Solva", doc[2].get_text())
            with path.open("a") as f:
                f.write("1;;Doppelt\n")
            with self.assertRaises(ValueError):
                main.read_titles(path)
