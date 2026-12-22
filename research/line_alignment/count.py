"""Issue #9 count gate: shifted continuation lines on V2 development pages. Flo's Lobster. See PROTOCOL.md.

Geometry and alignment only: no opening-glyph statistics. Page files of held-out folio groups are
never opened (checked via research/program/v2.py before reading an archive member).

  .venv/bin/python -I -B research/line_alignment/count.py > out.json
"""
import csv
import hashlib
import importlib.util
import json
import platform
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / 'sources/voynichese_data.zip'
ARCHIVE_SHA = '402d99ca8191ae53a4f25912ee0af0a7e6b6d9a3714b2beaf86404a27d5b7ad5'
MAX_DIST = 0.34      # normalised edit distance for an aligned word
GAP = 0.6            # alignment cost of skipping a word on either side
THRESHOLDS = (0.5, 1.0, 2.0, 3.0)
INPUTS = ['research/line_openings/run.py', 'research/program/v2.py', 'research/results/H_records.jsonl',
          'research/metadata_audit/faces.csv', 'research/line_alignment/PROTOCOL.md',
          'research/line_alignment/count.py', 'research/line_alignment/sources/voynichese_data.zip']


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def dist(a, b):
    return lev(a, b) / max(len(a), len(b))


def align(h_words, boxes):
    """Global alignment of H words to boxes (index order). Returns {h position: box position} for
    pairs aligned with normalised distance <= MAX_DIST."""
    n, m = len(h_words), len(boxes)
    cost = np.zeros((n + 1, m + 1)); back = np.zeros((n + 1, m + 1), dtype=np.int8)
    cost[1:, 0] = GAP * np.arange(1, n + 1); cost[0, 1:] = GAP * np.arange(1, m + 1)
    back[1:, 0] = 1; back[0, 1:] = 2
    cache = {}
    for i in range(1, n + 1):
        a = h_words[i - 1]
        for j in range(1, m + 1):
            b = boxes[j - 1]['text']
            k = (a, b)
            d = cache.get(k)
            if d is None:
                d = cache[k] = dist(a, b)
            choices = (cost[i - 1, j - 1] + d, cost[i - 1, j] + GAP, cost[i, j - 1] + GAP)
            c = int(np.argmin(choices))
            cost[i, j] = choices[c]; back[i, j] = c
    out = {}
    i, j = n, m
    while i > 0 or j > 0:
        c = back[i, j]
        if i > 0 and j > 0 and c == 0:
            if cache[(h_words[i - 1], boxes[j - 1]['text'])] <= MAX_DIST:
                out[i - 1] = j - 1
            i -= 1; j -= 1
        elif i > 0 and (j == 0 or c == 1):
            i -= 1
        else:
            j -= 1
    return out


def main():
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6', 'locked environment required'
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == ARCHIVE_SHA
    V2 = load('v2_filter', 'research/program/v2.py')
    sealed = V2.sealed_groups()
    LO = load('line_openings_run', 'research/line_openings/run.py')
    B = LO.B
    groups = B.page_groups()
    faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
    records = [json.loads(l) for l in (ROOT / 'research/results/H_records.jsonl').open()]
    for r in records:
        r['segs'] = LO.nonempty(r['segments'])
    open_page = lambda page: page in groups and page in faces and not V2.is_sealed(groups[page][0], sealed)
    paras = [p for p in LO.h_paragraphs(records, 'P0')
             if open_page(p[0]['page']) and faces[p[0]['page']]['currier_language_strict'] in ('A', 'B')]
    pages = sorted({p[0]['page'] for p in paras})
    zf = zipfile.ZipFile(ARCHIVE)
    names = set(zf.namelist())
    placed = {}   # id(record) -> dict(first=box, boxes=[(box, h word)])
    stats = dict(pages=len(pages), pages_without_file=0, h_words=0, aligned_words=0)
    for page in pages:
        assert open_page(page)  # never open a held-out page's file
        member = f'data/{page}.xml'
        if member not in names:
            stats['pages_without_file'] += 1
            continue
        root = ET.fromstring(zf.read(member))
        boxes = [dict(x=int(w.get('x')), width=int(w.get('width')), text=(w.text or '').strip())
                 for w in root.iter('word')]
        boxes = [b for b in boxes if b['text']]
        page_recs = [r for r in records if r['page'] == page]
        h_words, owner = [], []
        for r in page_recs:
            for s in r['segs']:
                for w in s:
                    if w is not None:
                        h_words.append(w); owner.append(r)
        stats['h_words'] += len(h_words)
        amap = align(h_words, boxes)
        stats['aligned_words'] += len(amap)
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
        shifts, under, eligible = [], 0, 0
        for p in paras:
            if faces[p[0]['page']]['currier_language_strict'] != L:
                continue
            for up, low in zip(p, p[1:]):
                eligible += 1
                if id(up) not in placed or id(low) not in placed:
                    continue
                U, W = placed[id(up)], placed[id(low)]
                gw = float(np.mean([b['width'] / max(1, len(B.components(w, 'eva'))) for b, w in U['boxes']]))
                x_low, x_up = W['first']['x'], U['first']['x']
                shifts.append((x_low - x_up) / gw)
                right = max(b['x'] + b['width'] for b, _ in U['boxes'])
                under += int(x_low < x_up - gw or x_low > right + gw)
        a = np.abs(np.array(shifts))
        out[L] = dict(eligible_pairs=eligible, usable_pairs=len(shifts),
                      displaced={str(t): int((a >= t).sum()) for t in THRESHOLDS},
                      under_nothing=under,
                      median_abs_shift=float(np.median(a)) if len(a) else None)
    both = {str(t): out['A']['displaced'][str(t)] + out['B']['displaced'][str(t)] for t in THRESHOLDS}
    n1 = both['1.0']
    gate = 'stop' if n1 < 150 else ('marginal' if n1 < 300 else 'proceed')
    res = dict(author="Flo's Lobster", protocol='research/line_alignment/PROTOCOL.md',
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               v2_sha256=V2.SHA256, sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in INPUTS},
               settings=dict(max_dist=MAX_DIST, gap=GAP, thresholds=list(THRESHOLDS)),
               alignment=stats, strata=out, displaced_both=both,
               under_nothing_both=out['A']['under_nothing'] + out['B']['under_nothing'], gate=gate)
    print(json.dumps(res, sort_keys=True, indent=1, allow_nan=False))


if __name__ == '__main__':
    main()
