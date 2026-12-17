"""Final positive control only. Flo's Lobster. See PLANT.md."""
from pathlib import Path
import sys, random, contextlib, io
from collections import Counter
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import second as s
from second import t,p,entry


def plant(pool, ix, target, key, rng):
    bank = pool[ix]
    rows = rng.choice(len(target),20,replace=False)
    slots = rng.integers(200,size=20)
    labels = np.full(len(target),-1)
    labels[rows] = slots
    original = bank[rows,slots].copy()
    bank[rows,slots] = np.argsort(key)[target[rows]]
    assert np.array_equal(key[bank[rows,slots]],target[rows])
    check = bank.copy()
    check[rows,slots] = original
    assert np.array_equal(check,pool[ix])
    return bank,labels


def direct(bank,y,labels,key):
    literal = oracle = 0
    for i in np.flatnonzero(labels>=0):
        a = bank[i][:,t.V]
        b = y[i,t.V]
        j = labels[i]
        mapped = (key[a]==b).sum(1)
        assert mapped[j]==22 and np.array_equal(key[bank[i,j,t.G]],y[i,t.G])
        oracle += int((mapped==22).sum()==1)
        counts = (a==b).sum(1)
        literal += int(counts[j]>=18 and np.delete(counts,j).max()<counts[j])
    return oracle,literal


def analyse(rows,certain):
    assert certain==136393 and len(rows)==81
    order = sorted(rows,key=str)
    random.Random(14175).shuffle(order)
    def data(part):
        assert sum(bool(rows[g]) for g in part)>=5
        return np.stack([t.encode(x) for g in part for x,_ in rows[g]])
    blocks = [(data(order[i::3][:13]),data(order[i::3][13:])) for i in range(3)]
    totals, gains = Counter(), Counter()
    for i,(a,b) in enumerate(blocks):
        donor = np.vstack(blocks[(i+1)%3])
        query = np.vstack(blocks[(i+2)%3])
        rng = np.random.default_rng(14207+i)
        train = s.banks(len(b),len(a),rng)
        test = s.banks(len(query),len(donor),rng)
        freq = np.bincount(a[:,t.V].ravel(),minlength=26)
        ranks = np.argsort(-freq,kind='stable')[2:15:2]
        assert len(ranks)==7 and freq[ranks].min()>0
        key = t.ABC.copy(); key[ranks] = np.roll(ranks,-1)
        gen = np.random.default_rng(142150+i)
        x,l = plant(a,train,b,key,gen)
        z,m = plant(donor,test,query,key,gen)
        # Labels withheld; independently reconcile accepted training slots afterwards.
        fit,trans,n,_ = t.fit([(None,x,np.full(len(b),-1))],[b],-1)
        j = t.choose((x[:,:,t.V]==b[:,None,t.V]).sum(2),15)
        assert (j>=0).sum()==n
        good = int(((j>=0)&(j==l)).sum())
        totals.update(training=len(b),testing=len(query),anchors_true=good,anchors_other=n-good,
                      recovered=int(((fit==key)&(key!=t.ABC)).sum()),extra=int(((fit!=key)&(key==t.ABC)).sum()))
        oracle,literal = direct(z,query,m,key)
        totals.update(oracle_unique=oracle,oracle_ties=20-oracle,oracle_exact=20)
        result = t.evaluate(z,query,m,fit,trans)
        assert result['counts']['literal']['correct']==literal
        for arm,c in result['counts'].items():
            assert sum(c.values())==len(query) and c['correct']+c['wrong']<=20
            totals.update({arm+'_correct':c['correct'],arm+'_wrong':c['wrong'],
                           arm+'_elsewhere':c['false'],arm+'_planted_abstain':20-c['correct']-c['wrong'],
                           arm+'_abstain':c['abstain']})
        gains.update(result['gross_over_local'])
    assert totals['training']==1128 and totals['testing']==2526
    net = {k:(gains['shared']-gains[k]-390)/2526 for k in ('local','literal','pair')}
    return dict(counts=dict(totals),gross={k:v/2526 for k,v in gains.items()},net=net,
                passed=totals['shared_correct']>=30 and net['local']>0,
                adapter=p.digest(Path(__file__)),protocol=p.digest(HERE/'PLANT.md'),
                second=p.digest(Path(s.__file__)),transfer=p.digest(Path(t.__file__)))


def check():
    assert p.digest(Path(s.__file__))=='76f2b7ac239a3cbfd65d5f0ddf14448b164ee78c7366220c78d4122f42166173'
    s.check()
    r = np.random.default_rng(17)
    pool = r.integers(0,26,(210,30),dtype=np.int8)
    target = r.integers(0,26,(22,30),dtype=np.int8)
    key = np.roll(t.ABC,3)
    bank,l = plant(pool,s.banks(22,210,r),target,key,r)
    assert direct(bank,target,l,key)==(20,0)
    assert t.evaluate(bank,target,l,key,np.full((26,26),1/26))['counts']['shared']['correct']==20


if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions required')
    if not sys.argv[1:]:
        check(); print('Plant fixtures passed')
    elif sys.argv[1:]==['--development']:
        try:
            with contextlib.redirect_stdout(io.StringIO()): check()
            p.frames,p.analyse = s.frames,analyse
            entry.run()
        except Exception:
            raise SystemExit('Blocked; no data released') from None
    else: raise SystemExit('Unknown arguments')
