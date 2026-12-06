#!/usr/bin/env python3
"""Post-first-batch exploratory controls, not additional blind discovery.
Run from repo root: python3 research/run_controls.py.
"""
import collections as C
import hashlib
import json
from analyze_structure import load, position, section_prediction, tokens, OUT

rows,_=load();prose=[r for r in rows if r['kind']=='P0']
# A conservative archive-defined subset. Not independently resegmented scan paragraphs.
continuation=[];prev=None
for r in prose:
    if prev and prev['page']==r['page'] and r['marker']=='+' and '<$>' not in prev['body']:
        continuation.append(r)
    prev=r
res={'continuation_only_position':position(continuation,'p'),
     'continuation_rows':len(continuation),
     'grouped_folio_section_null':section_prediction(prose,grouped_null=True)}
# Descriptive initial distribution within continuation subset (not reselected validation features).
res['continuation_initials']={s:C.Counter(tokens(r)[0][0] for r in continuation if r['split']==s and tokens(r) and tokens(r)[0]) for s in ['discovery','validation']}
(OUT/'controls.json').write_text(json.dumps(res,indent=2)+'\n')
manifest=json.loads((OUT/'source_manifest.json').read_text())
rescheck={p:hashlib.sha256(__import__('pathlib').Path(p).read_bytes()).hexdigest()==v['sha256'] for p,v in manifest.items()}
assert all(rescheck.values()),rescheck
(OUT/'integrity_check.json').write_text(json.dumps(rescheck,indent=2)+'\n')
print('continuation',json.dumps(res['continuation_only_position']['validation'],indent=2))
for m in ['tokens','eva_components']:
 d=res['grouped_folio_section_null'][m];print('grouped null',m,d['balanced_accuracy'],d['null'],d['p_upper'])
print('Source integrity:',rescheck)
