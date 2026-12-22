"""Lokaler Wochenkalender. Alle Layoutkoordinaten in Millimetern."""
import argparse
import csv
import io
import re
import tempfile
from datetime import date, timedelta
from pathlib import Path

import pymupdf as pdf
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
MM = 72 / 25.4
MONTHS = "Jänner Februar März April Mai Juni Juli August September Oktober November Dezember".split()
DAYS = "Mo Di Mi Do Fr Sa So".split()
INK = (0.075, 0.18, 0.27)
BLUE = (0.025, 0.42, 0.62)
RED = (0.72, 0.22, 0.16)
MUTED = (0.33, 0.4, 0.46)
FONT = ROOT / "font/Silkscreen-Regular.ttf"


def get_styrian_holidays(year: int) -> dict[str, str]:

    holidays = {
        f"{year}-01-01": "Neujahr",
        f"{year}-01-06": "Heilige Drei Könige",
        f"{year}-05-01": "Staatsfeiertag",
        f"{year}-08-15": "Mariä Himmelfahrt",
        f"{year}-10-26": "Nationalfeiertag",
        f"{year}-11-01": "Allerheiligen",
        f"{year}-12-08": "Mariä Empfängnis",
        f"{year}-12-24": "Heiliger Abend",
        f"{year}-12-25": "Christtag",
        f"{year}-12-26": "Stefanitag",
        f"{year}-12-31": "Silvester"
    }

    easter = easter_sunday(year)
    for offset, name in [(0, "Ostersonntag"), (1, "Ostermontag"),
                         (39, "Christi Himmelfahrt"), (49, "Pfingstsonntag"),
                         (50, "Pfingstmontag"), (60, "Fronleichnam")]:
        key = str(easter + timedelta(days=offset))
        holidays[key] = " / ".join(filter(None, (holidays.get(key), name)))

    return holidays


def easter_sunday(year: int) -> date:

    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)

def mondays(year):
    start = date(year, 1, 1)
    current = start - timedelta(days=start.weekday())
    while current <= date(year, 12, 31):
        yield current
        current += timedelta(days=7)


def events(path):
    result = {}
    if not path.exists():
        return result
    if path.stat().st_size > 1_000_000:
        raise ValueError("Terminliste größer als 1 MB")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.reader(stream, strict=True), 1):
            if not row:
                continue
            if len(row) != 2 or not re.fullmatch(r"\d{2}-\d{2}", row[0]):
                raise ValueError(f"{path}, Eintrag {i}: MM-TT,Text erwartet")
            key, value = row
            date.fromisoformat("2000-" + key)
            if len(value) > 1024 or not value.isprintable():
                raise ValueError(f"{path}, Eintrag {i}: ungültiger Text")
            result.setdefault(key, []).extend(s.strip() for s in value.split(":") if s.strip())
    return result


def photo_path(folder, stem):
    paths = [folder / (stem + ext) for ext in (".jpg", ".jpeg", ".png")]
    found = [p for p in paths if p.exists()]
    if len(found) > 1:
        raise ValueError(f"Mehrere Bilder für {stem}")
    if found:
        p = found[0]
        if p.is_symlink() or not p.is_file() or folder.is_symlink():
            raise ValueError(f"Bitte lokale Bilddatei verwenden: {p}")
        return p


def image_bytes(path, fit):
    if path.stat().st_size > 32_000_000:
        raise ValueError(f"{path}: maximal 32 MB")
    with Image.open(path, formats=("JPEG", "PNG")) as im:
        if im.width * im.height > 50_000_000 or max(im.size) > 30000:
            raise ValueError(f"{path}: Bild zu groß")
        im.draft("RGB", (2480, 874))
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA") or "transparency" in im.info:
            rgba = im.convert("RGBA")
            im = Image.new("RGB", im.size, "white")
            im.paste(rgba, mask=rgba.getchannel("A"))
        im = im.convert("RGB")
        if fit == "cover":
            im = ImageOps.fit(im, (2480, 874), Image.Resampling.LANCZOS)
        else:
            im.thumbnail((2480, 874), Image.Resampling.LANCZOS)
        out = io.BytesIO()
        im.info.clear()
        im.save(out, "JPEG", quality=92, subsampling=0)
        return out.getvalue()


def box(*coords):
    return pdf.Rect(*(x * MM for x in coords))


