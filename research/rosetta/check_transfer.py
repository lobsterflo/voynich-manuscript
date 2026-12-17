"""Aggregate-only gate and table for TRANSFER.md · Flo's Lobster."""
import hashlib,json,statistics,sys
from pathlib import Path
if not __debug__:raise SystemExit('Assertions required')
base=Path(__file__).parent
r=json.loads(Path(sys.argv[1]).read_text());rows=r['folds'];assert len(rows)==15
assert hashlib.sha256((base/'transfer.py').read_bytes()).hexdigest()==r['script']
assert hashlib.sha256(bytes.fromhex(r['seed'])).hexdigest() in (base/'TRANSFER.md').read_text()
ok=True
print('| Channel | Bank | True S/P/L | False S/P/L | Wrong S/P/L | Gross S−local | Net S−local | Net S−P | Net S−L | Swap | Same | Wins | SD net S−P | Meets |')
print('|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for mode in ('fixed','changing','literal'):
    for bank in ('natural','crowded','negative') if mode=='fixed' else ('natural','crowded'):
        trials=[z[mode][bank] for z in rows];negative=bank=='negative';n=0 if negative else 20
        for trial in trials:
            for c in trial['counts'].values():
                assert min(c.values())>=0 and sum(c.values())==400 and c['wrong']+c['correct']<=n and c['false']<=400-n
        def totals(k):return [sum(z['counts'][a][k] for z in trials) for a in ('shared','pair','literal')]
        scores=[z['gross_over_local'] for z in trials]
        def delta(k,fee):return [(z['shared']-z.get(k,0)-fee)/400 for z in scores]
        pair=delta('pair',130);wins=sum(a>0 for a in pair)
        stats=[statistics.mean(delta(k,fee)) for k,fee in [('local',0),('local',130),('pair',130),('literal',130),('displaced',0),('same_lock',0)]]
        low=totals('false')[0]*100<=15*(400-n)
        if negative:passed=low and min(stats[1:4])<=0
        else:passed=low and totals('correct')[0]>=150 and min(stats[1:])>0 and wins>=10
        ok=ok and (passed==(mode=='fixed'))
        print('| '+' | '.join([mode,bank,*['/'.join(map(str,totals(k))) for k in ('correct','false','wrong')],*[f'{x:+.5f}' for x in stats],str(wins),f'{statistics.stdev(pair):.5f}',str(passed)])+' |')
print('\nOverall engineering gate:',ok)
for mode in ('fixed','changing','literal'):
    x=[z[mode] for z in rows];print('\n',mode,'correct / all training anchors:',sum(z['correct_anchors'] for z in x),'/',sum(z['anchors'] for z in x))
print('\nChanged letters recovered:',sum(z['fixed']['changed_recovered'] for z in rows),'/ 105; all seven in',sum(z['fixed']['changed_recovered']==7 for z in rows),'/ 15 folds.')
