#!/usr/bin/env python3
"""Shared normalisation and output format for comparison corpora (checkpoint 26).

Normalisation matches the BFM preparation used since checkpoint 19
(research/old_french/edge_calibration/run_punct_reset.py `normal`): lowercase, œ→oe, æ→ae,
ſ→s, Unicode NFD with combining marks removed, i/j and u/v kept distinct. A run that is not
then purely a–z is excluded and counted, never repaired. Added for non-French diplomatic
sources, applied before the check: ß→ss, ꝛ→r, ʒ→z, þ→th, ð→d, ł→l, ø→o, ı→i, ĳ→ij, ꝯ→con.
Every corpus is written as {text_id: [word, ...]} (words.json.gz) plus audit.json with one
record per text: id, group, fold, tokens, excluded_unsupported_words, metadata.
Flo's Lobster"""
import collections as C
import gzip
import hashlib
import json
import re
import unicodedata as U
from pathlib import Path

EXTRA = {'ß': 'ss', 'ꝛ': 'r', 'ʒ': 'z', 'þ': 'th', 'ð': 'd', 'ł': 'l', 'ø': 'o', 'ı': 'i', 'ĳ': 'ij', 'ꝯ': 'con'}
RUN = re.compile(r'[^\W\d_]+')


def normal(w):
    """BFM rule plus EXTRA. Returns a–z string or None (excluded)."""
    w = w.lower().replace('œ', 'oe').replace('æ', 'ae').replace('ſ', 's')
    w = ''.join(EXTRA.get(c, c) for c in w)
    s = ''.join(c for c in U.normalize('NFD', w) if U.category(c) != 'Mn')
    return s if re.fullmatch('[a-z]+', s) else None


class Text:
    """Accumulates normalised words and exclusion counts for one text."""

    def __init__(self):
        self.words, self.excluded, self.bad_chars = [], 0, C.Counter()

    def add_runs(self, s):
        # Combining marks, zero-width (non-)joiners and soft hyphens are removed BEFORE splitting into
        # runs, so a letter with a mark that has no precomposed form (n̄) cannot split a word. normal()
        # strips these marks anyway; on the BFM snapshot this changes no run (checked 2026-12-06).
        s = ''.join(c for c in U.normalize('NFD', s) if U.category(c) != 'Mn' and c not in '‍‌­')
        for r in RUN.findall(U.normalize('NFC', s)):
            n = normal(r)
            if n is None:
                self.excluded += 1
                self.bad_chars.update(c for c in U.normalize('NFD', r.lower()) if not re.fullmatch('[a-z]', c)
                                      and U.category(c) != 'Mn' and c not in EXTRA and c not in 'œæſ')
            else:
                self.words.append(n)


def fold(group):
    return int(hashlib.sha256(group.encode()).hexdigest(), 16) % 5


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def write(outdir, texts, source):
    """texts: {id: (Text, group, metadata)}. Deterministic output."""
    outdir = Path(outdir)
    words = {i: t.words for i, (t, g, m) in sorted(texts.items())}
    raw = json.dumps(words, ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode()
    with (outdir / 'words.json.gz').open('wb') as f:
        with gzip.GzipFile(fileobj=f, mode='wb', mtime=0, filename='') as z:
            z.write(raw)
    files = [dict(id=i, group=g, fold=fold(g), tokens=len(t.words), excluded_unsupported_words=t.excluded,
                  unsupported_characters=dict(t.bad_chars.most_common(10)), metadata=m)
             for i, (t, g, m) in sorted(texts.items())]
    audit = dict(authorship="Flo's Lobster", source=source, normalisation=__doc__.split('\n\n')[1],
                 texts=len(files), tokens=sum(f['tokens'] for f in files),
                 excluded_unsupported_words=sum(f['excluded_unsupported_words'] for f in files), files=files)
    (outdir / 'audit.json').write_text(json.dumps(audit, ensure_ascii=False, sort_keys=True, indent=1) + '\n')
    return audit
