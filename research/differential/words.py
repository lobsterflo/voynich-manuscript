"""D1 · whole-word prediction. Flo's Lobster. See D1.md."""
from collections import Counter
from hashlib import sha256
from math import isclose, log2
from pathlib import Path
from random import Random
from statistics import median
from string import ascii_lowercase as ABC
import json, platform, sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROS = HERE.parent/'rosetta'
sys.path[:0] = [str(HERE),str(ROS)]
import demo


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def metadata():
    return dict(author="Flo's Lobster",python=platform.python_version(),platform=platform.platform(),
                numpy=np.__version__,adapter=digest(Path(__file__)),protocol=digest(HERE/'D1.md'),
                codec=digest(HERE/'demo.py'))


def runs(segment):
    buf = []
    for w in segment:
        if w is None:
            if buf:
                yield tuple(buf)
                buf = []
        else:
            assert w and all(x in ABC for x in w)
            buf.append(w)
    if buf:
        yield tuple(buf)


def describe(a,b):
    delta = demo.encode(a,b)
    assert demo.decode(a,delta)==b
    p,d,literal = delta
    suffix = len(a)-p-d
    sign = (len(b)>len(a))-(len(b)<len(a))
    locus = 'same' if a==b else (p>0,suffix>0)
    kind = ('identity' if a==b else 'insert' if not d else 'delete' if not literal
            else 'unequal' if sign else 'equal')
    return (sign,locus),kind


def keys(a,b,e,last,j):
    local = (last,b[-1],b[j] if j<len(b) else '#')
    return ((0,j==0),(1,last),(2,local),(3,local,b),(4,local,e),
            (5,local,e[0],a[0],a[-1]),(6,local,e[0],a==b))


def events(a,b,c):
    e,_ = describe(a,b)
    for j,x in enumerate(c+'$'):
        yield keys(a,b,e,c[max(0,j-2):j],j),x


def train(groups):
    tables = {}
    vocab = set()
    for group in groups:
        for row in group:
            vocab.update(row)
            for i in range(2,len(row)):
                for context,x in events(*row[i-2:i+1]):
                    for k in context:
                        h = tables.get(k)
                        if h is None:
                            h = tables[k] = {'':0}
                        h[''] += 1
                        h[x] = h.get(x,0)+1
    return tables,vocab


def probabilities(tables,context,x):
    prob = 1/(26 if context[0][1] else 27)
    out = []
    for i,k in enumerate(context):
        h = tables.get(k)
        q = prob if h is None else (h.get(x,0)+32*prob)/(h['']+32)
        if i<4:
            prob = q
            if i>=2:
                out.append(q)
        else:
            out.append((prob+q)/2)
    return out


ARMS = 'LWESR'
RIVALS = 'LWSR'


def score(folds):
    counts,types,wins = Counter(), Counter(), Counter()
    total = [0.]*5
    for f,test in enumerate(folds):
        tables,vocab = train(g for i,fold in enumerate(folds) if i!=f for g in fold)
        assert sum(any(len(row)>=3 for row in group) for group in test)>=5
        bits = [0.]*5
        for group in test:
            for row in group:
                counts['runs'] += 1
                counts['words'] += len(row)
                counts['transitions'] += len(row)-1
                reset = 6*sum(map(len,row[:2]))
                counts['start_bits'] += reset
                for i in range(5): bits[i] += reset
                for i in range(1,len(row)):
                    types[describe(row[i-1],row[i])[1]] += 1
                    if i<2: continue
                    counts['predicted'] += 1
                    counts['oov'] += int(row[i] not in vocab)
                    for ctx,x in events(*row[i-2:i+1]):
                        for k,v in enumerate(probabilities(tables,ctx,x)):
                            bits[k] -= log2(v)
        for i,k in enumerate(ARMS):
            total[i] += bits[i]
            if k!='E': wins[k] += int(bits[2]<bits[i])
        del tables
    assert sum(types.values())==counts['transitions']==counts['words']-counts['runs']
    assert counts['predicted']>=1000
    return dict(counts=dict(counts),edit_counts=dict(types),fold_wins=dict(wins),
                bits_per_word={k:v/counts['words'] for k,v in zip(ARMS,total)},
                gain={k:(v-total[2])/counts['predicted'] for k,v in zip(ARMS,total) if k!='E'})


def split(groups):
    return [groups[i::3] for i in range(3)]


def synthetic(arm):
    rng = Random(142170+arm)
    alphabet = ABC[:8]
    groups = []
    for _ in range(15):
        group = []
        for _ in range(100):
            row = []
            for i in range(10):
                w = ''.join(rng.choice(alphabet) for _ in range(rng.randint(4,7)))
                if i and not arm:
                    prev = row[-1]
                    if i%2:
                        w = prev[0]+w[1:-1]+rng.choice(alphabet.replace(prev[-1],''))
                    else:
                        w = rng.choice(alphabet.replace(prev[0],''))+w[1:-1]+prev[-1]
                row.append(w)
            group.append(row)
        groups.append(group)
    return split(groups)


def change(w,rng):
    op = rng.randrange(3)
    i = rng.randrange(len(w)+int(op==0))
    if op==0: return w[:i]+rng.choice(ABC)+w[i:]
    if op==1 and len(w)>1: return w[:i]+w[i+1:]
    return w[:i]+rng.choice(ABC.replace(w[i],''))+w[i+1:]


