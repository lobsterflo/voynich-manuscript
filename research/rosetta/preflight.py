"""Flo's Lobster — design checks only; no trial generation or manuscript inputs."""
import gzip
import hashlib
import json
import math
from collections import Counter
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
        if r['fold'] not in (3, 4) or len(text) < 12000:
            continue
        assert re.fullmatch('[a-z]+', text)
        assert r['group']
        if french:
            author = r['metadata']['auteur']
            assert author
            tags = {('group', r['group'])}
            if author not in ('anonyme', 'anonyme (traducteur)'):
                tags.add(('author', author))
        else:
            assert r['group'] == key and r['metadata']['author']
            tags = {('author', r['metadata']['author']), ('prefix', key.split('_')[0].removeprefix('Ps-'))}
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
    sizes = Counter(frozenset(tags) for _, tags, _ in rows)
    assert len({r[2] for r in rows}) == len(rows) and len(sizes) >= 3
    pairs = sum(n * (len(rows) - n) for n in sizes.values())
    print(corpus, len(rows), 'texts;', len(sizes), 'components;', pairs, 'ordered pairs')
    assert (len(rows), len(sizes), pairs) == expected


def tail(m, k, h):
    c = math.comb
    return sum(c(m, j)*c(200, k+h-j) for j in range(k))/c(m+200, k+h)


if __name__ == '__main__':
    check('bfm', (64, 51, 3990))
    check('latin_alc', (40, 22, 1502))
    assert round(tail(999, 10, 6)*100, 4) == 0.9631
    assert round(tail(199, 2, 4)*100, 4) == 10.8777
    assert (math.ceil(.70*512), math.ceil(.10*512)) == (359, 52)
    assert 999*2 + 200*6 == 3198
    for path in ROOT.glob('*.md'):
        assert "Flo's Lobster" in path.read_text()
        for link in re.findall(r'\]\(([^)]+)\)', path.read_text()):
            assert link.startswith('https://') or (ROOT / link).is_file(), link
    print('Design preflight passed; no trials run.')
