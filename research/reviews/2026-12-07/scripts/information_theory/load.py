import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import sys; sys.dont_write_bytecode = True
import json, csv, collections as C, math, random
from pathlib import Path
ROOT = Path(_REPO)

def load():
    faces = {r['page']: r for r in csv.DictReader((ROOT/'research/metadata_audit/faces.csv').open())}
    lines = []
    for raw in (ROOT/'research/results/H_records.jsonl').open():
        r = json.loads(raw)
        if r['kind'][0] != 'P': continue
        segs = [[None if w is None else w for w in s] for s in r['segments'] if s]
        if not segs: continue
        f = faces[r['page']]
        lines.append(dict(page=r['page'], folio=f['physical_folios'], marker=r['marker'], lang=f['currier_language_strict'],
                          ill=f['illustration'], quire=f['quire_strict'], segments=segs))
    return lines

def labels():
    faces = {r['page']: r for r in csv.DictReader((ROOT/'research/metadata_audit/faces.csv').open())}
    out = []
    for raw in (ROOT/'research/results/H_records.jsonl').open():
        r = json.loads(raw)
        if r['kind'][0] != 'L': continue
        f = faces[r['page']]
        out.append(dict(page=r['page'], lang=f['currier_language_strict'], ill=f['illustration'], kind=r['kind'],
                        toks=[w for s in r['segments'] for w in s if w is not None]))
    return out

def ent(counter):
    n = sum(counter.values())
    return -sum(c/n*math.log2(c/n) for c in counter.values() if c)