def surrogate(group,kind,rng):
    pool = {}
    if kind==0:
        for row in group:
            for w in row: pool.setdefault(len(w),[]).append(w)
        for values in pool.values(): rng.shuffle(values)
    result = []
    for row in group:
        new = []
        for w in row:
            if not kind: w = pool[len(w)].pop()
            elif new and rng.random()<.35: w = change(new[-1],rng)
            new.append(w)
        result.append(new)
    assert not any(pool.values()) and list(map(len,result))==list(map(len,group))
    if not kind:
        assert all(list(map(len,a))==list(map(len,b)) for a,b in zip(group,result))
    return result


def compare(folds):
    result = dict(observed=score(folds))
    for kind,name in enumerate(('permuted','mechanical')):
        gains = []
        for r in range(5):
            rng = Random(142180+2*r+kind)
            mock = [[surrogate(g,kind,rng) for g in fold] for fold in folds]
            fit = score(mock)
            for k in ('words','runs','transitions','predicted'):
                assert result['observed']['counts'][k]==fit['counts'][k]
            gains.append(fit['gain'])
        result[name] = {k:[fn([g[k] for g in gains]) for fn in (min,median,max)] for k in RIVALS}
    return result


def calibration():
    assert digest(ROS/'transfer.py')=='18ce1133533d65ca8b781137dd33f542458485789a90dadbc5e1778b02944616'
    import transfer
    positive,independent = [score(synthetic(i)) for i in range(2)]
    groups = [list(runs(ws[:1500])) for ws in transfer.inputs()]
    assert len(groups)==15 and all(len(g)==1 for g in groups)
    french = compare(split([[g[0][j:j+10] for j in range(0,len(g[0]),10)] for g in groups]))
    passed = min(positive['gain'][k] for k in 'WR')>.10 and independent['gain']['W']<=.05
    return dict(metadata(),positive=positive,independent=independent,french=french,passed=passed,
                comparator=digest(ROS/'transfer.py'))


def development():
    cal = HERE/'calibration.json'
    info = json.loads(cal.read_text())
    assert info['passed'] and all(info[k]==v for k,v in metadata().items() if k!='platform')
    assert digest(ROS/'preview_v2.py')=='273be40b90278e403a866be3d7d99e4ab0f84d2ff4882af116e23cd0f1ea0727'
    assert digest(ROS.parent/'program/seal_v2.py')=='a0125fa6818586c41dbc9be860545c970cc783511f15307aa670307ade1dc3bd'
    import preview_v2 as entry, preview
    def analyse(rows,certain):
        assert len(rows)==81 and certain==136393
        order = sorted(rows,key=str)
        Random(14175).shuffle(order)
        groups = [rows[g] for g in order]
        assert sum(len(w) for group in groups for run in group for w in run)==certain
        data = compare(split(groups))
        real = data['observed']
        bar = max(info['french']['observed']['gain']['R'],data['permuted']['R'][2],data['mechanical']['R'][2])
        lead = min(real['gain'].values())>0 and min(real['fold_wins'].values())>=2 and real['gain']['R']>bar
        return dict(metadata(),calibration=digest(cal),certain_components=certain,lead=lead,**data)
    preview.frames,preview.analyse = runs,analyse
    entry.run()


def check():
    assert digest(HERE/'demo.py')=='b1e9d8706c6c5b715e43de2f91a067352bb48dae97d46fe18f03f14b15e49ff4'
    demo.check()
    assert list(runs([None,'ax','b',None,None,'c']))==[('ax','b'),('c',)] and not list(runs([]))
    assert [describe('ab',b)[1] for b in ('ab','acb','b','ac','axy')]==['identity','insert','delete','equal','unequal']
    t,_ = train([[('az','ab','aa')]])
    def prob(prefix,x):
        return probabilities(t,keys('az','ab',describe('az','ab')[0],prefix[-2:],len(prefix)),x)
    expected = 1/26
    for _ in range(4): expected = (1+32*expected)/33
    assert isclose(prob('','a')[1],expected)
    assert list(events('az','ab','ac'))[0][0]==list(events('az','ab','aaaa'))[0][0]
    def mass(prefix,depth):
        if not depth: return [1.]*5
        out = prob(prefix,'$') if prefix else [0.]*5
        for x in ABC:
            p = prob(prefix,x)
            rest = mass(prefix+x,depth-1)
            for i in range(5): out[i] += p[i]*rest[i]
        return out
    assert all(isclose(v,1.) for v in mass('',3))
    assert all(change('a',Random(i)) for i in range(30))


if __name__=='__main__':
    if not __debug__ or platform.python_version()!='3.12.3' or platform.python_implementation()!='CPython' or np.__version__!='2.4.6':
        raise SystemExit('Use locked CPython with assertions')
    check()
    if not sys.argv[1:]: print('D1 fixtures passed')
    elif sys.argv[1:]==['--calibration']:
        print(json.dumps(calibration(),sort_keys=True,indent=2,allow_nan=False))
    elif sys.argv[1:]==['--development']:
        try: development()
        except Exception: raise SystemExit('Blocked; no data released') from None
    else: raise SystemExit('Unknown arguments')
