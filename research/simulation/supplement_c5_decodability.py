#!/usr/bin/env python3
"""Study 3 post-hoc supplement: is each C5 codebook uniquely decodable?

C5 concatenates letter codewords and re-splits the glyph stream after frequent final glyphs, so a
key holder must parse the stream back into codewords. That is possible for every message only if the
codebook is a uniquely decodable code (Sardinas-Patterson). The frozen validator checked only that
the emitted stream is a prefix of the concatenated codewords. Raised by a review in a parallel
session (PR #5, ideas/FOLLOW_UPS.md item 5). This does not change any score; it qualifies C5 as a
candidate mechanism. Regenerates every C5 run's codebook with the run's own seed. Flo's Lobster

  uv run python -B research/simulation/supplement_c5_decodability.py --work DIR [--verify]"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/signature')); sys.path.insert(0, str(HERE))
import argparse, collections as C, json
import run as RUN
import generators as G

OUT = HERE / 'supplement_c5_decodability.json'


def ambiguity(code):
    """Sardinas-Patterson with a witness. code: {letter: glyph tuple}, codewords distinct.
    Returns None if uniquely decodable, else two different letter sequences with equal glyph strings."""
    words = sorted(code.items(), key=lambda kv: (kv[1], kv[0]))
    queue, seen = C.deque(), set()
    for a, u in words:
        for b, v in words:
            if a != b and len(v) > len(u) and v[:len(u)] == u:
                queue.append((v[len(u):], [b], [a]))      # top parse ahead by the dangling suffix
    while queue:
        d, top, bot = queue.popleft()
        if d in seen:
            continue
        seen.add(d)
        for c, w in words:
            if w == d:
                return dict(first=''.join(top), second=''.join(bot + [c]))
            if w[:len(d)] == d:                          # bottom overtakes top
                queue.append((w[len(d):], bot + [c], top))
            elif d[:len(w)] == w:                        # top still ahead
                queue.append((d[len(w):], top, bot + [c]))
    return None


def compute(work):
    RUN.init(str(work))
    S = RUN._STATE
    out = {}
    for job in RUN.jobs():
        fam, st, lang, stratum, r = job
        if fam != 'C5':
            continue
        seed = G.seed_of(RUN.SEED, RUN.config_id(fam, st), lang, stratum, r)
        _, log = G.generate(fam, st, S['sk'][stratum], S['fit'][stratum], RUN.words_for(lang, r), seed)
        code = {u: c for (u, j), c in log['codebook'].entry.items()}
        w = ambiguity(code)
        if w:   # the witness must really be two letter sequences with the same glyph string
            enc = lambda s: tuple(g for ch in s for g in code[ch])
            assert w['first'] != w['second'] and enc(w['first']) == enc(w['second']), (job, w)
        out[RUN.key(job)] = dict(codewords=len(code), single_glyph=sum(len(c) == 1 for c in code.values()),
                                 uniquely_decodable=w is None, witness=w)
    n = len(out); ud = sum(v['uniquely_decodable'] for v in out.values())
    by = C.defaultdict(lambda: [0, 0])
    for k, v in out.items():
        cid, lang, s, _ = k.split('|')
        by[f'{lang}|{s}'][0] += v['uniquely_decodable']; by[f'{lang}|{s}'][1] += 1
    return dict(authorship="Flo's Lobster", study='Study 3 / checkpoint 32, post-hoc supplement',
                runs=n, uniquely_decodable=ud, by_language_stratum={k: dict(decodable=a, of=b) for k, (a, b) in sorted(by.items())},
                per_run=dict(sorted(out.items())))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--work', type=Path, required=True)
    ap.add_argument('--verify', action='store_true')
    a = ap.parse_args()
    res = compute(a.work.resolve())
    text = json.dumps(res, sort_keys=True, indent=1) + '\n'
    if a.verify:
        assert OUT.read_text() == text, 'supplement differs from a fresh computation'
        print('supplement reproduced'); return
    OUT.write_text(text)
    print(json.dumps({k: res[k] for k in ('runs', 'uniquely_decodable', 'by_language_stratum')}, indent=1))


if __name__ == '__main__':
    main()
