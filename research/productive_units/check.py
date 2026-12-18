"""Read-only aggregate checks and tables. Flo's Lobster."""
from pathlib import Path
from hashlib import sha256
import json,sys,math
D=Path(__file__).resolve().parent
if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
r=json.loads((D/'results.json').read_text()); post=json.loads((D/'pooling.json').read_text()); old=json.loads((D.parent/'unit_sensitivity/results.json').read_text())
for src,key,path in [(r,'u1','../unit_sensitivity/results.json'),(r,'protocol','PROTOCOL.md'),(r,'scorer','run_u2.py'),(post,'primary','results.json'),(post,'code','pooling.py'),(post,'diagnostic','DIAGNOSTIC.md')]:
    assert src[key]==sha256((D/path).read_bytes()).hexdigest()
for key in ('script','engine','manifest','seal_v2','filter','python','numpy'): assert r[key]==post[key]==old[key]
assert set(r['panels'])==set(post['panels'])=={'A','B'}
print("# U2 · Flo's Lobster\n\n[Report](README.md) · [Panels](../multilingual/SOURCES.md). Types counted once per fold. Loss and gain in bits per word; R is baseline, S vs R, others vs S. P0–P3 are post-hoc controls. Wins on fold types. Triple counts: all / familiar roles / first, middle and last separately replaceable. Dash: inapplicable or suppressed.")
for st,panels in r['panels'].items():
    assert set(panels)==set(post['panels'][st])==set(old['panels'][st])|{'columns','machine'}
    for name,v in panels.items():
        n=v['sizes']; q=v['scores']; t=n['types']; a=n['tokens']
        assert 0<t<=a<=n['all_tokens'] and t<=n['all_types']<=n['all_tokens']
        print(f"\n## {st} · {name}\n\nUnseen types {t}/{n['all_types']}, tokens {a}/{n['all_tokens']}, unknown components in unseen types {n['unknown']}.\n\n| Model | Type loss | Gain | Token loss | Gain | Wins | Triples |\n|---|---:|---:|---:|---:|---:|---|")
        arms=['R','S','bpe16','rand16','bpe50','rand50']; assert set(q)==set(arms)
        gains={}
        for k in arms+['P0','P1','P2','P3']:
            y=q[k] if k in q else post['panels'][st][name][k[1]]
            base=q['R' if k in ('R','S') else 'S']; triple='—'
            if 'units' in y and name in old['panels'][st]:
                assert all(y[b]==old['panels'][st][name][k][b] for b in ('units','training'))
            if 'triples' in y:
                assert 0<y['triples']<=t and all(0<=y[j]<=y['roles']<=y['triples'] for j in ('first','middle','last'))
                triple='/'.join(str(y[j]) for j in ('triples','roles','first','middle','last'))
            assert 0<y['type_bits']<=y['token_bits'] and 0<=y.get('wins',0)<=5
            g=(base['type_bits']-y['type_bits'])/t; h=(base['token_bits']-y['token_bits'])/a; gains[k]=g
            print(f"| {k} | {y['type_bits']/t:.4f} | {g:+.4f} | {y['token_bits']/a:.4f} | {h:+.4f} | {y.get('wins','—')} | {triple} |")
        if name=='H':
            assert gains['P1']>max(gains[k] for k in arms[2:])
            if st=='B': assert gains['bpe16']<gains['rand16'] and q['bpe16']['wins']==3
