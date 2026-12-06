#!/usr/bin/env python3
"""Validate punctuation sensitivity aggregates and source identity. Flo's Lobster."""
import hashlib,json
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((H/'punct_reset_results.json').read_text())
assert d['input_sha256']==sha(H.parent/'bfm2026'/'texts.zip')
assert d['protocol_sha256']==sha(H/'PUNCT_RESET_PROTOCOL.md')
r=json.loads((H/'results.json').read_text())['results']['BFM']['observed'];base=d['source_text_only'];pun=d['punctuation_resets']
assert base['tokens']==r['tokens']==d['tokens']==6259603
assert base['adjacencies']==r['adjacencies']==6259386 and base['resets']==217
assert abs(base['gain_bits_per_token']-r['gain'])<1e-12
for z in [base,pun]:
 fs=z['folds'];assert sum(f['test_tokens'] for f in fs)==z['tokens']
 assert sum(f['test_resets'] for f in fs)==z['resets']
 assert abs(sum(f['gain_bits_per_token']*f['test_tokens'] for f in fs)/z['tokens']-z['gain_bits_per_token'])<1e-12
assert pun['tokens']==base['tokens'] and pun['resets']>=base['resets']
assert abs(d['delta_bits_per_token']-(pun['gain_bits_per_token']-base['gain_bits_per_token']))<1e-15
assert d['delta_bits_per_token']>0 and all(f['gain_bits_per_token']>0 for f in pun['folds'])
print('Source hash, frozen-protocol hash, stream reconciliation, fold totals, weighted gain and punctuation-reset invariants passed.')
