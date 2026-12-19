"""M3 aggregate checks and complete tables. Flo's Lobster."""
from pathlib import Path
from hashlib import sha256
import json,sys,math
D=Path(__file__).resolve().parent
P=D.parent/'matched_lags'
if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
r=json.loads((D/'results.json').read_text()); old=json.loads((P/'results.json').read_text())
for key,path in [('m2',P/'results.json'),('protocol',D/'PROTOCOL.md'),('scorer',D/'run_m3.py')]:
    assert r[key]==sha256(path.read_bytes()).hexdigest()
for key in ('script','engine','manifest','seal_v2','filter','python','numpy'): assert r[key]==old[key]
assert set(r['panels'])=={'A','B'}
print("# M3 · Flo's Lobster\n\n[Report](README.md). Residuals are observed minus expected, percentage points. C2 subtracts the average residual at 1 and 3 from that at 2. Brackets are descriptive group resampling ranges for distance two. Asterisk: fewer than 25% of target words change. [Panels](../multilingual/SOURCES.md).")
for s,panels in r['panels'].items():
    assert panels.keys()==old['panels'][s].keys() and len(panels)==12
    for name,x in panels.items():
        n=x['n']; prior=old['panels'][s][name]
        assert n==prior['n'] and x['observed']==prior['observed']
        print(f'\n## {s} · {name} · {n} targets\n\n| Control | Changed | Can change | Feature | Lag 1 | Lag 2 | Lag 3 | C2 | Lag 2 spread |\n|---|---:|---:|---|---:|---:|---:|---:|---:|')
        passed=True
        for k in ('middle','middle_length','local','local_length'):
            y=x[k]; assert y and y['supported'] and len(y['delta'])==9
            mobile=y['changed']; assert 0<=mobile<=y.get('possible',1)+1e-10<=1+1e-10
            possible=f"{y['possible']:.2%}" if 'possible' in y else '—'
            for i,f in enumerate(('prefix','suffix','identity')):
                delta=y['delta'][3*i:3*i+3]; assert abs(delta[0])<1e-8
                for count,d in zip(x['observed'][f][:3],delta):
                    e=count-d; assert -1e-8<=e<=n+1e-8
                    if k.startswith('local'): assert abs(39*e-round(39*e))<1e-7
                a,b,c=[100*t/n for t in delta]; peak=b-(a+c)/2; spread='—'
                if k.startswith('middle'):
                    lo,hi=y['spread'][3*i+1]; assert -100<=lo<=hi<=100
                    spread=f'[{lo:+.3f}, {hi:+.3f}]'
                    if not i and k=='middle': passed &= lo>0
                if not i: passed &= min(b,peak)>0 and mobile>=.25
                mark='∗' if mobile<.25 else ''
                print(f'| {k} | {mobile:.2%}{mark} | {possible} | {f} | 0 | {b:+.3f} | {c:+.3f} | {peak:+.3f} | {spread} |')
        if s=='B' and name=='H': assert not passed
