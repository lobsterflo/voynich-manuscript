"""Acceptance thresholds from the development runs (namespace `dev`). Flo's Lobster.

Rule (revised after the #52 review): for each language, with every solve at B size, replicate 0,
using the language's own model,
  genuine = the lower joint score (bits per token) of its clean R3 and noisy R3e solves;
  decoy   = the higher joint score of its shuffled and Markov decoys;
  tau     = (genuine + decoy) / 2.
A language whose genuine score is not above its decoy score is flagged `separated: false` before the
evaluation: its decoy condition is then expected to fail. Development only: the evaluation
(namespace `eval`) uses different seeds and spans.

  .venv/bin/python -I -B research/ladder/dev/thresholds.py <dev_out.json> > research/ladder/dev/results/thresholds.json
"""
import json
import sys
from pathlib import Path


def main(path):
    runs = json.loads(Path(path).read_text())
    raw = {}
    for r in runs.values():
        if r['rung'] != 3 or r['size'] != 'B' or r['rep'] != 0 or r['model_lang'] != r['lang']:
            continue
        key = r['kind'] if r['kind'] != 'genuine' else ('genuine_' + r['arm'])
        raw.setdefault(r['lang'], {})[key] = dict(joint=r['joint_bits_per_token'], stream=r.get('stream_accuracy'))
    langs = {}
    for lang, d in sorted(raw.items()):
        g = min(d['genuine_clean']['joint'], d['genuine_noise']['joint'])
        x = max(d['shuffle']['joint'], d['markov']['joint'])
        langs[lang] = dict(genuine_clean=d['genuine_clean']['joint'], genuine_noise=d['genuine_noise']['joint'],
                           genuine_clean_stream=d['genuine_clean']['stream'], genuine_noise_stream=d['genuine_noise']['stream'],
                           shuffle=d['shuffle']['joint'], markov=d['markov']['joint'],
                           tau=round((g + x) / 2, 6), margin_bits=round(g - x, 6), separated=g > x)
    print(json.dumps(dict(author="Flo's Lobster",
                          rule='midpoint of min(genuine R3, R3e) and max(shuffle, Markov); dev namespace, B size, rep 0',
                          languages=langs), sort_keys=True, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
