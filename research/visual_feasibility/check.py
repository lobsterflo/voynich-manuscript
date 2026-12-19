"""Read-only aggregate checks. Flo's Lobster."""
from pathlib import Path
from hashlib import sha256
from math import comb
import json
D=Path(__file__).resolve().parent
if not __debug__: raise SystemExit('Assertions required')
r=json.loads((D/'results.json').read_text())
for k,f in [('audit','audit.py'),('protocol','PROTOCOL.md'),('filter','../program/seal_v2.py'),('script','../rosetta/preview_v2.py'),('engine','../rosetta/preview.py'),('manifest','../line_openings/results.json')]:
    assert r[k]==sha256((D/f).read_bytes()).hexdigest()
assert r['pdf_pages']==214 and r['canvas_count']==213 and r['simple_unique']==183
for k in ('groups','faces'):
    assert r['aligned'][k]>=r['herbal'][k]>=r['candidate'][k]>=5
    assert 5<=r['label_bearing'][k]<=r['aligned'][k]
assert r['ceiling']==r['sheets']//2 and r['matched']['pairs']<=r['ceiling']<r['design']['n']
assert r['support']==(r['matched']['pairs']>=10 and r['matched']['quires']>=5)
assert r['matched']['quires']<=r['quires']<=r['sheets']<=r['candidate']['groups']
for k in ('median_shift','mean_green','mean_stress_loss'): assert 0<r[k]<1
for n in range(1,38):
    null=alt=0
    for k in range(n,-1,-1):
        null+=comb(n,k)*.5**n; alt+=comb(n,k)*.7**k*.3**(n-k)
        if null<=.05 and alt>=.8:
            assert (n,k)==(37,24) and abs(alt-r['design']['power'])<1e-12
print('V0 aggregate checks passed; support:',r['support'])
