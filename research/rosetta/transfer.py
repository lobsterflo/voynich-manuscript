"""French stress test, no manuscript. Flo's Lobster. See TRANSFER.md."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip, json, math, platform, sys
import numpy as np

HERE=Path(__file__).resolve().parent
ABC=np.arange(26,dtype=np.int8)
V=np.r_[0:11,19:30]
G=slice(11,19)

def encode(word):
    return np.frombuffer(word.encode('ascii'),dtype=np.uint8).astype(np.int8)-97


def inputs():
    # Same closure as decode.py; do not import a module with experiment side effects.
    base=HERE.parent/'old_french/analysis'
    audit,corpus=[base/('corpus_'+x) for x in ('audit.json','words.json.gz')]
    assert sha256(audit.read_bytes()).hexdigest()=='99e7300a41f2e066ce20a91b6203738f7f2f7df4f1dcf4ee7f15e560c8684fb0'
    assert sha256(corpus.read_bytes()).hexdigest()=='bbea49c641f10d9779188f5f5593e8c5b990a7a3507d2a11481e8aabca3832a2'
    with gzip.open(corpus) as f: words=json.load(f)
    sizes={k:sum(map(len,v)) for k,v in words.items()};groups=[]
    for row in json.loads(audit.read_text())['files']:
        k=row['id']
        if row['fold'] not in (3,4) or sizes[k]<12000:continue
        tags={('group',row['group'])};author=row['metadata']['auteur']
        if author not in ('anonyme','anonyme (traducteur)'):tags.add(('author',author))
        ids={k}
        for old,members in groups.copy():
            if tags & old:
                groups.remove((old,members));tags.update(old);ids.update(members)
        groups.append((tags,ids))
    short=sorted(min(g,key=lambda k:(-sizes[k],k)) for _,g in groups if max(sizes[k] for k in g)<60000)
    assert len(groups)==51 and len(short)==15
    return [words[k] for k in short]


def natural(ws,rng):
    text=encode(''.join(ws)[:12000]).reshape(400,30)
    assert text.min()>=0 and text.max()<26
    labels=np.full(400,-1);labels[rng.choice(400,20,replace=False)]=rng.integers(200,size=20)
    ix=np.array([rng.choice(399,200,replace=False) for _ in range(400)])
    ix+=(ix>=np.arange(400)[:,None]);assert not (ix==np.arange(400)[:,None]).any()
    ix[labels>=0,labels[labels>=0]]=np.flatnonzero(labels>=0)
    return text,text[ix],labels


def crowded(ws,rng,labels):
    pools=defaultdict(list)
    for word in ws:
        if len(word)>3:pools[len(word)].append(encode(word))
    pools={k:np.stack(v) for k,v in pools.items()}
    rows=np.empty((400,201,30),dtype=np.int8);pos=0
    for word in ws:
        size=len(word);offset=0
        while offset<size and pos<12000:
            index,start=divmod(pos,30);n=min(size-offset,30-start)
            if size>3:
                pool=pools[size];piece=pool[rng.integers(len(pool),size=201)]
            else:piece=encode(word)[None,:]
            rows[index,:,start:start+n]=piece[:,offset:offset+n]
            offset+=n;pos+=n
        if pos==12000:break
    assert pos==12000 and rows.min()>=0 and rows.max()<26
    src=rows[:,0];negative=rows[:,1:];bank=negative.copy()
    bank[labels>=0,labels[labels>=0]]=src[labels>=0]
    return src,bank,negative


def cycle(rng):
    a=rng.choice(encode('aeinorstuldcmvpf'),7,replace=False)
    table=ABC.copy();table[a]=np.roll(a,1);return table


def target(src,key,rng):
    y=key[src] if key.ndim==1 else key[np.arange(len(src))[:,None],src]
    y=(y+(rng.random(y.shape)<.08)*rng.integers(1,26,size=y.shape,dtype=np.int8))%26
    a=np.flatnonzero(rng.random(len(src))<.25);b=rng.choice(np.r_[0:10,11:18,19:29],len(a))
    y[a,b],y[a,b+1]=y[a,b+1],y[a,b].copy()
    return y


def choose(scores,threshold):
    top=scores.max(axis=1,keepdims=True)
    return np.where((top[:,0]>=threshold)&((scores==top).sum(axis=1)==1),scores.argmax(axis=1),-1)


def counts(a,b):
    return np.bincount((26*a.astype(np.int32)+b).ravel(),minlength=676).reshape(26,26)


def mapping(hist,minimum):
    top=hist.max(axis=1,keepdims=True)
    return np.where((top[:,0]>=minimum)&((hist==top).sum(axis=1)==1),hist.argmax(axis=1),ABC).astype(np.int8)


def fit(banks,targets,held):
    hist=np.zeros((26,26));edges=hist.copy();anchors=correct=0
    for i,(_,bank,labels) in enumerate(banks):
        if i==held:continue
        x=bank[:,:,V];y=targets[i][:,V]
        j=choose((x==y[:,None,:]).sum(axis=2),15);a=np.flatnonzero(j>=0)
        hist+=counts(x[a,j[a]],y[a]);anchors+=len(a);correct+=int((j[a]==labels[a]).sum())
        for flank in (y[:,:11],y[:,11:]):edges+=counts(flank[:,:-1],flank[:,1:])
    t=(edges+.5)/(edges.sum(axis=1,keepdims=True)+13)
    return mapping(hist,3),t,anchors,correct


def pair_scores(x,y):
    # Stable grouping by symbol within each candidate; rotate each group by one.
    order=np.argsort(x,axis=2,kind='stable');a=np.take_along_axis(x,order,axis=2)
    b=np.take_along_axis(y[:,None,:],order,axis=2)
    j=np.arange(a.shape[2]);last=np.where(a!=np.roll(a,-1,axis=2),j,999)
    last[:,:,-1]=j[-1];last=np.minimum.accumulate(last[:,:,::-1],axis=2)[:,:,::-1]
    first=a!=np.roll(a,1,axis=2);first[:,:,0]=True
    prev=np.where(first,last,j-1)
    prediction=np.where(prev==j,a,np.take_along_axis(b,prev,axis=2))
    return (prediction==b).sum(axis=2)


def lock(x,y,key):
    return dict(shared=choose((key[x]==y[:,None,:]).sum(axis=2),18),
                literal=choose((x==y[:,None,:]).sum(axis=2),18),pair=choose(pair_scores(x,y),18))


def bridge(t,y):
    path=y[:,10:20]
    return t[path[:,:-1],path[:,1:]].prod(axis=1)/np.linalg.matrix_power(t,9)[path[:,0],path[:,-1]]


def evaluate(bank,y,labels,key,t):
    x=bank[:,:,V];v=y[:,V];locks=lock(x,v,key)
    local=bridge(t,y);assert np.all((local>0)&(local<=1))
    sums={};metrics={}
    for arm,js in locks.items():
        a=np.flatnonzero(js>=0);j=js[a];linked=labels[a]>=0
        good=int((j==labels[a]).sum());metrics[arm]=dict(correct=good,wrong=int(linked.sum())-good,
            false=int((~linked).sum()),abstain=len(y)-len(a))
        maps=np.array([mapping(counts(x[i,k],v[i]),1) for i,k in zip(a,j)],dtype=np.int8).reshape(-1,26)
        gap=bank[a,j,G];pair=np.take_along_axis(maps,gap,axis=1)
        def gain(pred):
            d=np.where(pred==y[a,G],.90,.10/25).prod(axis=1)
            return math.fsum(np.log2(.5+.5*d/local[a]))
        sums[arm]=gain({'shared':key[gap],'pair':pair,'literal':gap}[arm])
        if arm=='shared':
            sums['displaced']=gain(key[bank[a,(j+1)%200,G]])
            sums['same_lock']=gain(pair)
    return dict(counts=metrics,gross_over_local=sums)


def check():
    rng=np.random.default_rng(774);x=rng.integers(0,26,(4,9,22),dtype=np.int8);y=rng.integers(0,26,(4,22),dtype=np.int8)
    x[0,0]=0;x[1,0]=y[1];x[2,0]=x[2,1]=y[2]
    def direct(a,b):
        total=0
        for i,c in enumerate(a):
            k=next((k%len(a) for k in range(i-1,i-len(a),-1) if a[k]==c),None)
            total+=int((c if k is None else b[k])==b[i])
        return total
    assert np.array_equal(pair_scores(x,y),[[direct(row,b) for row in block] for block,b in zip(x,y)])
    assert choose(np.array([[15,14],[18,18],[17,15]]),15).tolist()==[0,-1,0]
    assert choose(np.array([[18,17],[18,18],[17,15]]),18).tolist()==[0,-1,-1]
    h=np.zeros((26,26));h[0,1]=3;h[0,2]=3;h[4,5]=2;assert mapping(h,3).tolist()==ABC.tolist()
    yy=np.zeros((4,30),dtype=np.int8);xx=np.zeros((4,9,30),dtype=np.int8);xx[:,:,V]=x;yy[:,V]=y
    before=lock(xx[:,:,V],yy[:,V],ABC);xx[:,:,G]=3;yy[:,G]=5
    assert all(np.array_equal(before[k],a) for k,a in lock(xx[:,:,V],yy[:,V],ABC).items())
    assert np.allclose(bridge(np.full((26,26),1/26),yy),26.**-8,atol=1e-20)
    from itertools import product
    tiny=np.array([[.7,.3],[.4,.6]]);z=np.zeros((256,30),int);z[:,G]=list(product(range(2),repeat=8));z[:,19]=1
    assert abs(sum(bridge(tiny,z))-1)<1e-10
    assert abs((.9+25*.004)**8-1)<1e-12


def main(seed):
    assert len(seed)==32 and sha256(seed).hexdigest() in (HERE/'TRANSFER.md').read_text()
    def rng(label):return np.random.default_rng(int.from_bytes(sha256(seed+label.encode()).digest(),'big'))
    works=inputs();banks=[natural(ws,rng(f'bank/{i}')) for i,ws in enumerate(works)]
    results=[]
    for i,ws in enumerate(works):
        src,bank,labels=banks[i];template,crowd,neg=crowded(ws,rng(f'crowd/{i}'),labels)
        assert np.array_equal(crowd[labels>=0,labels[labels>=0]],template[labels>=0])
        assert np.array_equal(crowd[labels<0],neg[labels<0])
        true=cycle(rng(f'fixed/{i}'));row={}
        for mode in ('fixed','changing','literal'):
            def table(k):
                if mode!='changing':return true if mode=='fixed' else ABC
                gen=rng(f'keys/{i}/{k}');return np.stack([cycle(gen) for _ in range(400)])
            targets=[target(data[0],table(k),rng(f'errors/{i}/{k}')) for k,data in enumerate(banks)]
            key,t,n,c=fit(banks,targets,i)
            ty=target(template,table(i),rng(f'template-errors/{i}'))
            result=dict(anchors=n,correct_anchors=c,natural=evaluate(bank,targets[i],labels,key,t),
                        crowded=evaluate(crowd,ty,labels,key,t))
            if mode=='fixed':
                result['changed_recovered']=int(((key==true)&(true!=ABC)).sum())
                result['negative']=evaluate(neg,ty,np.full(400,-1),key,t)
            row[mode]=result
        results.append(row)
    return dict(author="Flo's Lobster",seed=seed.hex(),python=platform.python_version(),numpy=np.__version__,
                platform=platform.platform(),script=sha256(Path(__file__).read_bytes()).hexdigest(),folds=results)

if __name__=='__main__':
    if not __debug__ or platform.python_version()!='3.12.3' or np.__version__!='2.4.6':raise SystemExit('Use pinned environment')
    check()
    if len(sys.argv)==1:print('Invented fixtures passed')
    else:print(json.dumps(main(Path(sys.argv[1]).read_bytes()),sort_keys=True,allow_nan=False,indent=1))
