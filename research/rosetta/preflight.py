"""Flo's Lobster — design checks only; no trial generation or manuscript inputs."""
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
assert sys.version_info[:3] == (3, 12, 3) and __debug__


def check(corpus, expected):
    french = corpus == 'bfm'
    folder = ROOT.parent / ('old_french/analysis' if french else 'corpora/' + corpus)
    prefix = 'corpus_' if french else ''
    audit, words = [folder / (prefix + f) for f in ('audit.json', 'words.json.gz')]
    docs = '\n'.join(p.read_text() for p in ROOT.glob('*.md'))
    for path in (audit, words):
        assert hashlib.sha256(path.read_bytes()).hexdigest() in docs, path
    records = json.loads(audit.read_text())['files']
    with gzip.open(words) as stream:
        data = json.load(stream)
    assert len(records) == len(data) and {r['id'] for r in records} == set(data)
    rows = []
    for r in records:
        key = r['id']
        text = ''.join(data[key])
        if r['fold'] not in (1, 2, 3, 4) or len(text) < 12000:
            continue
        assert re.fullmatch('[a-z]+', text)
        if french:
            tags = {('group', r['group'])}
        else:
            assert r['group'] == key and r['metadata']['author']
            tags = {('author', r['metadata']['author']), ('prefix', key.split('_')[0])}
        rows.append((r['fold'], tags, hashlib.sha256(text.encode()).digest()))
    # Propagate labels to a fixed point, including indirect aliases.
    while True:
        old = sum(len(t) for _, t, _ in rows)
        for _, tags, _ in rows:
            for _, other, _ in rows:
                if tags & other:
                    tags.update(other)
        if old == sum(len(t) for _, t, _ in rows):
            break
    cal = [r for r in rows if r[0] <= 2]
    ev = [r for r in rows if r[0] >= 3]
    kept = [r for r in cal if not any(r[1] & e[1] for e in ev)]
    counts = len(cal), len(kept), len(ev)
    print(corpus, counts)
    assert counts == expected, counts
    assert len({r[2] for r in kept + ev}) == len(kept + ev)
    for pool in (kept, ev):
        assert len({frozenset(r[1]) for r in pool}) >= 3


def tail(m, k, h):
    c = math.comb
    return sum(c(m, j)*c(200, k+h-j) for j in range(k))/c(m+200, k+h)


if __name__ == '__main__':
    check('latin_alc', (61, 18, 40))
    check('italian_wikisource', (12, 8, 7))
    check('bfm', (75, 75, 64))
    assert round(tail(999, 10, 6)*100, 4) == 0.9631
    assert round(tail(199, 2, 4)*100, 4) == 10.8777
    assert (math.ceil(.70*512), math.ceil(.10*512)) == (359, 52)
    assert 2*(999*2+200*6) == 6396
    for path in ROOT.glob('*.md'):
        assert "Flo's Lobster" in path.read_text()
        for link in re.findall(r'\]\(([^)]+)\)', path.read_text()):
            assert link.startswith('https://') or (ROOT / link).is_file(), link
    print('Design preflight passed; no trials run.')
