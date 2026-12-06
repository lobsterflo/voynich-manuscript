#!/usr/bin/env python3
"""Evaluate frozen keys using saved derived segments only. Flo's Lobster."""
import gzip,json
from pathlib import Path
import resume as Q
import run as R
import stability_audit as S
from prepare import dump
HERE=Path(__file__).resolve().parent
if __name__=='__main__':
 state=Q.load_pickle(HERE/'resume_state/voynich_segments.pkl.gz');R.get_voynich=lambda mode:Q.voynich_from_cache(state,mode)
 results=json.loads(gzip.decompress((HERE/'results.json.gz').read_bytes()));dump(HERE/'stability_audit.json',S.evaluate(results));print('Discovery-weighted mapping evaluation saved; original text bodies not read.')
