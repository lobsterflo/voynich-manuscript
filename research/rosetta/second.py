"""Second development diagnostic only. Flo's Lobster. See SECOND.md."""
import sys, platform, random, json
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preview_v2 as entry
import preview as p
import transfer as t


def frames(segment):
    text = flags = ''
    for w in segment:
        if w is None:
            text = flags = ''
            continue
        assert w and all(x in p.ABC for x in w)
        text += w
        flags += '1' + '0'*(len(w)-1)
        while len(text) >= 30:
            yield text[:30], flags[:30]
            text, flags = text[30:], flags[30:]


def simulate(x, flags, kind, rng):
    y = x.copy()
    if kind == 1:
        mask = rng.random((len(x), 26)) < .8
        for j in range(26):
            y[mask[:,j], j+4] = y[mask[:,j], j]
    else:
        pools = defaultdict(list)
        for i, bits in enumerate(flags):
            start = 0
            for end in range(1,31):
                if end == 30 or bits[end] == '1':
                    if end-start > 3:
                        pools[end-start].append((i,slice(start,end)))
                    start = end
        for slots in pools.values():
            for dest, source in zip(slots, rng.permutation(len(slots))):
                y[dest] = x[slots[source]]
    return y


def banks(n, m, rng):
    return np.stack([rng.choice(m,200,replace=False) for _ in range(n)])


def score(blocks, groups, indices):
    changes = Counter()
    totals = Counter()
    gains = Counter()
    locked = set()
    for i, (train, test) in enumerate(indices):
        a, b = blocks[i]
        donor = np.vstack(blocks[(i+1)%3])
        query = np.vstack(blocks[(i+2)%3])
        # No labels; -1 placeholders used only in discarded synthetic diagnostics.
        key, trans, count, _ = t.fit([(None,a[train],np.full(len(b),-1))],[b],-1)
        changes.update((int(k),int(key[k])) for k in t.ABC if key[k] != k)
        totals['anchors'] += count
        totals['training_attempts'] += len(b)
        bank = donor[test]
        js = t.choose((key[bank[:,:,t.V]] == query[:,None,t.V]).sum(axis=2),18)
        locked.update(g for g,j in zip(groups[(i+2)%3],js) if j>=0)
        result = t.evaluate(bank,query,np.full(len(query),-1),key,trans)
        totals['attempts'] += len(query)
        for arm,c in result['counts'].items():
            assert c['false']+c['abstain']==len(query)
            totals[arm+'_locks'] += len(query)-c['abstain']
            totals[arm+'_abstain'] += c['abstain']
        assert (js>=0).sum()==result['counts']['shared']['false']
        gains.update(result['gross_over_local'])
    n = totals['attempts']
    totals.update(changes=sum(changes.values()), recurring=sum(c>=2 for c in changes.values()),
                  all_three=sum(c==3 for c in changes.values()), five_group_floor=int(len(locked)>=5))
    for arm in ('shared','pair','literal'):
        totals['gross_'+arm] = gains[arm]/n
    for arm in ('local','literal','pair','displaced','same_lock'):
        fee = 390 if arm in ('local','literal','pair') else 0
        totals[('net_' if fee else 'gross_vs_')+arm] = (gains['shared']-gains[arm]-fee)/n
    return dict(totals)


