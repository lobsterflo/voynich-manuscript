"""Synthetic conditional coding only. Flo's Lobster · SHARED_V3.md."""
import hashlib, itertools, json, math, platform, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
FAMILIES = ('shared','changing','absent','literal')
PAIRS = list(itertools.combinations(range(8),2))

def permutations():
    rules = {}
    for i,(a,b) in enumerate(PAIRS):
        for j,(c,d) in enumerate(PAIRS[:i]):
            if len({a,b,c,d}) != 4:
                continue
            r = list(range(8))
            r[a],r[b],r[c],r[d] = b,a,d,c
            rules[tuple(r)] = (i,j)
    return np.array(sorted(rules),dtype=np.int8), np.array([rules[r] for r in sorted(rules)]).T

RULES,(I,J) = permutations()
A,B = np.array(PAIRS).T
MAPS = np.vstack([RULES,np.arange(8,dtype=np.int8)])
U = 8.**-8
CHANNEL = np.array([.9**k*(.1/7)**(8-k) for k in range(9)])

def stream(master,family,w,label):
    seed = hashlib.sha256(master+f'{family}/{w}/{label}'.encode()).digest()
    return np.random.Generator(np.random.PCG64(int.from_bytes(seed,'big')))

def bank(rng,n,family,key):
    x = rng.integers(8,size=(n,200,32),dtype=np.int8)
    y = rng.integers(8,size=(n,32),dtype=np.int8)
    j = rng.integers(200,size=n)
    linked = rng.random(n) < (0 if family=='absent' else .05)
    r = rng.integers(210,size=n) if family=='changing' else np.full(n,210 if family=='literal' else key)
    paired = MAPS[r[:,None],x[np.arange(n),j]]
    errors = (rng.random((n,32)) < .1)*rng.integers(1,8,size=(n,32),dtype=np.int8)
    y[linked] = ((paired+errors)%8)[linked]
    return x,y,np.where(linked,j,-1)

