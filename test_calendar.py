import io
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

import pymupdf as pdf
from PIL import Image
import main as cal


class CalendarTests(unittest.TestCase):
    def test_calendar_cycle(self):
        for year in range(2000, 2400):
            starts = list(cal.mondays(year))
            self.assertEqual(starts[0].weekday(), 0)
            self.assertLessEqual(starts[0], date(year, 1, 1))
            self.assertGreaterEqual(starts[-1] + timedelta(days=6), date(year, 12, 31))
            self.assertEqual((starts[-1]-starts[0]).days, 7*(len(starts)-1))
            n = len(starts) + 1
            order = [side[slot] for slot in (0, 1) for sheet in cal.sheets(n) for side in sheet]
            self.assertEqual(order[:n], list(range(n)))
            self.assertLess(len(order)-n, 4)

    def test_holidays(self):
        self.assertEqual(cal.easter_sunday(2027), date(2027, 3, 28))
        self.assertEqual(cal.get_styrian_holidays(2027)["2027-05-27"], "Fronleichnam")

    def test_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"test.csv"
            p.write_text("02-29,A:B\n02-29,C\n")
            self.assertEqual(cal.events(p)["02-29"], ["A", "B", "C"])
            p.write_text("02-30,Test")
            with self.assertRaises(ValueError):
                cal.events(p)

    def test_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"01.png"
            Image.new("RGB", (20, 40)).save(p, exif=b"Exif\0\0")
            for fit, size in [("cover", (2480,874)), ("contain", (20,40))]:
                with Image.open(io.BytesIO(cal.image_bytes(p, fit))) as im:
                    self.assertEqual(im.size, size)
                    self.assertNotIn("exif", im.info)
            p.write_bytes(b"not an image")
            with self.assertRaises(OSError):
                cal.image_bytes(p, "cover")

    def test_real_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            Image.new("RGB", (120, 80), "green").save(folder/"01.jpg")
            cal.generate(2027, folder, "cover", folder)
            with pdf.open(str(next(folder.glob("*A5.pdf")))) as src, \
                    pdf.open(str(next(folder.glob("*Duplex.pdf")))) as doc:
                self.assertEqual((len(src), len(doc)), (54, 28))
                self.assertTrue(src[1].get_images())
                self.assertFalse(src[2].get_images())
                self.assertIn("KW 53", src[1].get_text())
                self.assertIn("KW 01", src[2].get_text())
                for i, page in enumerate(doc):
                    self.assertAlmostEqual(page.rect.height/cal.MM, 297, places=3)
                    for slot in (0,1):
                        y = slot*148.5
                        clip = cal.box(0, y, 210, y+148.5)
                        idx = i + slot*28
                        expected = src[idx].get_text() if idx < len(src) else ""
                        self.assertEqual(page.get_text(clip=clip), expected)
                        lines = [line for b in page.get_text("dict", clip=clip)["blocks"]
                                 for line in b.get("lines", [])]
                        for line in lines:
                            self.assertAlmostEqual(line["dir"][0], (-1)**i)


if __name__ == "__main__":
    unittest.main()