def label(page, x, y, value, size, width, color=INK, bold=False, align=0):
    custom = FONT.is_file()
    name = "Pixel" if custom else ("hebo" if bold else "helv")
    font = FONTS[name]
    if not custom:
        value = value.encode("latin1", "replace").decode("latin1")
    length = font.text_length(value, fontsize=size)
    if length > width * MM:
        size = max(6, size * width * MM / length)
        short = value
        while font.text_length(value, fontsize=size) > width * MM:
            short = short[:-1]
            value = short + "..."
        if short != value:
            print("Gekürzter Eintrag:", value)
    offset = align * (width * MM - font.text_length(value, fontsize=size))
    page.insert_text((x * MM + offset, y * MM), value, fontsize=size, color=color,
                     fontname=name, fontfile=str(FONT) if custom else None)


FONTS = {name: pdf.Font(name) for name in ("helv", "hebo")}
if FONT.is_file():
    FONTS["Pixel"] = pdf.Font(fontfile=str(FONT))


def week(page, start, year, holidays, notes, photo):
    end = start + timedelta(days=6)
    iso = start.isocalendar()
    title = MONTHS[start.month - 1]
    if start.month != end.month:
        if start.year != end.year:
            title += f" {start.year}"
        title += " / " + MONTHS[end.month - 1]
    y = 84 if photo else 20
    label(page, 10.5, y, f"{title} {end.year}", 15, 137, bold=True)
    label(page, 149, y, f"KW {iso.week:02}  /  {iso.year}", 11, 50, BLUE, True, 1)
    for i, name in enumerate(DAYS):
        day = start + timedelta(days=i)
        x = 10.5 + 27 * i
        color = MUTED if day.year != year else (RED if i == 6 else BLUE if i == 5 else INK)
        label(page, x + 1, y + 10, f"{day.day:02}.", 15, 13, color, True)
        label(page, x + 15, y + 10, name, 9, 10, color, True)
        if str(day) in holidays:
            for j, event in enumerate(holidays[str(day)].split(" / ")):
                label(page, x + 1, y + 14 + j * 3.3, event, 7.4, 24.5, RED)
        items = notes.get(day.strftime("%m-%d"), [])
        limit = 7 if photo else 18
        if len(items) > limit:
            raise ValueError(f"{day}: maximal {limit} Termine im gewählten Layout")
        for j, entry in enumerate(items):
            label(page, x + 1, y + 22 + j * 5.5, entry, 8, 24.5)


def read_titles(path):
    if path is None:
        return {}
    if path.stat().st_size > 100_000:
        raise ValueError("Titeldatei größer als 100 kB")
    entries = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, delimiter=";", strict=True)
        if next(rows, []) != ["Seite", "Zeit", "Titel"]:
            raise ValueError("Erwartete Kopfzeile in der Titeldatei: Seite;Zeit;Titel")
        for i, row in enumerate(rows, 2):
            if not row:
                continue
            if len(row) != 3 or not re.fullmatch(r"[0-9]{1,2}", row[0]):
                raise ValueError(f"{path}, Zeile {i}: Seite;Zeit;Titel erwartet")
            number, era, title = int(row[0]), row[1].strip(), row[2].strip()
            if number in entries or number > 54:
                raise ValueError(f"{path}, Zeile {i}: doppelte oder ungültige Seite")
            if len(era) > 60 or len(title) > 140 or not (era+title).isprintable():
                raise ValueError(f"{path}, Zeile {i}: ungültiger oder zu langer Text")
            entries[number] = (era, title)
    return entries


def caption(page, era, title):
    if not title:
        return
    page.draw_rect(box(0, 63, 210, 74), color=None, fill=INK, fill_opacity=.91)
    page.draw_rect(box(9, 66, 10, 71), color=None, fill=(.04, .66, .9))
    label(page, 13, 70, title, 12, 131 if era else 187, (1, 1, 1), True)
    if era:
        label(page, 146, 70, era, 10, 54, (.72, .9, 1), False, 1)


