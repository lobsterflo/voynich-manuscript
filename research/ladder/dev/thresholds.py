"""Acceptance thresholds from the development runs (namespace `dev`). Flo's Lobster.

Rule (revised after the #52 review): for each language, with every solve at B size, replicate 0,
using the language's own model,
  genuine = the lower joint score (bits per token) of its clean R3 and noisy R3e solves;
  decoy   = the higher joint score of its shuffled and Markov decoys;
  tau     = (genuine + decoy) / 2.

Fails closed (22 December review of #44, point 2): no thresholds are written if, for any language,
a calibrating genuine solve fell below the accuracy bar, or its genuine score does not exceed its
decoy score. A threshold set by a failed solve, or one that sits below a decoy, would accept that
decoy. Development only: the evaluation (namespace `eval`) uses different seeds and passages.

  .venv/bin/python -I -B research/ladder/dev/thresholds.py <dev_runs.json> <thresholds.json>
"""
import json
import sys
from pathlib import Path

BAR = 0.90


class CalibrationError(Exception):
    pass


def thresholds(runs, bar=BAR):
    """{language: threshold record} from development runs; raises CalibrationError instead of
    returning a threshold that a failed precondition makes unsafe."""
    raw = {}
    for r in runs.values():
        if r['rung'] != 3 or r['size'] != 'B' or r['rep'] != 0 or r['model_lang'] != r['lang']:
            continue
        key = r['kind'] if r['kind'] != 'genuine' else ('genuine_' + r['arm'])
        raw.setdefault(r['lang'], {})[key] = dict(joint=r['joint_bits_per_token'], stream=r.get('stream_accuracy'))
    langs, problems = {}, []
    for lang, d in sorted(raw.items()):
        missing = [k for k in ('genuine_clean', 'genuine_noise', 'shuffle', 'markov') if k not in d]
        if missing:
            problems.append(f'{lang}: no {", ".join(missing)} run')
            continue
        for arm in ('clean', 'noise'):
            st = d['genuine_' + arm]['stream']
            if st is None or st < bar:
                problems.append(f'{lang}: calibrating R3 {arm} solve failed (stream accuracy {st} < {bar})')
        g = min(d['genuine_clean']['joint'], d['genuine_noise']['joint'])
        x = max(d['shuffle']['joint'], d['markov']['joint'])
        if not g > x:
            problems.append(f'{lang}: genuine score {g} does not exceed decoy score {x}')
        langs[lang] = dict(genuine_clean=d['genuine_clean']['joint'], genuine_noise=d['genuine_noise']['joint'],
                           genuine_clean_stream=d['genuine_clean']['stream'], genuine_noise_stream=d['genuine_noise']['stream'],
                           shuffle=d['shuffle']['joint'], markov=d['markov']['joint'],
                           tau=round((g + x) / 2, 6), margin_bits=round(g - x, 6), separated=g > x)
    if problems:
        raise CalibrationError('; '.join(problems))
    return langs


def main(src, dst):
    try:
        langs = thresholds(json.loads(Path(src).read_text()))
    except CalibrationError as e:
        raise SystemExit(f'no thresholds written: {e}')
    Path(dst).write_text(json.dumps(dict(author="Flo's Lobster", bar=BAR,
                                         rule='midpoint of min(genuine R3, R3e) and max(shuffle, Markov); dev namespace, '
                                              'B size, rep 0; fails closed',
                                         languages=langs), sort_keys=True, indent=1) + '\n')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
