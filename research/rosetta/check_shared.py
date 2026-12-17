"""Direct checks and aggregate gates for synthetic shared rules. Flo's Lobster."""
from pathlib import Path
import hashlib, itertools, json, math, statistics, sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import shared as s


def fixtures():
    rules=np.array([r for r in itertools.permutations(range(8)) if sum(x!=i for i,x in enumerate(r))==4
                    and all(r[r[i]]==i for i in range(8))])
    assert np.array_equal(rules,s.RULES) and len(rules)==210
    rng=np.random.default_rng(128)
    x,y,_=s.bank(rng,5,'absent',4)
    y[0]=rules[4,x[0,0]]; y[1]=rules[4,x[1,0]]; y[1,10]=(y[1,10]+1)%8
    y[2]=x[2,0]; x[3,1]=x[3,0]; y[3]=rules[4,x[3,0]]
    alt=rng.integers(8,size=(200,8))
    for v in (4,8,24):
        a,b=s.visible((x,y),v)
        xx=x.copy(); yy=y.copy();xx[:,:,12:20]=0;yy[:,12:20]=0
        assert all(np.array_equal(i,j) for i,j in zip((a,b),s.visible((xx,yy),v)))
        m,t=s.matches(a,b)
        brute=(rules[:,a]==b[:,None,:]).sum(axis=-1).transpose(1,2,0)
        assert np.array_equal(m,brute) and np.array_equal(t,(a==b[:,None,:]).sum(axis=-1))
        ratios=8.**v*.9**brute*(.1/7)**(v-brute)
        score=np.log(.95+.05*ratios.mean(axis=1)).sum(axis=0)
        assert s.fit(a,b)==int(np.flatnonzero(score>=score.max()-1e-10)[0])
        for l in range(5):
            dec,r=s.decisions(m[l],t[l],s.ratios(v),4,5)
            if v==4:assert all(j==-1 for _,j in dec)
            if l==3:assert dec[0][1]==-1
            inv,_=s.decisions(m[l,::-1],t[l,::-1],s.ratios(v),4,5)
            assert all((u==w==-1 or u+w==199) for (_,u),(_,w) in zip(dec,inv))
            # Independently integrate the latent rule and donor with explicit prior masses.
            gap=x[l,:,12:20];truth=y[l,12:20];u=8.**-8
            def direct(rr,keys,mid):
                masses=.05/200/len(keys)*rr
                norm=.95+masses.sum();q=masses.sum(axis=1)/norm
                if q.max()<=.5+1e-12:return u,-1
                j=int(q.argmax());ch=np.where(keys[:,mid[j]]==truth,.9,.1/7).prod(axis=1)
                return (masses[j]@ch+(norm-masses[j].sum())*u)/norm,j
            left,j=direct(ratios[l,:,4:5],rules[4:5],gap)
            right,k=direct(ratios[l],rules,gap)
            swap,_=direct(ratios[l,:,4:5],rules[4:5],alt)
            assert (dec[0][1],dec[1][1])==(j,k)
            vals=s.evaluate(dec,r,4,5,gap,alt,truth,0)
            assert abs(vals[0]-math.log2(left/right))<1e-8 and abs(vals[3]-math.log2(left/swap))<1e-8
    for q in (0.,.51,.99,1.):
        assert abs(sum(s.mix(q,(.9**i)*(.1/7)**(8-i))*math.comb(8,i)*7**(8-i) for i in range(9))-1)<1e-10
    assert s.posterior(np.array([3800.,0.]))[1]==-1
    assert s.fit(np.zeros((1,200,8),dtype=int),np.zeros((1,8),dtype=int))==0
    print('Direct matching, masking, permutation, posterior, tie, likelihood and replacement checks passed')


def validate(path):
    d=json.loads(Path(path).read_text());pilot=d['mode']=='pilot';n=8 if pilot else 32
    assert d['script']==hashlib.sha256(Path(s.__file__).read_bytes()).hexdigest()
    h=hashlib.sha256(bytes.fromhex(d['seed'])).hexdigest();assert f"- {d['mode']}: `{h}`" in (s.HERE/'SHARED_V3.md').read_text()
    assert set(d['worlds'])==({'shared'} if pilot else set(s.FAMILIES))
    pooled=absent=0;ok=True
    for f,worlds in d['worlds'].items():
        assert len(worlds)==n and all(w['16']['links']==w['32']['links'] for w in worlds)
        for length in ('16','32'):
            rows=[w[length] for w in worlds];nq=n*512;links=sum(r['links'] for r in rows)
            if f=='absent':assert links==0
            for r in rows:
                for c in r['counts'].values():
                    assert sum(c.values())==512 and min(c.values())>=0 and c['false']<=512-r['links'] and c['correct']+c['wrong']<=r['links']
                b=r['bits'];assert all(math.isfinite(x) for x in b.values())
                assert abs(b['pair']-b['readout']-b['confidence']-b['selection'])<1e-8
                score=b['pair']>=33.6 and b['local']>8 and b['identity']>8
                qual=score and b['replacement']>0 and b['readout']>0 and r['links']>0 and 2*r['counts']['shared']['correct']>=r['links']
                assert (score,qual)==(r['score'],r['qualifies'])
            qual=sum(r['qualifies'] for r in rows);score=sum(r['score'] for r in rows);rec=sum(r.get('recovered',False) for r in rows)
            net=[(r['bits']['pair']-8)/512 for r in rows];mean=statistics.mean(net)
            counts={k:[sum(r['counts'][k][z] for r in rows) for z in ('correct','false','wrong','abstain')] for k in rows[0]['counts']}
            print(f,length,'links',links,'keys',rec,'score',score,'qual',qual,'net mean/sd',round(mean,6),round(statistics.stdev(net),6),counts)
            if f=='shared':print('gross/query',{k:round(sum(r['bits'][k] for r in rows)/nq,6) for k in rows[0]['bits']})
            if length=='16':
                pooled+=counts['shared'][1];absent+=nq-links
                if pilot:ok=rec>=6
                else:ok=ok and ((qual>=24 and mean>=.05) if f=='shared' else score<=1)
    print('pooled',pooled,absent,'score gate',ok and (pilot or pooled*1000<=absent))
    if pilot:assert ok

if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    fixtures()
    for path in sys.argv[1:]:validate(path)
