"""Read-only aggregate validation and tables. Flo's Lobster."""
from pathlib import Path
from hashlib import sha256
import json,sys,math
D=Path(__file__).resolve().parent
M=D.parent/'multilingual'
if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
r=json.loads((D/'results.json').read_text()); old=json.loads((M/'results.json').read_text())
for key,path in [('prior',M/'results.json'),('protocol',D/'PROTOCOL.md'),('scorer',D/'score.py')]:
    assert r[key]==sha256(path.read_bytes()).hexdigest()
for key in ('script','engine','manifest','seal_v2','filter','python','numpy'): assert r[key]==old[key]
assert set(r['panels'])=={'A','B'}
print("# M2 comparisons · Flo's Lobster\n\n[Report](README.md). Each triple is observed contrast minus local / length / link control contrast, percentage points. Last columns: changed slots under link control and raw / shuffled parity gain in bits per interior word. [Panel definitions](../multilingual/SOURCES.md).")
for s,panels in r['panels'].items():
    assert panels.keys()==old['panels'][s].keys()
    print(f'\n## {s}\n\n| Panel | Targets | C2 prefix | C2 suffix | C4 prefix | C4 suffix | Changed | Parity |\n|---|---:|---:|---:|---:|---:|---:|---:|')
    for name,x in panels.items():
        n=x['n']; assert 0<n==x['words']-5*x['runs'] and x['words']<=old['panels'][s][name]['words']
        assert math.isfinite(x['bits']+x['shuffled_bits'])
        for k in ('observed','local','length','links'):
            y=x[k]; reps=1 if k=='observed' else 19
            if reps>1: assert 0<=y['changed']<=1
            for f in ('prefix','suffix','identity'):
                assert len(y[f])==5 and all(type(a)==int and 0<=a<=n*reps for a in y[f])
                assert x['links'][f][1]==19*x['observed'][f][1]
                if f!='identity':assert all(a+b<=n*reps for a,b in zip(y[f],y['identity']))
        cols=[]; passed=x['links']['changed']>=.25
        for i in (1,3):
            for f in ('prefix','suffix'):
                vals=[]
                for k in ('local','length','links'):
                    residual=[19*a-b for a,b in zip(x['observed'][f],x[k][f])]
                    v=50*(2*residual[i]-residual[i-1]-residual[i+1])/(19*n)
                    vals.append(f'{v:+.3f}')
                    if i==3 or k!='links': passed &= v>0
                cols.append(' / '.join(vals))
        if s=='B' and name=='H':
            assert not passed and not x['bits']>max(0,x['shuffled_bits'])
        print(f"| {name} | {n} | "+' | '.join(cols)+f" | {x['links']['changed']:.1%} | {x['bits']:+.5f} / {x['shuffled_bits']:+.5f} |")
