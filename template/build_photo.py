"""Erzeugt den druckbaren Hintergrund für die Fotowochen."""
from pathlib import Path
import pymupdf as pdf

mm = 72 / 25.4
with pdf.open() as doc:
    page = doc.new_page(width=210*mm, height=148*mm)
    for i in range(7):
        x = (10.5 + 27*i)*mm
        color = (.03, .57, .81) if i < 6 else (.8, .27, .19)
        page.draw_line((x, 87*mm), (x+26*mm, 87*mm), color=color, width=1.2)
        if i:
            page.draw_line((x-.5*mm, 89*mm), (x-.5*mm, 141*mm),
                           color=(.78, .83, .86), width=.45)
        for row in range(7):
            y = (107.5 + row*5.5)*mm
            page.draw_line((x+mm, y), (x+25*mm, y), color=(.85, .88, .91), width=.4)
    doc.save(str(Path(__file__).with_name("Foto.pdf")), deflate=True)
