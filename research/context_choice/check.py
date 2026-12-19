"""Aggregate C1 checks and table reproduction. Flo's Lobster."""
from pathlib import Path
from hashlib import sha256
import json,sys
D=Path(__file__).resolve().parent
if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
r=json.loads((D/'results.json').read_text()); old=json.loads((D.parent/'position_paths/results.json').read_text())
for key,path in [('u3','../position_paths/results.json'),('protocol','PROTOCOL.md'),('scorer','choice.py')]:
    assert r[key]==sha256((D/path).read_bytes()).hexdigest()
for key in ('script','engine','manifest','seal_v2','filter','python','numpy'): assert r[key]==old[key]
assert set(r['panels'])=={'A','B'}
print("# C1 · Flo's Lobster\n\n[Report](README.md) · [Panel names](../multilingual/SOURCES.md). Accuracy includes half credit for ties. Ranges: fixed-fit group resampling, not independent pair intervals. Wins are folds above half; used slots counted once per arm.")
for st,panels in r['panels'].items():
    assert panels.keys()==old['panels'][st].keys() and len(panels)==14
    for name,y in panels.items():
        print(f'\n## {st} · {name}\n\n| Arm | Slots used/eligible | Pairs | Model | Right | Tied | Wrong | Accuracy | Group mean | Spread | Wins |\n|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|')
        for arm in ('all','clean'):
            z=y[arm]
            if not z: print(f'| {arm} suppressed |'+' — |'*10);continue
            n=z['pairs']; assert 2<=z['used']<=min(2*n,z['eligible']) and z['eligible']<=old['panels'][st][name]['sizes']['all_tokens']
            assert n<=y['all']['pairs'] and z['used']<=y['all']['used'] and n<=z['used']*(z['used']-1)//2
            for k in ('left','right','both','full'):
                x=z[k]; tie=x['ties']; win,rem=divmod(x['credit2']-tie,2); lost=n-win-tie
                assert rem==0 and min(win,lost,tie)>=0 and 0<=x['wins']<=5 and 0<=x['balanced']<=1
                lo,hi=x['spread']; assert 0<=lo<=hi<=1
                print(f"| {arm} | {z['used']}/{z['eligible']} | {n} | {k} | {win} | {tie} | {lost} | {(win+.5*tie)/n:.2%} | {x['balanced']:.2%} | {lo:.2%}–{hi:.2%} | {x['wins']} |")
b=r['panels']['B']; z=b['H']['all']; x=z['both']; clean=b['H']['clean']
assert z['complete'] and z['pairs']>=300 and x['credit2']/(2*z['pairs'])<.53
assert x['spread'][0]>.5 and x['balanced']>.5 and x['wins']>=4
assert clean['pairs']>=100 and clean['both']['credit2']>clean['pairs']
for k in ('columns','machine'):
    q=b[k]['all']; assert q['pairs']>=100 and q['both']['credit2']/(2*q['pairs'])<.53
