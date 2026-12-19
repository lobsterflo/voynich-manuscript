"""Study 3.5 target values recomputed on V2 development groups. Flo's Lobster. See PROTOCOL.md.

Unchanged estimators: research/simulation/score.py (Study 3) and research/line_openings/run.py
(checkpoint 37). The only change is that held-out V2 folio groups are left out, via
research/program/v2.py. The held-out group list is never printed. Aggregate output only.

  .venv/bin/python -I -B research/targets_v2/run.py --raw-dir ~/.cache/voynich-transliterations > out.json
"""
import argparse
import hashlib
import importlib.util
import json
import platform
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SEED = 32061408  # Study 3's seed for the held-out components
INPUTS = ['research/simulation/score.py', 'research/signature/battery.py', 'research/line_openings/run.py',
          'research/program/v2.py', 'research/results/H_records.jsonl', 'research/metadata_audit/faces.csv',
          'research/simulation/results.json', 'research/line_openings/results.json',
          'research/targets_v2/PROTOCOL.md', 'research/targets_v2/run.py']


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def study3(V2, SC, sealed):
    B = SC.B
    sk = B.skeletons('eva')
    out = {}
    for s in 'AB':
        lines = [l for l in sk[s] if not V2.is_sealed(l['group'], sealed)]
        groups = {l['group'] for l in lines}
        assert len(groups) >= 5
        out[s] = dict(development_groups=len(groups), lines=len(lines), certain_tokens=B.certain_count(lines),
                      fit=SC.fit(lines), heldout=SC.heldout(lines, SEED), lines_length=SC.line_lengths(lines))
    return out


def checkpoint37(V2, LO, sealed, raw_dir):
    D = LO.Data(raw_dir)
    D.open_page = lambda page: page in D.groups and not V2.is_sealed(D.groups[page][0], sealed)
    out = {}
    for L in 'AB':
        H = LO.stratum_paras(D, D.H, LO.h_paragraphs, L, lambda r: LO.opening(r['segs']))
        names = LO.names_of(H)
        assert len(names) >= 5
        out[L] = LO.core(H, names, L)
    return out


def originals():
    s3 = json.loads((ROOT / 'research/simulation/results.json').read_text())['targets']
    lo = json.loads((ROOT / 'research/line_openings/results.json').read_text())['strata']
    return dict(study3={s: dict(fit=s3[s]['fit'], heldout=s3[s]['heldout'], lines_length=s3[s]['lines']) for s in 'AB'},
                checkpoint37={L: lo[L]['primary_H'] for L in 'AB'})


def deltas(new, old):
    out = {}
    for s in 'AB':
        d = {}
        for part in ('fit', 'heldout', 'lines_length'):
            d[part] = {k: (None if new[s][part][k] is None or old[s][part][k] is None
                           else new[s][part][k] - old[s][part][k]) for k in old[s][part]}
        out[s] = d
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True, help='directory holding ZL3b-n.txt (checkpoint 37 loader)')
    args = ap.parse_args()
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6', 'locked environment required'
    V2 = load('v2_filter', 'research/program/v2.py')
    sealed = V2.sealed_groups()
    SC = load('sim_score', 'research/simulation/score.py')
    LO = load('line_openings_run', 'research/line_openings/run.py')
    s3 = study3(V2, SC, sealed)
    c37 = checkpoint37(V2, LO, sealed, args.raw_dir)
    orig = originals()
    res = dict(author="Flo's Lobster", protocol='research/targets_v2/PROTOCOL.md', seed=SEED,
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               v2_sha256=V2.SHA256, sha256={p: sha(p) for p in INPUTS},
               study3_v2=s3, checkpoint37_v2=c37, original=orig,
               study3_delta=deltas(s3, orig['study3']))
    print(json.dumps(res, sort_keys=True, indent=1, allow_nan=False))


if __name__ == '__main__':
    main()
