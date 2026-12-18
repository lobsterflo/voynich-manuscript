"""Post-result control only. Flo's Lobster."""
from pathlib import Path
import sys,json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
import run_u2 as x
orig=x.keys


def keys(prefix,remaining,enc):
    ks=orig(prefix,remaining,enc); pos=ks[-5][1]
    return ks[:-4]+[(k,pos,prefix[-i:] if i else '') for i,k in enumerate(x.ARMS)]


def analyse(rows,certain):
    old=json.loads((D/'results.json').read_text())
    assert x.m.p.digest(Path(x.__file__))==old['scorer']
    x.keys=keys
    result=x.analyse(rows,certain)
    for st,panels in result['panels'].items():
        for name,z in panels.items():
            ref=old['panels'][st][name]; assert ref['sizes']==z['sizes']
            q=z['scores']; assert all(q[k]==ref['scores'][k] for k in ('R','S'))
            panels[name]={str(i):{a:q[k][a] for a in ('token_bits','type_bits','wins')} for i,k in enumerate(x.ARMS)}
    return dict(panels=result['panels'],primary=x.m.p.digest(D/'results.json'),
                diagnostic=x.m.p.digest(D/'DIAGNOSTIC.md'),code=x.m.p.digest(Path(__file__)))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['--development']: raise SystemExit('Development only')
    x.check()
    try:
        x.m.p.collect,x.m.p.analyse=x.m.collect,analyse
        x.m.entry.run()
    except Exception: raise SystemExit('Blocked without releasing inputs') from None