def calendar_pdf(doc, year, folder, fit, titles=None):
    captions = read_titles(titles)
    neon = folder.resolve() == (ROOT / "zeitreise").resolve()
    night = (.027, .048, .11)
    cyan = (.15, .87, .98)
    rose = (1, .21, .53)
    holidays = {}
    for yr in range(year - 1, year + 2):
        holidays.update(get_styrian_holidays(yr))
    notes = events(ROOT / "data/special-dates.csv")
    with pdf.open(str(ROOT / "template/Template.pdf")) as plain, \
            pdf.open(str(ROOT / "template/Foto.pdf")) as photo:
        for n, start in enumerate([None, *mondays(year)]):
            page = doc.new_page(width=210*MM, height=148*MM)
            path = photo_path(folder, f"{n:02}")
            if start:
                page.show_pdf_page(page.rect, photo if path else plain, 0)
            if path and neon:
                page.draw_rect(box(0, 0, 210, 74 if start else 148), color=None, fill=night)
                area = box(0, 8, 210, 64 if start and captions.get(n, ("", ""))[1] else 74)
                page.insert_image(area, stream=image_bytes(path, "contain"))
                if start and n in captions:
                    caption(page, *captions[n])
                if not start:
                    page.draw_rect(box(0, 74, 210, 74.6), color=None, fill=rose)
                    label(page, 11, 86, "CALENDARCREATOR     /     CYBERPUNK EDITION", 9, 184, cyan, True)
                    label(page, 10, 106, "ZEITREISE", 42, 122, (1, 1, 1), True)
                    label(page, 133, 106, str(year), 42, 66, rose, True, 1)
                    label(page, 11, 118, "Von Tesla bis zum James-Webb-Teleskop", 15, 188, (1,1,1))
                    label(page, 11, 136, "1888     /     53 WOCHEN     /     2022", 10, 186, cyan, True)
            elif path:
                area = box(0, 0, 210, 74) if fit == "cover" else box(6, 9, 204, 73)
                if fit == "contain" and captions.get(n, ("", ""))[1]:
                    area = box(6, 9, 204, 62)
                page.insert_image(area, stream=image_bytes(path, fit))
                if n in captions:
                    caption(page, *captions[n])
            if start:
                week(page, start, year, holidays, notes, bool(path))
            elif not (neon and path):
                logo = ROOT / "logo/logo.png"
                if not path and logo.is_file():
                    page.insert_image(box(85, 39, 125, 79), stream=image_bytes(logo, "contain"))
                label(page, 10, 93, "MEIN KALENDER", 13, 190, BLUE, True, .5)
                label(page, 10, 111, str(year), 40, 190, INK, True, .5)


def sheets(count):
    """Erst alle oberen Hälften, dann alle unteren. Paare bleiben zusammen."""
    total = (count + 3) // 4
    for i in range(total):
        top = 2 * i
        bottom = top + 2 * total
        yield (top, bottom), (top + 1, bottom + 1)


def impose(out, source, duplex):
    pairs = sheets(len(source)) if duplex else (
        ((n, n + 1),) for n in range(0, len(source), 2))
    for sheet in pairs:
        for back, indices in enumerate(sheet):
            page = out.new_page(width=210*MM, height=297*MM)
            for slot, idx in enumerate(indices):
                y = 148.5 * slot + .25
                if idx < len(source):
                    page.show_pdf_page(box(0, y, 210, y + 148), source, idx,
                                       rotate=180 if back else 0)
            for x in (4, 201):
                page.draw_line((x*MM, 148.5*MM), ((x+5)*MM, 148.5*MM), width=.45)
    if duplex:
        out.xref_set_key(out.pdf_catalog(), "ViewerPreferences",
                         "<</Duplex/DuplexFlipLongEdge/PrintScaling/None>>")


def generate(year, folder, fit, output, titles=None):
    output.mkdir(exist_ok=True, parents=True)
    prefix = f"Mein_Kalender_{year}_"
    with tempfile.TemporaryDirectory(dir=output) as temp, pdf.open() as doc:
        dest = Path(temp)
        calendar_pdf(doc, year, folder, fit, titles)
        doc.save(str(dest / (prefix + "A5.pdf")), deflate=True)
        for suffix, duplex in [("A4", False), ("A4_Duplex", True)]:
            with pdf.open() as out:
                impose(out, doc, duplex)
                out.save(str(dest / (prefix + suffix + ".pdf")), deflate=True)
        for path in sorted(dest.glob("*.pdf")):
            print(path.replace(output / path.name))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2027, help="Kalenderjahr (Standard 2027)")
    parser.add_argument("--images", type=Path, default=ROOT / "bilder")
    parser.add_argument("--fit", choices=["cover", "contain"], default="cover")
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    parser.add_argument("--titles", nargs="?", type=Path, const=ROOT / "data/titles.csv",
                        help="Bildtitel aus data/titles.csv oder eigener CSV einblenden")
    parser.add_argument("--zeitreise", action="store_true", help="Cyberpunk-Serie 2027 mit Bildern und Titeln")
    args = parser.parse_args()
    if args.zeitreise:
        if args.year != 2027:
            parser.error("Die Zeitreise ist für 2027 angelegt")
        args.images = ROOT / "zeitreise"
        args.titles = args.titles or ROOT / "data/titles.csv"
        if args.output == ROOT / "output":
            args.output /= "Zeitreise"
    if not 1583 <= args.year <= 9998:
        parser.error("Jahr zwischen 1583 und 9998 wählen")
    if not args.images.is_dir():
        parser.error(f"Bildordner fehlt: {args.images}")
    try:
        generate(args.year, args.images, args.fit, args.output, args.titles)
    except (OSError, ValueError, RuntimeError, csv.Error, Image.DecompressionBombError) as exc:
        parser.error(str(exc))
