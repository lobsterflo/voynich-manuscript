#!/usr/bin/env python3
"""Flo's Lobster — deterministic phase 2 passage sample; no source mutations.
python3 research/phase2_sample.py [--show discovery|validation]
"""
import argparse
import collections as C
import hashlib
import json
from pathlib import Path
import re
from analyze_structure import load, good
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'research/phase2';SEED='flo-phase2-408'
def rank(s):return hashlib.sha256((SEED+'|'+s).encode()).hexdigest()
def folio(r):return int(re.match(r'f(\d+)',r['page'])[1])
def main():
 p=argparse.ArgumentParser();p.add_argument('--show',choices=['discovery','validation']);a=p.parse_args()
 rows,_=load();OUT.mkdir(exist_ok=True)
 ordinal={r['source_line']:i for i,r in enumerate(rows)}
 # Numeric thirds of distinct herbal folios, not thirds of row count.
 hs=sorted({folio(r) for r in rows if r['meta'].get('I')=='H'})
 thirds=[set(hs[i*len(hs)//3:(i+1)*len(hs)//3]) for i in range(3)]
 specifications=[('discovery','H','prose',i) for i in range(3)]
 specifications += [('discovery',c,'labels' if c in ['A','Z'] else 'prose',None) for c in ['T','C','A','Z','B','P','S']]
 specifications += [('discovery',c,'labels',None) for c in ['B','P']]
 specifications += [('validation',c,'labels' if c in ['Z','A'] else 'prose',None) for c in ['H','B','P','S','Z','A']]
 used=set();samples=[]
 for idx,(split,cls,layout,third) in enumerate(specifications,1):
  groups=C.defaultdict(list)
  for r in rows:
   if r['meta'].get('I')!=cls or folio(r) in used:continue
   if third is not None and folio(r) not in thirds[third]:continue
   if layout=='prose' and r['kind']!='P0':continue
   if layout=='labels' and not r['kind'].startswith('L'):continue
   groups[r['page'],r['kind']].append(r)
  candidates=[]
  for (page,kind),rs in groups.items():
   for start in range(len(rs)-5):
    win=rs[start:start+6]
    key=f'{idx}|{page}|{kind}|{win[0]["line"]}'
    candidates.append((rank(key),win))
  if not candidates:raise RuntimeError(('unavailable',idx,cls,layout,third))
  _,win=min(candidates,key=lambda x:x[0]);used.add(folio(win[0]))
  selected=[]
  for r in win:
   loc=f'<{r["page"]}.{r["line"]},{r["marker"]}{r["kind"]};H>'
   selected.append(dict(locator=loc,body=r['body'],source_line=r['source_line'],tokens=good(r),segments=r['segments']))
  s=dict(id=f'D{idx:02}' if split=='discovery' else f'V{idx-12:02}',split=split,section=cls,layout=layout,
         page=win[0]['page'],kind=win[0]['kind'],meta=win[0]['meta'],lines=selected)
  s['usable_tokens']=sum(len(x['tokens']) for x in selected)
  selected_ordinals=[ordinal[r['source_line']] for r in win]
  s['consecutive_H_archive_records']=selected_ordinals==list(range(selected_ordinals[0],selected_ordinals[-1]+1))
  s['H_records_in_selected_span']=selected_ordinals[-1]-selected_ordinals[0]+1
  samples.append(s)
 payload=dict(authorship="Flo's Lobster",seed=SEED,source_sha256=hashlib.sha256((ROOT/'resources/LSI_ivtff_0d.txt').read_bytes()).hexdigest(),
              algorithm='Minimum SHA256(seed|spec-index|page|kind|window-first-line) among six-record windows; distinct folio numbers; herbal thirds by distinct numeric folios',samples=samples)
 (OUT/'sample.json').write_text(json.dumps(payload,indent=2)+'\n')
 counts=dict(passages=len(samples),records=sum(len(s['lines']) for s in samples),usable_tokens=sum(s['usable_tokens'] for s in samples),
             sections=C.Counter(s['section'] for s in samples),layouts=C.Counter(s['layout'] for s in samples),
             min_folio=min(used),max_folio=max(used),pages=[s['page'] for s in samples],
             text_characters=sum(len(l['locator'])+len(l['body']) for s in samples for l in s['lines']),
             split_tokens={sp:sum(s['usable_tokens'] for s in samples if s['split']==sp) for sp in ['discovery','validation']},
             discontinuous_prose=[s['id'] for s in samples if s['layout']=='prose' and not s['consecutive_H_archive_records']])
 counts['token_counter_unavailable']='tiktoken encoding cache absent; earlier fetch failed ConnectionError; no repeated network request'
 counts['approx_excerpt_model_tokens']=round(counts['text_characters']/3)
 (OUT/'coverage.json').write_text(json.dumps(counts,indent=2)+'\n')
 print(json.dumps(counts))
 if a.show:
  for s in samples:
   if s['split']!=a.show:continue
   print(f'\n{s["id"]} {s["section"]}/{s["layout"]} {s["page"]} ({s["usable_tokens"]} usable tokens)')
   for l in s['lines']:print(l['locator'],l['body'])
if __name__=='__main__':main()
