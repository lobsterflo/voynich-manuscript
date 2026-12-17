"""Read-only aggregate checks and optional table reproduction. Flo's Lobster."""
from hashlib import sha256
from pathlib import Path
import json,sys,math
D=Path(__file__).resolve().parent
NAMES={'H':'Voynich H','hebrew':'Hebrew','hebrew_fold':'Hebrew folded','hebrew_alt':'Hebrew alternate','arabic':'Arabic','latin_alc':'Latin','latin_reduced':'Latin reduced','french':'French','italian_wikisource':'Italian','occitan_cometa':'Occitan','german_ref':'Early New High German','german_rem':'Middle High German'}


def verify(r):
    for key,f in [('adapter','run.py'),('source_manifest','sources.json'),('protocol','PROTOCOL.md'),('importer','sources.py'),('d2','../differential/streams.py'),('d3','../differential/position.py'),('script','../rosetta/preview_v2.py'),('engine','../rosetta/preview.py'),('filter','../program/seal_v2.py'),('manifest','../line_openings/results.json')]:
        assert r[key]==sha256((D/f).read_bytes()).hexdigest()
    assert r['seal_v2']=='c792a796455c18c33f74de8dc703b595ecc264f2f90cb2a7d59748310c4b9508'
    assert set(r['panels'])=={'all','A','B'}
    for label,panels in r['panels'].items():
        assert set(panels)==({'H'} if label=='all' else set(NAMES))
        for name,x in panels.items():
            assert panels['H']['words']==x['words']+x.get('empty',0)
            if name!='latin_reduced':assert x['runs']==panels['H']['runs'] and not x.get('empty')
            assert abs(x['bigram']-x['shuffled_gain']-x['net_gain'])<1e-10
            obs=x['observed'];assert len(obs)==5 and obs[0]['n']==x['words']-x['runs'] and obs[2]['n']==x['targets']
            sizes=[x['words']]+[z['n'] for z in obs];assert all(a>=b>=c and a-b>=b-c for a,b,c in zip(sizes,sizes[1:],sizes[2:]))
            for k in ('observed','within','length'):
                for z,base in zip(x[k],obs,strict=True):
                    assert z['n']==base['n']
                    for field in ('suffix','prefix','near'):
                        assert 0<=z[field]<=z['n']-z['exact']+1e-10
                    if k!='observed':assert all(abs(19*v-round(19*v))<1e-8 for v in z.values())
            for key,field in [('repeat','exact'),('near','near')]:
                exp=x['within'][0][field]
                if exp:assert abs(x[key]*exp-obs[0][field])<1e-9
                else:assert x[key] is None
            z=x['differential']
            for k,v in z['gains'].items():
                assert abs(v-z['bits'][k[2]]+z['bits'][k[0]])<1e-10 and 0<=z['wins'][k]<=5
    pooled=r['panels']['all']['H'];assert (pooled['words'],pooled['observed'][0]['prefix'],pooled['observed'][0]['exact'])==(27006,890,218)


def tables(r):
    print("# M1 detailed tables · Flo's Lobster\n\n[Interpretation and methods](README.md). O/E = observed / within-run shuffle mean; 19 shuffles per control. Brackets: fixed-prediction cluster resampling spread, not language confidence intervals. Δ = raw gain minus mean gain after shuffle and refit. P = prefix class, E disjoint, J overlapping, B length and R spelling.\n")
    for label in ('A','B','all'):
        panels=r['panels'][label]
        print(f'## {label} layout\n\n| Panel | Words | Exact O/E counts | Ratio [spread] | One-edit O/E counts | Ratio | Bigram bits/token [spread] | Δ | P E−B | P E−R | P J−R |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
        for k,name in NAMES.items():
            if k not in panels:continue
            x=panels[k];o=x['observed'][0];u=x['within'][0];g=x['differential']['gains']
            def span(key):
                a,b=x['spread'][key];return f'[{a:.3f}, {b:.3f}]'
            print(f"| {name} | {x['words']} | {o['exact']}/{u['exact']:.2f} | {x['repeat']:.3f} {span('repeat')} | {o['near']}/{u['near']:.2f} | {x['near']:.3f} | {x['bigram']:+.3f} {span('gain')} | {x['net_gain']:+.3f} | {g['E_B']:+.4f} | {g['E_R']:+.4f} | {g['J_R']:+.4f} |")
        print('\nRates: **observed % / within-run shuffled % / length-preserving shuffled %**. Edge matches require different words sharing ≥3 initial or final components. Lag 2 = one intervening word.\n\n| Panel | Lag | Pairs | Prefix | Suffix | Identical | One edit |\n|---|---:|---:|---:|---:|---:|---:|')
        for k,name in NAMES.items():
            if k not in panels:continue
            x=panels[k]
            for i,z in enumerate(x['observed']):
                values=[' / '.join(f"{100*x[arm][i][metric]/z['n']:.3f}" for arm in ('observed','within','length')) for metric in ('prefix','suffix','exact','near')]
                print(f"| {name} | {i+1} | {z['n']} | "+' | '.join(values)+' |')
        print()


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3):raise SystemExit('Locked interpreter required')
    r=json.loads((D/'results.json').read_text());verify(r)
    if sys.argv[1:]==['--tables']:tables(r)
    else:print('25 panels checked; 125 lag rows; 2 order controls; hashes and arithmetic verified')
