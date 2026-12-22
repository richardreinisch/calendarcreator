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

**Zeitreise 2027** ist eine Sammlung von 53 Bildideen für den Calendarcreator. Jede Woche erzählt von einer positiven Errungenschaft der Menschheit. Die Reise beginnt mit der Musik der Eiszeit, führt unter anderem in eine Töpferwerkstatt in Flavia Solva und endet mit einem Blick ins Universum durch das James-Webb-Weltraumteleskop.

Du kannst einzelne Motive auswählen oder die ganze Serie mit einer lokalen KI wie ComfyUI und SDXL gestalten. Enthalten sind englische Bildprompts und passende deutsche Titel mit Zeitangaben. Die Bilder erzeugst du selbst. Der Calendarcreator setzt die Beschriftung auf Wunsch direkt ins PDF.

Öffne [die Motivübersicht](prompts/Zeitreise-2027.html) lokal im Browser. Die Suche findet Motive nach KW, Bildnummer, Zeit oder Stichwort. Die Kopierfunktion übernimmt den englischen Bildprompt. Falls die Zwischenablage gesperrt ist, den markierten Text mit Strg+C kopieren.

Die Motive sind chronologisch angeordnet und unabhängig von Jahrestagen. Frühe Szenen zeigen oft längere Entwicklungen. Daten sind zum Teil Näherungen und die Motive künstlerische Rekonstruktionen. Orte, Kleidung und Geräte nach der Generierung prüfen.

### Ein Bild mit ComfyUI erstellen

1. Einen lokalen Text-zu-Bild-Workflow mit deinem Modell öffnen, etwa SDXL. Den Inhalt von prompts/16.txt in den positiven Textencoder kopieren. Optional prompts/negative.txt als negativen Prompt verwenden, wenn das Modell dieses Feld unterstützt.
2. Als Ausgangswert 1536 × 544 Pixel mit Batchgröße 1 versuchen. Bei wenig Grafikspeicher 1152 × 408 wählen. Ein möglicher Start für SDXL sind 28 Schritte, CFG 6 und DPM++ 2M mit Karras. Die Einstellungen an das Modell anpassen. Das Hauptmotiv mittig halten. Oben bleibt Raum für die Bindung und unten belegt der Titel 11 mm des 74 mm hohen Bildes.
3. Das Ergebnis prüfen, bei Bedarf hochskalieren und als bilder/16.png ablegen. Automatisch angehängte Zähler im Dateinamen entfernen. Bild 16 zeigt Flavia Solva, KW 15 ab 12. April 2027. Das gewünschte Druckformat ist 2480 × 874 Pixel.
4. Nach der Installation im Projektordner ausführen.

```sh
python main.py --year 2027 --titles
```

Der Generator setzt Titel und Zeit als PDF-Text in einen dunkelblauen Streifen. Bei `--fit contain` bleibt das vollständige Foto oberhalb des Streifens sichtbar. Ohne `--titles` bleibt das Bild frei. Für Seiten ohne Bild entfällt die Beschriftung automatisch.

### Eigene Titel

In **data/titles.csv** die Spalten Zeit und Titel bearbeiten. UTF-8 und Semikolon beibehalten. Zeit darf leer sein. Bei leerem Titel entfällt der gesamte Streifen. Die Seitenzahl ist die Bildnummer, keine ISO-KW. Optional eine Zeile für 00 mit eigenem Titelbild ergänzen. Eigene Datei laden mit `python main.py --titles data/meine-titel.csv`.

```csv
Seite;Zeit;Titel
01;Vor rund 40.000 Jahren;Musik in der Eiszeit
16;163 n. Chr.;Ein Morgen in Flavia Solva
17;;
```

### Stapelverarbeitung

**prompts/prompts.csv** enthält die englischen Prompts, den optionalen Negativprompt, Bilddateinamen, Montag, ISO-Woche und die ursprünglichen Titel. Für eigene Skripte mit UTF-8-SIG und Komma lesen. Alternativ die nummerierten TXT-Dateien 01 bis 53 in Reihenfolge verarbeiten. Das Projekt erzeugt PDFs aus fertigen Bildern. Es startet keine KI und lädt keine Modelle herunter. Die HTML- und CSV-Übersicht sind Momentaufnahmen für 2027. Änderungen an data/titles.csv gelten direkt für die PDF-Ausgabe.

### Einige historische Anhaltspunkte

- [Eiszeitkunst der Schwäbischen Alb](https://whc.unesco.org/en/list/1527/)
- [Aquakultur von Budj Bim](https://whc.unesco.org/en/list/1577/)
- [Caral-Supe](https://whc.unesco.org/en/list/1269/)
- [Persische Qanate](https://whc.unesco.org/en/list/1506/)
- [Groß-Simbabwe](https://whc.unesco.org/en/list/364/)
