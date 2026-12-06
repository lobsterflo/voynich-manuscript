#!/usr/bin/env python3
"""Verify attachment labels against local Yale PDF and regenerate inspection crops.
Requires existing PyMuPDF. Writes crops to /tmp, mapping to research/results.
Run from repo root: python3 research/check_scans.py
"""
import json
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'assets/beinecke-ms408-yale.pdf'
CHOICES={'1r':('1006076',(125,155,490,325)),
         '3r':('1006080',(120,345,475,540)),
         '10r':('1006094',(130,150,470,350))}
result=[]
with fitz.open(PDF) as pdf:
    for i,page in enumerate(pdf):
        text=page.get_text();lines=text.splitlines()
        if lines and lines[0] in CHOICES:
            label=lines[0];iid,box=CHOICES[label]
            assert iid in text
            dest=Path('/tmp')/('voynich-'+label+'-verified.png')
            page.get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(box)).save(str(dest))
            result.append(dict(folio=label,image_id=iid,pdf_page_one_based=i+1,crop_box_points=box,scale=3,crop=str(dest)))
assert len(result)==3
out=ROOT/'research/results/scan_mapping.json'
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(result,indent=2)+'\n')
print(out.read_text())
