"""Read-only U1 checks and table generation. Flo's Lobster."""
from pathlib import Path
from hashlib import sha256
import json,sys,math
D=Path(__file__).resolve().parent
if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
r=json.loads((D/'results.json').read_text()); old=json.loads((D.parent/'neighbour_control/results.json').read_text())
one=json.loads((D.parent/'multilingual/results.json').read_text())
for key,path in [('m3',D.parent/'neighbour_control/results.json'),('protocol',D/'PROTOCOL.md'),('scorer',D/'probe.py')]:
    assert r[key]==sha256(path.read_bytes()).hexdigest()
for key in ('script','engine','manifest','seal_v2','filter','python','numpy'): assert r[key]==old[key]
assert set(r['panels'])=={'A','B'}
print("# U1 · Flo's Lobster\n\n[Report and definitions](README.md). Rules averaged across folds. Train/test = retained fractions; gap = largest absolute training mismatch vs corresponding BPE (pp). Eligible = targets with ≥3 units; span in original components among eligible. O/E = observed and expected counts at distance two. Residuals 1/2/3 and C2 in percentage points, all matched targets. [Panel labels](../multilingual/SOURCES.md).")
for st,panels in r['panels'].items():
    assert panels.keys()==old['panels'][st].keys() and len(panels)==12
    print(f'\n## {st} · disjoint gain in bits per target and fold wins out of five\n\n| H | Targets | Native | Fixed |\n|---|---:|---:|---:|')
    for k,z in panels['H'].items():
        n=z['targets']; assert n==one['panels'][st]['H']['targets']
        for f in ('native','fixed'): assert 0<=z[f+'_wins']<=5 and math.isfinite(z[f])
        if k=='raw': assert abs(z['fixed']/n-one['panels'][st]['H']['differential']['gains']['E_B'])<1e-8
        assert not (z['fixed']/n>=.01 and z['fixed_wins']>=4)
        print(f"| {k} | {n} | {z['native']/n:+.6f} ({z['native_wins']}) | {z['fixed']/n:+.6f} ({z['fixed_wins']}) |")
    for name,panel in panels.items():
        base=old['panels'][st][name]; n=base['n']; raw=panel['raw']
        assert set(panel)=={'raw','bpe16','bpe50','rand16','rand50'}|({'bench','extended'} if name=='H' else set())
        print(f'\n### {st} · {name} · {n} targets\n\n| Arm | Rules | Train | Test | Gap | Eligible | Span | Three units O/E | Residuals; C2 | Covered O/E | Residuals; C2 |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
        for k,z in panel.items():
            assert z['n']==n and z['original']==raw['original'] and z['training_raw']==4*z['original']
            assert z['training']<=z['training_raw'] and z['units']<=z['original']
            assert 0<z['eligible']<=n and z['span']>=3*z['eligible']
            if k.startswith('rand'):
                match=panel['bpe'+k[4:]]
                assert 0<=(match['training']-z['training'])/z['training_raw']<=z['gap_max']+1e-10
                assert not z['mismatch'] and z['gap_max']<=.02
            cols=[]
            for i in ('1','2','3'):
                assert 0<=z['units'+i]<=z['covered'+i]<=raw['units'+i]==base['observed']['prefix'][int(i)-1]
                assert 0<=z['unitsE'+i]<=z['coveredE'+i]+1e-8<=raw['unitsE'+i]+2e-8
                assert abs(raw['units'+i]-raw['unitsE'+i]-base['middle']['delta'][int(i)-1])<1e-8
            for f in ('units','covered'):
                a,b,c=[100*(z[f+i]-z[f+'E'+i])/n for i in ('1','2','3')]; assert abs(a)<1e-8
                cols.append(f"{z[f+'2']}/{z[f+'E2']:.2f} | 0/{b:+.3f}/{c:+.3f}; {b-(a+c)/2:+.3f}")
            print(f"| {k} | {z['rules']/5:.1f} | {z['training']/z['training_raw']:.4f} | {z['units']/z['original']:.4f} | {100*z.get('gap_max',0):.2f} | {z['eligible']/n:.1%} | {z['span']/z['eligible']:.2f} | "+' | '.join(cols)+' |')
