#!/usr/bin/env python3
"""Study 2 (checkpoint 25): compute the frozen signature battery for Voynich H prose
(all, Currier A, Currier B; basic EVA and ch/sh coalesced) and French reference texts laid
onto the A and B skeletons. Aggregate output only. Flo's Lobster."""
import sys
sys.dont_write_bytecode = True
import argparse, gzip, hashlib, json, platform
from pathlib import Path
import numpy as np
import battery as B

HERE = Path(__file__).resolve().parent
ROOT = B.ROOT
INPUTS = ['research/results/H_records.jsonl',
          'research/old_french/analysis/resume_state/voynich_segments.pkl.gz',
          'research/old_french/analysis/corpus_words.json.gz',
          'research/old_french/analysis/corpus_audit.json',
          'research/metadata_audit/faces.csv',
          'research/old_french/edge_calibration/run.py',
          'research/signature/PROTOCOL.md',
          'research/signature/battery.py']


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def french_stream():
    audit = json.loads((ROOT / 'research/old_french/analysis/corpus_audit.json').read_text())
    words = json.loads(gzip.decompress((ROOT / 'research/old_french/analysis/corpus_words.json.gz').read_bytes()))
    ids = sorted((r['id'] for r in audit['files']
                  if r['metadata'].get('siècle') in ('14', '15') and not r['excluded_unsupported_words']),
                 key=lambda i: hashlib.sha256(i.encode()).hexdigest())
    for i in ids:
        yield from words[i]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--output', type=Path, default=HERE / 'results.json')
    args = ap.parse_args()
    before = {p: sha(ROOT / p) for p in INPUTS}
    out = dict(authorship="Flo's Lobster", date='2026-12-06', study='Study 2 / checkpoint 25',
               protocol_sha256=before['research/signature/PROTOCOL.md'], input_sha256=before,
               script_sha256=sha(__file__), seed=B.SEED, shuffles=B.SHUFFLES, bootstrap_draws=B.BOOTS,
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               voynich={}, french_reference={})
    skel = {}
    for mode in ['eva', 'coalesced']:
        sk = B.skeletons(mode)
        skel[mode] = sk
        out['voynich'][mode] = {}
        for stratum, text in sk.items():
            res = B.battery(text)
            res['skeleton'] = dict(lines=len(text), segments=sum(len(l['segments']) for l in text),
                                   certain_tokens=B.certain_count(text),
                                   uncertain_slots=sum(t is None for l in text for s in l['segments'] for t in s),
                                   folio_groups=len({l['group'] for l in text}),
                                   continuation_lines=sum(l['marker'] == '+' for l in text))
            out['voynich'][mode][stratum] = res
            print(mode, stratum, 'complete', flush=True)
    for stratum in ['A', 'B']:
        sk = skel['eva'][stratum]
        n = B.certain_count(sk)
        stream = french_stream()
        words = [next(stream) for _ in range(n)]
        letters = (c for w in french_stream() for c in w)
        out['french_reference'][stratum] = {
            'FR-words': B.battery(B.layout((tuple(w) for w in words), sk)),
            'FR-letters': B.battery(B.layout(((next(letters),) for _ in range(n)), sk)),
        }
        print('french', stratum, 'complete', flush=True)
    assert {p: sha(ROOT / p) for p in INPUTS} == before
    args.output.write_text(json.dumps(out, sort_keys=True, indent=2, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()
