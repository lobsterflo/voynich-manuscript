#!/usr/bin/env python3
"""Render IVTFF/EVA text with an EVA-compatible TrueType font into a PDF."""
import argparse
import re
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("transcription", type=Path, help="IVTFF/EVA text file")
p.add_argument("--font", required=True, type=Path, help="EVA-compatible .ttf, e.g. EVA2.ttf")
p.add_argument("--output", type=Path, default=Path("voynich-eva2.pdf"))
p.add_argument("--keep-comments", action="store_true", help="include # comment/metadata lines")
a = p.parse_args()
pdfmetrics.registerFont(TTFont("VoynichEVA", str(a.font)))
s = getSampleStyleSheet()
s.add(ParagraphStyle(name="Folio", parent=s["Heading3"], fontName="Helvetica", fontSize=8, leading=10, spaceBefore=5, spaceAfter=2))
s.add(ParagraphStyle(name="Glyph", fontName="VoynichEVA", fontSize=11, leading=15, splitLongWords=1, spaceAfter=1))
s.add(ParagraphStyle(name="Comment", parent=s["BodyText"], fontName="Helvetica", fontSize=7, leading=9, textColor="#555555"))
story=[]
for raw in a.transcription.read_text(encoding="utf-8", errors="replace").splitlines():
    line=raw.rstrip()
    if not line: continue
    if line.startswith("#"):
        if a.keep_comments: story.append(Paragraph(escape(line), s["Comment"]))
        continue
    m=re.match(r"^(<[^>]+>)(.*)$", line)
    if m:
        tag, body=m.groups()
        story.append(KeepTogether([Paragraph(escape(tag), s["Folio"]), Paragraph(escape(body) or "&nbsp;", s["Glyph"])]))
    else:
        story.append(Paragraph(escape(line), s["Glyph"]))
doc=SimpleDocTemplate(str(a.output), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm, title="Voynich Manuscript — EVA transliteration")
row_count=len(story)
doc.build(story)
print("Wrote %s (%d rendered rows)" % (a.output, row_count))