def analyse(rows,certain):
    order = sorted(rows,key=str)
    random.Random(14175).shuffle(order)
    blocks, groups, flags = [], [], []
    out = dict(certain=certain, frames=sum(map(len,rows.values())),
               adapter=p.digest(Path(__file__)), scorer=p.digest(Path(t.__file__)),
               protocol=p.digest(HERE/'SECOND.md'))
    for i in range(3):
        block = order[i::3]
        blocks.append([]); groups.append([]); flags.append([])
        for part in (block[:13],block[13:]):
            data = [(g,x,b) for g in part for x,b in rows[g]]
            if len({g for g,_,_ in data})<5 or (part==block[:13] and len(data)<200):
                return dict(out,decision='feasibility stop')
            groups[i].extend(g for g,_,_ in data)
            blocks[i].append(np.stack([t.encode(x) for _,x,_ in data]))
            flags[i].append([b for _,_,b in data])
    assert len(set().union(*map(set,groups)))==sum(len(set(g)) for g in groups)
    indices = []
    for i,(a,b) in enumerate(blocks):
        rng = np.random.default_rng(14207+i)
        indices.append((banks(len(b),len(a),rng),banks(len(groups[(i+2)%3]),len(groups[(i+1)%3]),rng)))
    real = score(blocks,groups,indices)
    assert real['attempts']==out['frames']
    out['observed'] = real
    for kind,name in enumerate(('template','mechanical')):
        runs = []
        for r in range(19):
            rng = np.random.default_rng(142070+2*r+kind)
            mock = [[simulate(x,f,kind,rng) for x,f in zip(xs,fs)] for xs,fs in zip(blocks,flags)]
            runs.append(score(mock,groups,indices))
        out[name] = {k:[sorted(z[k] for z in runs)[j] for j in (0,9,18)] for k in real}
    coverage = real['shared_locks']>=30 and real['five_group_floor']
    lead = (real['recurring'] and min(real[k] for k in ('net_local','net_literal','net_pair','gross_vs_displaced'))>0
            and real['net_local']>max(out[k]['net_local'][2] for k in ('template','mechanical')))
    out['decision'] = 'insufficient coverage' if not coverage else ('lead' if lead else 'no lead')
    return out


def check():
    t.check(); p.check()
    assert not list(frames(['a'*29,None,'b']))
    assert list(frames(['a'*29,'bc'])) == [('a'*29+'b','1'+'0'*28+'1')]
    rng = np.random.default_rng(1)
    x = rng.integers(0,26,(10,30),dtype=np.int8)
    y = simulate(x,['101'+'0'*27]*10,0,rng)
    assert np.array_equal(x[:,:2],y[:,:2]) and sorted(map(tuple,x[:,2:]))==sorted(map(tuple,y[:,2:]))
    assert np.array_equal(simulate(x,[],1,rng)[:,:4],x[:,:4])
    assert all(len(set(j))==200 for j in banks(4,201,rng))
    a = np.broadcast_to(x[:,None,:],(10,2,30)).copy(); a[:,1,:]=(a[:,1,:]+1)%26
    def fit(): return t.fit([(None,a,np.full(10,-1))],[x],-1)
    before = fit(); a[:,:,t.G]=0; x[:,t.G]=1
    assert before[2]==10 and all(np.array_equal(u,v) for u,v in zip(before,fit()))
    assert p.digest(Path(t.__file__))=='18ce1133533d65ca8b781137dd33f542458485789a90dadbc5e1778b02944616'
    assert p.digest(Path(entry.__file__))=='273be40b90278e403a866be3d7d99e4ab0f84d2ff4882af116e23cd0f1ea0727'
    assert p.digest(HERE.parent/'program/seal_v2.py')=='a0125fa6818586c41dbc9be860545c970cc783511f15307aa670307ade1dc3bd'


if __name__ == '__main__':
    if not __debug__ or platform.python_version()!='3.12.3' or np.__version__!='2.4.6':
        raise SystemExit('Locked interpreter with assertions required')
    if not sys.argv[1:]:
        check()
        print('Second preview fixtures passed')
    elif sys.argv[1:]==['--development']:
        try:
            # Keep the original loader and all V2 guards; replace only the two analysis hooks in memory.
            import contextlib, io
            with contextlib.redirect_stdout(io.StringIO()): check()
            p.frames, p.analyse = frames, analyse
            entry.run()
        except Exception:
            raise SystemExit('Blocked; no data released') from None
    else: raise SystemExit('Unknown arguments')
