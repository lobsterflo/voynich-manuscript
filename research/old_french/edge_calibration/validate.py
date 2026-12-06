#!/usr/bin/env python3
"""Independent fixtures and preservation checks. Flo's Lobster."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import hashlib,json,subprocess
import numpy as np
import run as R
H=Path(__file__).resolve().parent

def main():
 d=json.loads((H/'results.json').read_text());again=H/'rerun.json'
 subprocess.run([sys.executable,'-B',str(H/'run.py'),'--output',str(again)],check=True)
 assert (H/'results.json').read_bytes()==again.read_bytes();again.unlink()
 tr=[dict(id='train',group='train',unit='train',fold=0,metadata={},words=['ab','bb',None,'ca','bc','ab'])]
 te=[dict(id='test',group='test',unit='test',fold=1,metadata={},words=['zb','bc',None,'ab','za'])]
 rows,K=R.prepare(tr+te);tables=R.tables(rows,K);m=R.E.Model(tr);actual=m.score(te)['test'];fast=R.score({'test':tables['test']},[None,R.model(tables['train']['table'],K)],K)['test']
 assert abs(fast['gain_sum']-(actual['baseline']-actual['context']))<1e-12
 assert fast['tokens']==actual['tokens'] and fast['adjacencies']==actual['adjacencies']==2
 for value in d['results'].values():
  zs=list(value['per_text_or_folio'].values());a=value['observed'];assert sum(z['tokens'] for z in zs)==a['tokens'];assert abs(a['baseline_bits_per_token']-a['context_bits_per_token']-a['gain'])<1e-12
  assert sum(f['test_tokens'] for f in value['folds'])==a['tokens']
  for z in zs:assert abs(z['baseline_loss_sum']-z['context_loss_sum']-z['gain_sum'])<1e-8
  for c in value['controls'].values():assert all(x['tokens']==a['tokens'] and x['adjacencies']==a['adjacencies'] for x in c)
 for p,h in d['protected_sha256'].items():assert R.sha(R.ROOT/p)==h,p
 sources=R.E.W.integrity()
 # Existing pushed artifacts must still equal the local remote-tracking checkpoint.
 assert subprocess.check_output(['git','rev-parse','HEAD']).strip()==subprocess.check_output(['git','rev-parse','origin/main']).strip()
 subprocess.run(['git','diff','--exit-code','HEAD','--','research','resources'],check=True)
 R.dump(H/'validation.json',dict(authorship="Flo's Lobster",passed=True,byte_identical_rerun=True,fixture_with_oov_and_resets=True,source_manifest=sources,protected_files=len(d['protected_sha256']),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),protocol_sha256=R.sha(H/'PROTOCOL.md'),script_sha256=R.sha(H/'run.py'),results_sha256=R.sha(H/'results.json')))
 print('Rerun, predictor/OOV/reset fixtures, totals, pushed-state and preservation checks passed.')
if __name__=='__main__':main()