def visible(data,v):
    idx = np.r_[12-v//2:12,20:20+v//2]
    return tuple(np.take(t,idx,axis=-1) for t in data[:2])

def matches(x,y):
    n,b,v = x.shape
    cells = (x*8+y[:,None,:]).reshape(n*b,v)+64*np.arange(n*b)[:,None]
    c = np.bincount(cells.ravel(),minlength=n*b*64).reshape(-1,8,8).astype(np.int8)
    tr = c.trace(axis1=1,axis2=2,dtype=np.int8)
    d = c[:,A,B]+c[:,B,A]-c[:,A,A]-c[:,B,B]
    scores = (d[:,I]+d[:,J]+tr[:,None]).reshape(n,b,210)
    return scores,tr.reshape(n,b)

def ratios(v):
    return np.array([7.2**k*(.8/7)**(v-k) for k in range(v+1)])

def fit(x,y):
    table = ratios(x.shape[-1]); totals = np.zeros(210)
    for i in range(0,len(x),16):
        m,_ = matches(x[i:i+16],y[i:i+16])
        totals += np.log(.95+table[m].sum(axis=1)/4000).sum(axis=0)
    return int(np.flatnonzero(totals>=totals.max()-1e-10)[0])

def posterior(r):
    q = r/(3800+r.sum())
    j = int(q.argmax())
    return q, j if q[j]>.5+1e-12 else -1

def decisions(m,t,table,key,wrong):
    r = table[m]
    return (posterior(r[:,key]),posterior(r.mean(axis=1)),posterior(table[t]),
            posterior(r[:,wrong])),r

def law(interior,r):
    return MAPS[r,interior]

def probability(law,truth):
    return CHANNEL[(law==truth).sum(axis=-1)]

def mix(q,d):
    return (1-q)*U+q*d

def weights(r):
    return r/r.sum()

def evaluate(dec,r,key,wrong,middles,alt,truth,true):
    # Only the evaluator sees provenance and target truth. Decisions are immutable.
    (qs,j),(qp,k),(qi,i),(qw,w) = dec
    def read(index):
        return probability(RULES[:,middles[index]],truth)
    s=h=z=rev=swap=pair=identity=bad=U
    direct=entropy=0.
    if j>=0:
        d = read(j); ds=d[key]; dp=weights(r[j])@d
        s,h,z,rev = mix(qs[j],ds),mix(qs[j],dp),mix(qp[j],dp),mix(qp[j],ds)
        swap = mix(qs[j],probability(law(alt[j],key),truth))
        if j==true:
            direct = math.log2(ds/dp)
    if k>=0:
        pair = mix(qp[k],weights(r[k])@read(k))
    if i>=0:
        identity = mix(qi[i],probability(middles[i],truth))
    if w>=0:
        bad = mix(qw[w],probability(law(middles[w],wrong),truth))
    if true>=0:
        a = weights(r[true]); entropy = -a@np.log2(a)
    ratios_ = [s/pair,s/U,s/identity,s/swap,s/h,h/z,z/pair,rev/z,s/bad]
    return [math.log2(x) for x in ratios_]+[direct,entropy]

METRICS = 'pair local identity replacement readout confidence selection reverse wrong_key direct entropy'.split()

def test(key,wrong,x,y,data,alt):
    donors,targets,labels = data
    table = ratios(x.shape[-1]); values=[]; locks=[]
    for i in range(0,len(x),16):
        ms,ts = matches(x[i:i+16],y[i:i+16])
        for l,(m,t) in enumerate(zip(ms,ts,strict=True),i):
            dec,r = decisions(m,t,table,key,wrong)
            locks.append([j for _,j in dec])
            values.append(evaluate(dec,r,key,wrong,donors[l,:,12:20],alt[l],targets[l,12:20],labels[l]))
    sums = dict(zip(METRICS,map(math.fsum,zip(*values)),strict=True))
    assert abs(sums['pair']-sum(sums[k] for k in ('readout','confidence','selection')))<1e-8
    linked = labels>=0; n=int(linked.sum()); counts={}
    for name,p in zip(('shared','pair','identity','wrong_key'),np.array(locks).T,strict=True):
        counts[name] = dict(correct=int(((p==labels)&linked).sum()),false=int(((p>=0)&~linked).sum()),
                            wrong=int(((p>=0)&linked&(p!=labels)).sum()),abstain=int((p<0).sum()))
    gate = sums['pair']-8>=.05*len(labels) and min(sums['local'],sums['identity'])>8
    return dict(bits=sums,links=n,counts=counts,score=gate,qualifies=bool(gate and n and
                min(sums['readout'],sums['replacement'])>0 and 2*counts['shared']['correct']>=n))

def world(master,family,w):
    rng = lambda label: stream(master,family,w,label)
    true = int(rng('rule').integers(210))
    train = bank(rng('training'),256,family,true)
    data = bank(rng('test'),512,family,true)
    alt = rng('replacement').integers(8,size=(512,200,8),dtype=np.int8)
    results = {}
    for v in (8,24):
        key = fit(*visible(train,v))
        result = test(key,(true+1)%210,*visible(data,v),data,alt)
        if family=='shared':
            result['recovered'] = key==true
        else:
            del result['bits']['wrong_key'],result['counts']['wrong_key']
        results[str(v+8)] = result
    return results

def run(mode,master):
    assert mode in ('pilot','full') and len(master)==32
    h = hashlib.sha256(master).hexdigest()
    assert f'- {mode}: `{h}`' in (HERE/'SHARED_V3.md').read_text()
    pilot = mode=='pilot'
    results={f:[world(master,f,w) for w in range(8 if pilot else 32)] for f in FAMILIES[:1 if pilot else 4]}
    return dict(author="Flo's Lobster",mode=mode,seed=master.hex(),worlds=results,
        script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),python=platform.python_version(),
        platform=platform.platform(),numpy=np.__version__)

if __name__=='__main__':
    if not __debug__ or platform.python_version()!='3.12.3' or np.__version__!='2.4.6':
        raise SystemExit('Use the locked interpreter with assertions')
    print(json.dumps(run(sys.argv[1],Path(sys.argv[2]).read_bytes()),sort_keys=True,allow_nan=False,indent=1))
