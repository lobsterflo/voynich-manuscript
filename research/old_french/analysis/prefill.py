#!/usr/bin/env python3
"""Precompute only unvisited later-fold fits; exact frozen loop body. Flo's Lobster."""
import argparse,ast,inspect,json
from pathlib import Path
import run as R
import resume as Q
HERE=Path(__file__).resolve().parent

def main():
 p=argparse.ArgumentParser();p.add_argument('--output-dir',type=Path,required=True);a=p.parse_args()
 if (a.output_dir/'results.json.gz').exists():print('Results complete; no prefill.');return
 for name,digest in json.loads((HERE/'prefill_freeze.json').read_text())['files'].items():assert Q.sha(HERE/name)==digest
 french=Q.load_pickle(HERE/'resume_state/french_state.pkl.gz');vs=Q.load_pickle(HERE/'resume_state/voynich_segments.pkl.gz');_,models,vocab,refs,*_=french
 R.get_voynich=lambda mode:Q.voynich_from_cache(vs,mode);R.fit=Q.FitCache(a.output_dir/'fit_checkpoints')
 # Compile the original experiment setup and for-fold body verbatim. Omit only
 # final five-fold aggregation; primary runner performs that unchanged.
 node=ast.parse(inspect.getsource(R.experiment)).body[0];node.name='one_fold';kept=[];found=False
 for stmt in node.body:
  if isinstance(stmt,ast.For) and isinstance(stmt.target,ast.Name) and stmt.target.id=='fold':
   stmt.iter=ast.List(elts=[ast.Name(id='requested_fold',ctx=ast.Load())],ctx=ast.Load());kept.append(stmt);found=True;break
  kept.append(stmt)
 assert found;node.args.args.append(ast.arg(arg='requested_fold'));kept.append(ast.Return(value=ast.Subscript(value=ast.Name(id='folds',ctx=ast.Load()),slice=ast.Constant(value=0),ctx=ast.Load())));node.body=kept
 module=ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[]));space=dict(R.__dict__);exec(compile(module,'<unchanged frozen experiment fold body>','exec'),space)
 for fold in [4,3]:
  # The foreground runner is still in basic EVA when these future ch/sh folds
  # are scheduled. This finite, disjoint assignment avoids duplicate live fits.
  result=space['one_fold']('ch_sh',models,vocab,refs,fold);Q.packed(a.output_dir/('prefilled_ch_sh_fold'+str(fold)+'.json.gz'),result)
  print('Future ch/sh fold',fold,'saved; original aggregation remains with foreground runner.',flush=True)
if __name__=='__main__':main()
