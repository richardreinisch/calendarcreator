# Calendarcreator

Mit Calendarcreator erstellst du deinen eigenen Tischkalender für ein Jahr deiner Wahl. Das Python-Skript übernimmt deine Termine aus einer CSV-Datei und erzeugt PDFs im A5-Querformat sowie A4-Druckbögen für einseitigen oder doppelseitigen Druck.

Du kannst jede Woche mit einem eigenen Foto gestalten oder den Platz für Notizen nutzen. Für den Kalender brauchst du weder Bilder noch eine KI. Wer ein Thema für die Bilder sucht, findet am Ende der Anleitung den [optionalen Zusatz Zeitreise 2027](#optionaler-zusatz-zeitreise-2027).

Jede A5-Seite zeigt eine Woche von Montag bis Sonntag. Randwochen enthalten die Tage der Nachbarjahre in Grau. Die KW folgt dem ISO-Wochenjahr. Der 1. Jänner 2027 gehört zur KW 53 von 2026. Die bisherigen österreichischen Fest- und Feiertage sind übernommen, einschließlich Heiligabend und Silvester. Der Kalender trifft keine Aussage zur Arbeitsfreiheit.

## Start

Getestet mit Python 3.12 unter Linux. Im entpackten Projektordner unter Windows mit PowerShell ausführen.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --year 2027
```

Unter Linux und macOS

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py --year 2027
```

Ohne Argumente gilt 2027. Es ist keine österreichische System-Locale nötig. Unter output/ entstehen A5 für die Bildschirmkontrolle, A4 für einseitigen Druck und A4_Duplex für den Tischkalender. Gleichnamige PDFs werden ersetzt. Mit `--output testdruck` kannst du ein anderes Ziel wählen. Vor dem Neuerstellen PDFs im Viewer schließen.

## Optionale Fotos und Bildtitel

Lege die Bilder direkt in bilder/ ab. Alternativ einen eigenen Ordner mit `--images "D:/Fotos/Urlaub"` wählen. Nummerierung ab 00, unabhängig von der KW.

| Datei | Verwendung 2027 |
|---|---|
| 00.jpg | Titel statt Logo |
| 01.jpg | 28.12.2026 bis 03.01.2027 |
| 02.png | 04.01. bis 10.01.2027 |
| 53.jpg | 27.12.2027 bis 02.01.2028 |

Für einen Test das mitgelieferte Projektfoto CalendarCreator.jpg als bilder/01.jpg kopieren. Pro Nummer nur eine Datei mit der Endung .jpg, .jpeg oder .png in Kleinschreibung. Ohne Foto wird das ursprüngliche Wochenraster verwendet. Für den Titel ist logo/logo.png optional.

- Standard `--fit cover` füllt oben 210 × 74 mm mit mittigem Beschnitt. Optimal sind 2480 × 874 Pixel. Oben etwa 10 mm für die Lochung freihalten. Bei Druckern ohne Randlosdruck kann ein weißer Rand bleiben.
- `--fit contain` zeigt das ganze Foto mit Rand und Platz für die Bindung.
- template/Foto.pdf ist der leere Hintergrund für Fotowochen. Die obere Hälfte bleibt frei, die Datumsangaben setzt main.py. Mit `python template/build_photo.py` lässt sich die Vorlage neu zeichnen. Template.indd gehört zum ursprünglichen Layout.
- Ohne optionale font/Silkscreen-Regular.ttf wird Helvetica verwendet. Bei Helvetica werden Zeichen außerhalb von Latin-1 durch Fragezeichen ersetzt. Lange Einträge werden verkleinert und gegebenenfalls mit drei Punkten gekürzt.

Mit `python main.py --titles data/meine-titel.csv` kannst du eigene Fotos beschriften. Als Vorlage dient `data/titles.csv`. Ohne die Option `--titles` bleiben die Bilder unbeschriftet.

## Duplexdruck und Bindung

1. Nur die Datei mit **A4_Duplex** öffnen. Zuerst PDF-Seiten 1–2 auf einem Bogen testen. A4 hochkant, beidseitig an der **langen Kante**, tatsächliche Größe 100 %, eine PDF-Seite je Druckseite. Broschüre, automatische Drehung und Mehrfachnutzen ausschalten.
2. Die Rückseiten stehen im PDF absichtlich auf dem Kopf. Den Bogen an der Mittellinie teilen. Wenn du das Titelblatt über seine obere lange Kante wendest, muss die erste Woche aufrecht erscheinen. Bei abweichendem Druckertreiber die andere Wendekante am Probebogen testen.
3. Für das ganze Jahr alle Bögen mit den Vorderseiten nach oben in Druckreihenfolge stapeln, Titel ganz oben. Die kleinen Striche markieren 148,5 mm. Mittig schneiden, beide Stapel gleich ausgerichtet lassen. Den oberen Stapel auf den unteren legen. 2027 ergeben 14 Bögen 27 bedruckte Blätter und ein leeres Schlussblatt. Dieses entfernen oder als Rücken verwenden. Die A5-Inhalte sind pro Hälfte um 0,25 mm eingerückt (oben und unten).
4. Oben an der 210-mm-Kante binden. Titel über die Bindung nach hinten schlagen und den Aufsteller drehen. Jetzt siehst du die erste Woche. Für die zweite Woche den Aufsteller zurückdrehen. Dann wieder umblättern und drehen. So wechseln sich Blattvorder- und Rückseite ab.

## Prüfung und Sicherheit

`python -m unittest -v` in der aktivierten Umgebung prüft Kalenderzyklus, Feiertage, CSV, Bilder und die Reihenfolge samt Textausrichtung in echten PDFs.

Lokaler Betrieb. Verwende vertrauenswürdige Vorlagen, Fonts und Bilder. Die Anwendung ist kein abgeschotteter Dienst für fremde Uploads. JPEG und PNG bis 32 MB, 50 Megapixel und 30.000 Pixel je Achse werden zugelassen. Fotos werden neu kodiert, EXIF-Daten entfernt. Private Fotos und PDFs sind in .gitignore ausgenommen. Die mitgelieferte data/special-dates.csv ist hingegen versioniert. Eigene Termine vor einer Veröffentlichung entfernen.

Paketprüfung am 22.12.2026 mit pip-audit auf dem vollständigen Paketstand der Testumgebung (requirements-tested.txt). Ein Treffer bei Pillow 13.0.0, CVE-2026-137940. Betroffen sind Ganzzahldivision und Modulo in ImageMath. Der Kalender verwendet weder ImageMath noch TIFF. Der Scan nannte keine korrigierte Version. Paketstand vor späterer Nutzung erneut prüfen. Für eine erneute Prüfung in einer separaten Umgebung pip-audit installieren und `pip-audit -r requirements-tested.txt --no-deps --disable-pip` ausführen. Die Liste ist ein Prüfprotokoll für Linux, für die Installation dient requirements.txt.

## Optionaler Zusatz Zeitreise 2027

**Von Tesla bis zum James-Webb-Teleskop** erzählt in 53 Wochen von Entdeckungen, Erfindungen und gesellschaftlichen Fortschritten zwischen 1888 und 2022. Der Kalender beginnt mit Teslas Wechselstrommotor. Über die erste Mondlandung und das World Wide Web führt die Reise bis zum ersten Tiefenfeld von Webb. Die Bilder sind frei interpretierte KI-Illustrationen im Cyberpunk-Stil. Die Motive folgen der historischen Reihenfolge nach Jahren, unabhängig vom Jahrestag. Geräte und Personen können vom historischen Vorbild abweichen.

Alle 53 Wochenmotive und das Tesla-Titelbild liegen fertig in **zeitreise/**. Nach der Installation genügt in der aktivierten Python-Umgebung ein Aufruf.

```sh
python main.py --zeitreise
```

Unter Windows ohne Aktivierung funktioniert auch `.venv\Scripts\python.exe main.py --zeitreise`. Die PDFs landen in **output/Zeitreise/**. Für den Druck die Datei mit **A4_Duplex** wählen. Der normale Aufruf ohne Parameter verwendet weiterhin deine eigenen Fotos in bilder/.

### Bilder und Titel ändern

- Die Nummern 00 bis 53 bezeichnen das Titelbild und die Wochenansichten. 01 ist KW 53 von 2026 mit dem 1. Jänner 2027. 53 ist KW 52 von 2027.
- Für eigene Illustrationen eine PNG-Datei im Ordner zeitreise ersetzen. Die Bilder werden mittig mit dunklem Rand und Platz für die Lochung eingepasst. Die gelieferten Panoramen sind rund 880 Pixel breit. Für besonders feine Drucke kannst du höher aufgelöste Varianten einsetzen.
- In **data/titles.csv** kannst du Zeit und Titel bearbeiten. Eine leere Titelzelle blendet den Streifen aus. CSV als UTF-8 mit Semikolon speichern. Mit `python main.py --zeitreise --titles data/meine-titel.csv` kannst du eine eigene Datei verwenden.
- In der [Motivübersicht](prompts/Zeitreise-2027.html) findest du englische Prompts zum Kopieren, auch einzeln in **prompts/01.txt** bis **53.txt** sowie als **prompts/prompts.csv**. **00.txt** enthält das Titelmotiv. Die Texte beschreiben die Szenen für eigene Varianten. Die fertigen Illustrationen wurden in Gruppen generiert. Für alternative Motive etwa in ComfyUI den jeweiligen Prompt mit einem Bildmodell verwenden und ein breites Panorama wählen. Die Titel setzt der Calendarcreator selbst.

### Historische Hintergründe

- [Computer History Museum zum Transistor](https://www.computerhistory.org/revolution/story/273)
- [CERN zur Geschichte des Web](https://home.cern/cern-celebrates-20-years-of-a-free-open-web/)
- [LIGO zum Nachweis von Gravitationswellen](https://dcc.ligo.org/LIGO-P150914/public)
- [NASA zum ersten Webb-Tiefenfeld](https://www.nasa.gov/news-release/president-biden-reveals-first-image-from-nasas-webb-telescope/)
