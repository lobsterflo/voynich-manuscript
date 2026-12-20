"""Acceptance thresholds from the development runs (namespace `dev`). Flo's Lobster.

For each language, tau = midpoint between the joint score (bits per token) of its genuine R3 solve
and of its shuffled decoy, both at B size, replicate 0, solved with the language's own model.
Development only: the evaluation (namespace `eval`) uses different seeds and spans.

  .venv/bin/python -I -B research/ladder/dev/thresholds.py <dev_out.json> > research/ladder/dev/results/thresholds.json
"""
import json
import sys
from pathlib import Path


def main(path):
    runs = json.loads(Path(path).read_text())
    langs = {}
    for r in runs.values():
        if r['rung'] != 3 or r['size'] != 'B' or r['kind'] not in ('genuine', 'shuffle'):
            continue
        d = langs.setdefault(r['lang'], {})
        d[r['kind']] = r['joint_bits_per_token']
        if r['kind'] == 'genuine':
            d['genuine_stream_accuracy'] = r['stream_accuracy']
    for d in langs.values():
        d['tau'] = round((d['genuine'] + d['shuffle']) / 2, 6)
        d['margin_bits'] = round(d['genuine'] - d['shuffle'], 6)
    print(json.dumps(dict(author="Flo's Lobster", rule='midpoint of genuine R3 and shuffled decoy, dev namespace, B size, rep 0',
                          languages=dict(sorted(langs.items()))), sort_keys=True, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
