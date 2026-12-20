"""Post-hoc supplement to the #9 count gate, prompted by the #47 review. Flo's Lobster.

Does not change the frozen gate (results.json). Geometry only: no opening-glyph statistics; page
files of held-out groups are never opened. Same alignment as count.py, with two changes:
1. boxes with width <= 0 or height <= 0 are dropped before alignment;
2. pairs are split into the paragraph-opening pair (p[0], p[1]) and continuation pairs (p[i], p[i+1],
   i >= 1), as checkpoint 37 scores only continuation lines.
New count: pairs whose *physical* reference differs from the ordinal one, i.e. the upper line's box
that spans the lower line's left edge is not the upper line's first box (box identity only).

  .venv/bin/python -I -B research/line_alignment/supplement_review.py > out.json
"""
import csv, hashlib, importlib.util, json, platform, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6', 'locked environment required'
    C = load('count_gate', 'research/line_alignment/count.py')
    assert hashlib.sha256(C.ARCHIVE.read_bytes()).hexdigest() == C.ARCHIVE_SHA
    V2 = load('v2_filter', 'research/program/v2.py'); sealed = V2.sealed_groups()
    LO = load('line_openings_run', 'research/line_openings/run.py'); B = LO.B
    groups = B.page_groups()
    faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    records = [json.loads(l) for l in (ROOT / 'research/results/H_records.jsonl').open()]
    for r in records:
        r['segs'] = LO.nonempty(r['segments'])
    open_page = lambda page: page in groups and page in faces and not V2.is_sealed(groups[page][0], sealed)
    paras = [p for p in LO.h_paragraphs(records, 'P0')
             if open_page(p[0]['page']) and faces[p[0]['page']]['currier_language_strict'] in ('A', 'B')]
    zf = zipfile.ZipFile(C.ARCHIVE); names = set(zf.namelist())
    placed, degenerate = {}, 0
    for page in sorted({p[0]['page'] for p in paras}):
        assert open_page(page)
        member = f'data/{page}.xml'
        if member not in names:
            continue
        raw = [dict(x=int(w.get('x')), width=int(w.get('width')), height=int(w.get('height')), text=(w.text or '').strip())
               for w in ET.fromstring(zf.read(member)).iter('word')]
        degenerate += sum(1 for b in raw if b['width'] <= 0 or b['height'] <= 0)
        boxes = [b for b in raw if b['text'] and b['width'] > 0 and b['height'] > 0]
        page_recs = [r for r in records if r['page'] == page]
        h_words, owner = [], []
        for r in page_recs:
            for s in r['segs']:
                for w in s:
                    if w is not None:
                        h_words.append(w); owner.append(r)
        amap = C.align(h_words, boxes)
        first_pos = {}
        for k, r in enumerate(owner):
            first_pos.setdefault(id(r), k)
        for r in page_recs:
            k0 = first_pos.get(id(r))
            if k0 is None or k0 not in amap:
                continue
            mine = [(boxes[amap[k]], h_words[k]) for k, o in enumerate(owner) if o is r and k in amap]
            placed[id(r)] = dict(first=boxes[amap[k0]], boxes=mine)
    out = {}
    for L in ('A', 'B'):
        cells = {kind: dict(usable=0, displaced_1=0, displaced_3=0, under_nothing=0, physical_differs=0)
                 for kind in ('opening_pair', 'continuation_pairs')}
        for p in paras:
            if faces[p[0]['page']]['currier_language_strict'] != L:
                continue
            for i, (up, low) in enumerate(zip(p, p[1:])):
                if id(up) not in placed or id(low) not in placed:
                    continue
                c = cells['opening_pair' if i == 0 else 'continuation_pairs']
                U, W = placed[id(up)], placed[id(low)]
                gw = float(np.mean([b['width'] / max(1, len(B.components(w, 'eva'))) for b, w in U['boxes']]))
                x_low, x_up = W['first']['x'], U['first']['x']
                s = abs(x_low - x_up) / gw
                right = max(b['x'] + b['width'] for b, _ in U['boxes'])
                under = x_low < x_up - gw or x_low > right + gw
                above = [b for b, _ in U['boxes'] if b['x'] <= x_low < b['x'] + b['width']]
                c['usable'] += 1; c['displaced_1'] += int(s >= 1); c['displaced_3'] += int(s >= 3)
                c['under_nothing'] += int(under)
                c['physical_differs'] += int(bool(above) and above[0] is not U['first'])
        out[L] = cells
    both = {kind: {k: out['A'][kind][k] + out['B'][kind][k] for k in out['A'][kind]} for kind in out['A']}
    res = dict(author="Flo's Lobster", note='post-hoc supplement; the frozen gate in results.json is unchanged',
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in
                       ('research/line_alignment/count.py', 'research/line_alignment/supplement_review.py',
                        'research/line_alignment/sources/voynichese_data.zip', 'research/results/H_records.jsonl')},
               degenerate_boxes_on_development_pages=degenerate, strata=out, both=both)
    print(json.dumps(res, sort_keys=True, indent=1, allow_nan=False))


if __name__ == '__main__':
    main()
