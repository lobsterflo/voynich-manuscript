#!/usr/bin/env python3
"""Render one IVTFF/EVA transcriber layer, or all layers, to a PDF."""
import argparse
import re
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, KeepTogether, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

CODES = {
    "C": "Currier and later contributors",
    "F": "First Study Group (Friedman) composite",
    "T": "John Tiltman (partial)", "L": "Don Latham (partial)",
    "R": "Mike Roe (partial)", "K": "Karl Kluge (partial)",
    "J": "Jim Reeds (partial)", "D": "alternate readings from C",
    "G": "alternate readings from F", "I": "alternate readings from J",
    "Q": "alternate readings from K", "M": "alternate readings from L",
    "H": "Takeshi Takahashi's full transcription",
    "N": "Gabriel Landini", "U": "Jorge Stolfi", "V": "John Grove",
    "P": "Petersen readings reported by Kluge", "X": "Denis Mardle",
    "Z": "René Zandbergen",
}

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("transcription", type=Path, help="IVTFF/EVA text file")
p.add_argument("--font", required=True, type=Path, help="EVA-compatible .ttf")
p.add_argument("--output", type=Path, default=Path("voynich-eva2.pdf"))
p.add_argument("--transcriber", default="H", help="one code (default H = Takahashi); use 'all' for interlinear variants")
p.add_argument("--show-locators", action="store_true", help="include line locators and transcriber codes (debug/interlinear view)")
p.add_argument("--keep-comments", action="store_true", help="include # documentation/comment lines")
a = p.parse_args()
selected = a.transcriber.upper()
if selected != "ALL" and selected not in CODES:
    p.error("unknown transcriber code %r; choose one of %s or all" % (selected, ", ".join(sorted(CODES))))
pdfmetrics.registerFont(TTFont("VoynichEVA", str(a.font)))
s = getSampleStyleSheet()
s.add(ParagraphStyle(name="PageHead", parent=s["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, spaceBefore=9, spaceAfter=3, keepWithNext=True))
s.add(ParagraphStyle(name="UnitHead", parent=s["Heading3"], fontName="Helvetica-Bold", fontSize=8, leading=10, spaceBefore=5, spaceAfter=2, keepWithNext=True))
s.add(ParagraphStyle(name="Locator", fontName="Courier", fontSize=6, leading=8, textColor="#555555", spaceBefore=2))
s.add(ParagraphStyle(name="Glyph", fontName="VoynichEVA", fontSize=11, leading=15, splitLongWords=1, spaceAfter=0))
s.add(ParagraphStyle(name="GlyphParagraphEnd", parent=s["Glyph"], spaceAfter=10))
s.add(ParagraphStyle(name="GlyphUnitEnd", parent=s["Glyph"], spaceAfter=5))
s.add(ParagraphStyle(name="GlyphTitle", parent=s["Glyph"], alignment=1, fontSize=13, leading=18, spaceBefore=7, spaceAfter=6))
s.add(ParagraphStyle(name="Comment", parent=s["BodyText"], fontName="Helvetica", fontSize=7, leading=9, textColor="#555555"))
story=[]
kept_data=0
seen_codes=set()
last_unit=None
for raw in a.transcription.read_text(encoding="utf-8", errors="replace").splitlines():
    line=raw.rstrip()
    if not line:
        continue
    if line.startswith("#"):
        if a.keep_comments:
            story.append(Paragraph(escape(line), s["Comment"]))
        continue
    header = line.startswith("## ")
    candidate = line[3:] if header else line
    m=re.match(r"^<([^>]+)>(.*)$", candidate)
    if not m:
        continue
    locator, body=m.groups()
    code_match=re.search(r";([A-Z])$", locator)
    if code_match and not header:
        code=code_match.group(1)
        seen_codes.add(code)
        if selected != "ALL" and code != selected:
            continue
        kept_data += 1
        # Decode numeric EVA weirdo escapes; discard editorial diagram tags.
        text=re.sub(r"\{[^}]*\}", "", body).strip()
        text=re.sub(r"<!@([0-9]+)>", lambda m: chr(int(m.group(1))), text)
        text=re.sub(r"<@([0-9]+)>", lambda m: chr(int(m.group(1))), text)
        text=re.sub(r"<![^>]*>|<->|<\$>", "", text)
        text=text.replace("!", "").replace("%", "")
        tail=locator.split(",")[-1].split(";")[0]
        kind=tail[1:] if tail[:1] in "@+*=&~" else tail
        marker=tail[:1] if tail[:1] in "@+*=&~" else ""
        title=kind.lower().endswith("t")
        style=s["GlyphTitle"] if title else (s["GlyphParagraphEnd"] if marker == "*" else s["GlyphUnitEnd"] if marker == "=" else s["Glyph"])
        page_key=locator.split(".",1)[0]
        unit_key=page_key + "." + kind
        if last_unit is not None and unit_key != last_unit:
            story.append(Spacer(1, 5*mm))
        last_unit=unit_key
        if marker == "*" and not title:
            story.append(Spacer(1, 3*mm))
        if a.show_locators:
            story.append(Paragraph("&lt;%s&gt; [%s]" % (escape(locator), code), s["Locator"]))
        story.append(Paragraph(escape(text) or "&nbsp;", style))
    elif a.show_locators or selected == "ALL":
        # Shared page/unit metadata is only included in diagnostic views.
        page=re.match(r"^(f[^.]+)$", locator)
        head=page.group(1) if page else locator
        style=s["PageHead"] if page else s["UnitHead"]
        story.append(Paragraph("%s  %s" % (escape(head), escape(body.strip())), style))
if selected != "ALL" and selected not in seen_codes:
    p.error("transcriber code %s has no data rows in %s" % (selected, a.transcription))
if not kept_data:
    p.error("no transcription rows selected")
intro="EVA transliteration — %s" % ("all transcriber layers" if selected == "ALL" else "%s: %s" % (selected, CODES[selected]))
if a.show_locators or selected == "ALL":
    story.insert(0, Paragraph(escape(intro), s["Title"]))
    story.insert(1, Paragraph("Interlinear archive data. Not a decipherment.", s["BodyText"]))
    story.insert(2, Spacer(1, 6))
doc=SimpleDocTemplate(str(a.output), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm, title="Voynich Manuscript — %s" % intro)
row_count=kept_data
doc.build(story)
print("Wrote %s: %d data lines, transcriber=%s" % (a.output, row_count, selected))
