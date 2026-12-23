"""Acceptance thresholds from the development runs (namespace `dev`). Flo's Lobster.

Rule (revised after the #52 review): for each language, with every solve at B size, replicate 0,
using the language's own model,
  genuine = the lower joint score (bits per token) of its clean R3 and noisy R3e solves;
  decoy   = the higher joint score of its shuffled and Markov decoys;
  tau     = (genuine + decoy) / 2.

Fails closed (22 December review of #44, point 2, and the reviews of 2a376a7 and 337a055).
- A language gets no threshold, and is recorded as uncalibrated with its reasons, if it lacks one of
  its four calibrating runs, a calibrating genuine solve is below evaluate.BAR, a score is not
  finite, or its genuine score does not exceed its decoy score. Its results are then reported
  without acceptance; the other languages keep their thresholds (review of 337a055, point 4).
- Nothing is written if the primary language (French) is uncalibrated, or if the runs file holds any
  run outside the `dev` namespace, a duplicate run, or a run made with code other than the current
  code fingerprint: those make the whole file unsafe.
The written file carries the code fingerprint and the path and SHA-256 of its runs file.
evaluate.load_thresholds() refuses it once the code that builds or solves challenges changes, and
recomputes it from the runs file, so a hand-edited threshold or uncalibrated entry is refused too
(independent review of the per-language change). Development only: the evaluation uses other passages.

  .venv/bin/python -I -B research/ladder/dev/thresholds.py <dev_runs.json> <thresholds.json>
"""
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RULE = 'midpoint of min(genuine R3, R3e) and max(shuffle, Markov); dev namespace, B size, rep 0; fails closed per language'


def _evaluate():
    if 'ladder_evaluate' not in sys.modules:
        spec = importlib.util.spec_from_file_location('ladder_evaluate', HERE.parent / 'evaluate.py')
        mod = importlib.util.module_from_spec(spec)
        sys.modules['ladder_evaluate'] = mod
        spec.loader.exec_module(mod)
    return sys.modules['ladder_evaluate']


class CalibrationError(Exception):
    pass


def thresholds(runs, langs, code, bar, primary='french'):
    """({language: threshold record}, {language: record of an uncalibrated language}) from development
    runs. A language whose own preconditions fail is returned as uncalibrated, never with a threshold.
    Raises CalibrationError if the runs file itself is unsafe or the primary language is uncalibrated."""
    E = _evaluate()
    if primary not in langs:
        raise CalibrationError(f'primary language {primary} not among the languages calibrated')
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
    if problems:                       # the file is unsafe as a whole
        raise CalibrationError('; '.join(problems))
    calibrated, uncalibrated = {}, {}
    for lang in langs:
        d = raw.get(lang, {})
        missing = [k for k in ('genuine_clean', 'genuine_noise', 'shuffle', 'markov') if k not in d]
        if missing:
            uncalibrated[lang] = dict(missing=missing, reasons=[f'{lang}: no {", ".join(missing)} run'])
            continue
        vals = [d[k]['joint'] for k in d] + [d['genuine_clean']['stream'], d['genuine_noise']['stream']]
        if not all(isinstance(x, (int, float)) and math.isfinite(x) for x in vals):
            uncalibrated[lang] = dict(reasons=[f'{lang}: missing or non-finite score'])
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
            rec.pop('tau')
            uncalibrated[lang] = dict(rec, reasons=[str(e)])
            continue
        calibrated[lang] = rec
    if primary in uncalibrated:
        raise CalibrationError(f'primary language uncalibrated: {"; ".join(uncalibrated[primary]["reasons"])}')
    return calibrated, uncalibrated


def runs_path(doc_runs):
    """A runs path as recorded in thresholds.json: relative to the repository root when inside it."""
    p = Path(doc_runs)
    return p if p.is_absolute() else ROOT / p


def document(src):
    """The thresholds document for the runs file `src`; raises CalibrationError if it is unsafe."""
    E = _evaluate()
    src = Path(src).resolve()
    raw = src.read_bytes()
    langs, uncal = thresholds(json.loads(raw), E.LANGS, E.code_fingerprint(), E.BAR, E.PRIMARY_LANG)
    rel = str(src.relative_to(ROOT)) if src.is_relative_to(ROOT) else str(src)
    return dict(author="Flo's Lobster", bar=E.BAR, code=E.code_fingerprint(), rule=RULE, runs=rel,
                runs_sha256=hashlib.sha256(raw).hexdigest(), languages=langs, uncalibrated=uncal)


def main(src, dst):
    try:
        doc = document(src)
    except CalibrationError as e:
        raise SystemExit(f'no thresholds written: {e}')
    Path(dst).write_text(json.dumps(doc, sort_keys=True, indent=1) + '\n')
    for v in doc['uncalibrated'].values():
        print(f'uncalibrated: {"; ".join(v["reasons"])}', file=sys.stderr)


if __name__ == '__main__':
    if sys.flags.optimize:
        raise SystemExit('run without -O')
    main(sys.argv[1], sys.argv[2])
