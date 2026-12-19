"""Read-only aggregate checks and U3 tables. Flo's Lobster."""
from pathlib import Path
from hashlib import sha256
import json,sys,math
D=Path(__file__).resolve().parent
if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
r=json.loads((D/'results.json').read_text()); old=json.loads((D.parent/'productive_units/results.json').read_text())
for key,path in [('u2','../productive_units/results.json'),('protocol','PROTOCOL.md'),('scorer','paths_u3.py')]:
    assert r[key]==sha256((D/path).read_bytes()).hexdigest()
for key in ('script','engine','manifest','seal_v2','filter','python','numpy'): assert r[key]==old[key]
assert set(r['panels'])=={'A','B'}
print("# U3 · Flo's Lobster\n\n[Report and definitions](README.md) · [Panel names](../multilingual/SOURCES.md). Hard coverage P/T1/T2; soft loss bits/word before position, gains from position and second character with fold wins. Types are unfamiliar types once per fold. NA = suppressed.")
for st,panels in r['panels'].items():
    assert panels.keys()==old['panels'][st].keys() and len(panels)==14
    print(f'\n## {st} · coverage and prediction\n\n| Panel | Sample | N | P | T1 | T2 | Initial loss | Add position | Add second |\n|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for name,y in panels.items():
        assert y['sizes']==old['panels'][st][name]['sizes']
        for label in ('tokens','types'):
            z=y[label]; n=y['sizes']['all_tokens' if label=='tokens' else 'types']; bound=n; vals=[]
            for i in range(3):
                k=z['accept'+str(i)]
                if k is None: vals.append('NA');continue
                assert 0<=k<=bound; bound=k; vals.append(f'{k/n:.2%}')
                if name=='machine': assert k==n
            loss=[z['loss'+str(i)]/n for i in range(3)]
            assert all(math.isfinite(a) and a>0 for a in loss)
            for i in (1,2):
                wins=z['wins'+str(i)]; assert 0<=wins<=5
                if wins==5: assert loss[i]<loss[i-1]
                vals.append(f'{loss[i-1]-loss[i]:+.4f} ({wins})')
            vals.insert(3,f'{loss[0]:.4f}')
            print(f'| {name} | {label} | {n} | '+ ' | '.join(vals)+' |')
    print('\nSupport on common accepted tokens. Mean log2 counts given length. V = training vocabulary (floor 1); Empty = tokens without a training word of that length. Final column: tightest rule bits per component.\n\n| Panel | Set | N | Length | P | T1 | T2 | V | Empty | Bits/component |\n|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for name,y in panels.items():
        for j in (1,2):
            if 'common'+str(j) not in y: continue
            q=y['common'+str(j)]; n=q['n']; assert n==y['tokens']['accept'+str(j)] and 0<=q['empty']<=n
            a=[q[str(i)]/n for i in range(j+1)]; assert all(b>=c-1e-8 for b,c in zip(a,a[1:]+[q['vocab']/n]))
            if name=='machine': assert all(v==12 for v in a)
            print(f"| {name} | T{j} | {n} | {q['components']/n:.3f} | "+' | '.join(f'{v:.3f}' for v in a)+(' | —' if j==1 else '')+f" | {q['vocab']/n:.3f} | {q['empty']} | {q[str(j)]/q['components']:.3f} |")
