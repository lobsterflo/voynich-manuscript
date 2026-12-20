"""Portable runner for the V2 target recomputation. Flo's Lobster. See PROTOCOL.md and README.md.

Same computation and same output as run.py, which stays frozen (results.json records its hash).
run.py builds checkpoint 37's loader, `line_openings/run.py` `Data`, which also reads the retired
V1 exclusion file and the ZL transcription when it starts, although neither is used here. This
runner replaces only that loader with a V2-only equivalent: H records, faces, folio groups and the
V2 page filter. It needs no V1 file and no --raw-dir. Its output is byte-identical to run.py's on
the same platform.

  .venv/bin/python -I -B research/targets_v2/run_portable.py > out.json
"""
import csv
import importlib.util
import json
import platform
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class V2Data:
    """The parts of checkpoint 37's Data that stratum_paras uses, with the V2 page filter."""

    def __init__(self, LO, V2, sealed):
        self.faces = {r['page']: r for r in csv.DictReader((ROOT / 'research/metadata_audit/faces.csv').open())}
        self.groups = LO.B.page_groups()
        self.open_page = lambda page: page in self.groups and not V2.is_sealed(self.groups[page][0], sealed)
        self.H = [json.loads(l) for l in (ROOT / 'research/results/H_records.jsonl').open()]
        for r in self.H:
            r['segs'] = LO.nonempty(r['segments'])

    def lang(self, page):
        return self.faces[page]['currier_language_strict']

    def group(self, page):
        return self.groups[page][0]

    def fold(self, page):
        return self.groups[page][1]


def main():
    assert platform.python_version() == '3.12.3' and np.__version__ == '2.4.6', 'locked environment required'
    R = load('targets_v2_run', 'research/targets_v2/run.py')
    V2 = load('v2_filter', 'research/program/v2.py')
    sealed = V2.sealed_groups()
    SC = load('sim_score', 'research/simulation/score.py')
    LO = load('line_openings_run', 'research/line_openings/run.py')
    s3 = R.study3(V2, SC, sealed)
    D = V2Data(LO, V2, sealed)
    c37 = {}
    for L in 'AB':
        H = LO.stratum_paras(D, D.H, LO.h_paragraphs, L, lambda r: LO.opening(r['segs']))
        names = LO.names_of(H)
        assert len(names) >= 5
        c37[L] = LO.core(H, names, L)
    orig = R.originals()
    res = dict(author="Flo's Lobster", protocol='research/targets_v2/PROTOCOL.md', seed=R.SEED,
               environment=dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform()),
               v2_sha256=V2.SHA256, sha256={p: R.sha(p) for p in R.INPUTS},
               study3_v2=s3, checkpoint37_v2=c37, original=orig,
               study3_delta=R.deltas(s3, orig['study3']))
    print(json.dumps(res, sort_keys=True, indent=1, allow_nan=False))


if __name__ == '__main__':
    main()
