"""Acceptance thresholds from the development runs (namespace `dev`). Flo's Lobster.

Rule (revised after the #52 review): for each language, with every solve at B size, replicate 0,
using the language's own model,
  genuine = the lower joint score (bits per token) of its clean R3 and noisy R3e solves;
  decoy   = the higher joint score of its shuffled and Markov decoys;
  tau     = (genuine + decoy) / 2.

Fails closed (22 December review of #44, point 2, and the review of 2a376a7). Nothing is written if
- the runs file holds any run outside the `dev` namespace, a duplicate run, or a run made with code
  other than the current code fingerprint;
- any language lacks one of its four calibrating runs;
- any calibrating genuine solve is below evaluate.BAR, or any score is not finite;
- any language's genuine score does not exceed its decoy score.
The written file carries the code fingerprint; evaluate.load_thresholds() refuses it once the code
that builds or solves challenges changes. Development only: the evaluation uses other passages.

  .venv/bin/python -I -B research/ladder/dev/thresholds.py <dev_runs.json> <thresholds.json>
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _evaluate():
    if 'ladder_evaluate' not in sys.modules:
        spec = importlib.util.spec_from_file_location('ladder_evaluate', HERE.parent / 'evaluate.py')
        mod = importlib.util.module_from_spec(spec)
        sys.modules['ladder_evaluate'] = mod
        spec.loader.exec_module(mod)
    return sys.modules['ladder_evaluate']


class CalibrationError(Exception):
    pass


def thresholds(runs, langs, code, bar):
    """{language: threshold record} from development runs; raises CalibrationError instead of
    returning a threshold that a failed precondition makes unsafe."""
    E = _evaluate()
    problems = []
    other_ns = sorted({r.get('ns') for r in runs.values()} - {'dev'})
    if other_ns:
        problems.append(f'runs from namespaces {other_ns}: calibration uses development runs only')
    raw = {}
    for tid, r in runs.items():
        if r.get('ns') != 'dev' or r['rung'] != 3 or r['size'] != 'B' or r['rep'] != 0 or r['model_lang'] != r['lang']:
            continue
        if r['kind'] not in ('genuine', 'shuffle', 'markov') or (r['kind'] == 'genuine' and r['arm'] not in ('clean', 'noise')):
            continue
        if r.get('code') != code:
            problems.append(f'{tid}: made with other code')
        key = r['kind'] if r['kind'] != 'genuine' else ('genuine_' + r['arm'])
        if key in raw.setdefault(r['lang'], {}):
            problems.append(f'{r["lang"]}: duplicate {key} run')
        raw[r['lang']][key] = dict(joint=r['joint_bits_per_token'], stream=r.get('stream_accuracy'))
    langs_out = {}
    for lang in langs:
        d = raw.get(lang, {})
        missing = [k for k in ('genuine_clean', 'genuine_noise', 'shuffle', 'markov') if k not in d]
        if missing:
            problems.append(f'{lang}: no {", ".join(missing)} run')
            continue
        vals = [d[k]['joint'] for k in d] + [d['genuine_clean']['stream'], d['genuine_noise']['stream']]
        if not all(isinstance(x, (int, float)) and math.isfinite(x) for x in vals):
            problems.append(f'{lang}: missing or non-finite score')
            continue
        g = min(d['genuine_clean']['joint'], d['genuine_noise']['joint'])
        x = max(d['shuffle']['joint'], d['markov']['joint'])
        rec = dict(genuine_clean=d['genuine_clean']['joint'], genuine_noise=d['genuine_noise']['joint'],
                   genuine_clean_stream=d['genuine_clean']['stream'], genuine_noise_stream=d['genuine_noise']['stream'],
                   shuffle=d['shuffle']['joint'], markov=d['markov']['joint'],
                   tau=round((g + x) / 2, 6), margin_bits=round(g - x, 6))
        try:
            E.check_threshold_record(lang, rec, bar)
        except E.FailClosed as e:
            problems.append(str(e))
        langs_out[lang] = rec
    if problems:
        raise CalibrationError('; '.join(problems))
    return langs_out


def main(src, dst):
    E = _evaluate()
    try:
        langs = thresholds(json.loads(Path(src).read_text()), E.LANGS, E.code_fingerprint(), E.BAR)
    except CalibrationError as e:
        raise SystemExit(f'no thresholds written: {e}')
    Path(dst).write_text(json.dumps(dict(author="Flo's Lobster", bar=E.BAR, code=E.code_fingerprint(),
                                         rule='midpoint of min(genuine R3, R3e) and max(shuffle, Markov); dev namespace, '
                                              'B size, rep 0; fails closed',
                                         languages=langs), sort_keys=True, indent=1) + '\n')


if __name__ == '__main__':
    if sys.flags.optimize:
        raise SystemExit('run without -O')
    main(sys.argv[1], sys.argv[2])
