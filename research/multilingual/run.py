"""M1: aggregate-only development comparison. Flo's Lobster. See PROTOCOL.md."""
from collections import Counter,defaultdict
from itertools import groupby
from pathlib import Path
from random import Random
import csv,json,math,platform,sys
import numpy as np

HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path[:0]=[str(HERE),str(R/'differential'),str(R/'rosetta')]
import sources,position as pos,preview_v2 as entry,preview as p
from streams import scores,quartets

FINALS=str.maketrans('ךםןףץ','כמנפצ')
NOVOWELS=str.maketrans('','','aeiouy')


def runs(words):
    return [list(chunk) for ok,chunk in groupby(words,bool) if ok]


def collect(records,pages,allowed):
    with (R/'metadata_audit/faces.csv').open() as f:
        lang={x['page']:x['currier_language_strict'] for x in csv.DictReader(f)}
    result=[];certain=0
    for record in records:
        group=pages[record['page']][0]
        if group not in allowed:continue
        for segment in record['segments']:
            for run in pos.w.runs(segment):
                result.append((group,lang.get(record['page']),list(run)))
                certain+=sum(map(len,run))
    return result,certain


def manuscript(rows,stratum):
    selected=[(g,row) for g,l,row in rows if stratum=='all' or l==stratum]
    groups=sorted({g for g,_ in selected},key=str)
    assert len(groups)>=5
    Random(142260).shuffle(groups)
    fold={g:i%5 for i,g in enumerate(groups)}
    return [(g,fold[g],row) for g,row in selected]


def layout(text,books,offset,table=None):
    assert len(books)==5
    at=[offset]*5;result=[]
    for i,(_,_,run) in enumerate(text):
        f=i%5;src=books[f][at[f]:at[f]+len(run)];at[f]+=len(run)
        assert len(src)==len(run)
        if table is not None:src=[x.translate(table) for x in src]
        result.extend((f,f,r) for r in runs(src))
    assert offset or max(at)<=6000
    return result


def shuffled(text,rng,kind):
    if kind==0:
        out=[]
        for g,f,row in text:
            x=list(row);rng.shuffle(x);out.append((g,f,x))
        return out
    pools=defaultdict(list)
    for g,_,row in text:
        for word in row:pools[g,len(word)].append(word)
    for k,v in pools.items():rng.shuffle(v)
    out=[(g,f,[pools[g,len(word)].pop() for word in row]) for g,f,row in text]
    assert not any(pools.values())
    return out


def battery_input(text):
    return [dict(group=g,fold=f,segments=[row]) for g,f,row in text]


def edges(text,B):
    out=[]
    for lag in range(1,6):
        n=pre=suf=exact=near=0;groups=set()
        for g,_,row in text:
            if len(row)<=lag:continue
            groups.add(g);n+=len(row)-lag
            for a,b in zip(row,row[lag:]):
                if a==b:
                    exact+=1;continue
                if len(a)>=3 and len(b)>=3:
                    pre+=a[:3]==b[:3];suf+=a[-3:]==b[-3:]
                near+=B.edit1(a,b)
        if len(groups)<5:out.append(None)
        else:out.append(dict(n=n,prefix=pre,suffix=suf,exact=exact,near=near))
    return out


def anonymous(text):
    alphabet=sorted({c for _,_,row in text for w in row for c in w})
    ids=[chr(0xe000+i) for i in range(len(alphabet))];Random(142261).shuffle(ids)
    table=str.maketrans(dict(zip(alphabet,ids)))
    return [(g,f,[w.translate(table) for w in row]) for g,f,row in text]


def ratio(x,y):return x/y if y else None


def spread(big,counts,expected):
    rng=Random(142262);groups=list(big);gains=[];ratios=[]
    for _ in range(499):
        sample=rng.choices(groups,k=len(groups))
        gains.append(sum(big[g][1] for g in sample)/sum(big[g][0] for g in sample))
        q=ratio(sum(counts.get(g,[0])[0] for g in sample),sum(expected[g] for g in sample))
        if q is not None:ratios.append(q)
    def bounds(x):return np.percentile(x,[2.5,97.5]).tolist() if x else None
    return dict(gain=bounds(gains),repeat=bounds(ratios),defined=len(ratios))


def measure(text,B):
    raw=battery_input(text);freq=B.pair_counts(raw);big,by=B.bigram_gain(raw)
    obs=edges(text,B);adj=obs[0]
    assert len(by)>=5 and adj and [sum(v[i] for v in freq.values()) for i in (0,1)]==[adj['exact'],adj['near']]
    masked=anonymous(text)
    assert edges(masked,B)==obs and abs(B.bigram_gain(battery_input(masked))[0]-big)<1e-10
    folds=[[] for _ in range(5)];ids=set()
    for g,f,row in text:
        if len(row)>=4:ids.add(g)
        folds[f].extend(pos.obs(*q) for q in quartets(row))
    assert len(ids)>=5 and all(folds)
    result=dict(words=sum(map(lambda r:len(r[2]),text)),runs=len(text),observed=obs,bigram=big,
                differential=scores(folds,0),targets=sum(map(len,folds)))
    del folds
    expected=Counter();gain=[]
    for kind,name in enumerate(('within','length')):
        sums=[Counter() for _ in obs]
        for r in range(19):
            mock=shuffled(text,Random(142270+2*r+kind),kind)
            if not kind:
                sh=battery_input(mock);gain.append(B.bigram_gain(sh)[0])
                for g,v in B.pair_counts(sh).items():expected[g]+=v[0]/19
            for j,row in enumerate(edges(mock,B)):
                if row is not None:
                    assert row['n']==obs[j]['n'];sums[j].update(row)
        result[name]=[{k:v/19 for k,v in a.items()} if a else None for a in sums]
    assert math.isclose(sum(expected.values()),result['within'][0]['exact'],abs_tol=1e-9)
    result.update(repeat=ratio(adj['exact'],result['within'][0]['exact']),near=ratio(adj['near'],result['within'][0]['near']),
                  shuffled_gain=sum(gain)/19,net_gain=big-sum(gain)/19,spread=spread(by,freq,expected))
    return result


def analyse(rows,certain):
    import seal
    B=seal.B
    assert certain==136393
    data=sources.verified();he=data.pop('hebrew')
    data['hebrew']=[he[i] for i in (0,1,2,4,5)]
    data['hebrew_alt']=[he[i] for i in (0,3,2,4,5)]
    data['hebrew_fold']=data['hebrew'];data['latin_reduced']=data['latin_alc']
    result={}
    for stratum in ('all','A','B'):
        base=manuscript(rows,stratum)
        panels={'H':measure(base,B)};n=panels['H']['words']
        if stratum=='all':
            adj=panels['H']['observed'][0]
            assert (n,adj['n'],adj['exact'],adj['prefix'])==(27006,23075,218,890)
        else:
            for name,books in data.items():
                trans={'latin_reduced':NOVOWELS,'hebrew_fold':FINALS}.get(name)
                text=layout(base,books,0 if stratum=='A' else 6000,trans)
                res=measure(text,B);res['empty']=n-res['words']
                if name!='latin_reduced':assert not res['empty'] and res['runs']==panels['H']['runs']
                panels[name]=res
        result[stratum]=panels
    return dict(panels=result,adapter=p.digest(Path(__file__)),protocol=p.digest(HERE/'PROTOCOL.md'),
                importer=p.digest(HERE/'sources.py'),source_manifest=p.digest(sources.MAN),
                d3=p.digest(Path(pos.__file__)),d2=p.digest(R/'differential/streams.py'))


def check():
    assert p.digest(Path(entry.__file__))=='273be40b90278e403a866be3d7d99e4ab0f84d2ff4882af116e23cd0f1ea0727'
    assert p.digest(R/'program/seal_v2.py')=='a0125fa6818586c41dbc9be860545c970cc783511f15307aa670307ade1dc3bd'
    assert p.digest(Path(pos.__file__))=='695bd24636f7a05ff43499eb7192a6bd629c4ea9150ec8bd87274e35f4cb0321'
    assert p.digest(R/'differential/streams.py')=='c1ffeed7b74b64faf11245e5fe0d0d85deb85fc57cb7d42e694d2fd2308e620b'
    assert [v[0] for v in sources.normalise(['מֶלֶךְ־ים אב״ג'],True)]==['מלך','ים','אבג']
    assert [v[0] for v in sources.normalise(['كِتَاب ٱلْقَمَر'],False)]==['كتاب','ٱلقمر']
    assert 'ךםןףץ'.translate(FINALS)=='כמנפצ' and 'aeiouyjv'.translate(NOVOWELS)=='jv'
    assert list(pos.w.runs(['a',None,'b']))==[('a',),('b',)]
    tiny=[(i,i,['abc','abce','zbce','zbce']) for i in range(5)]
    import seal
    assert edges(tiny,seal.B)[0]==dict(n=15,prefix=5,suffix=5,exact=5,near=10)
    assert layout(tiny,[['ax','ae','ej','yb']]*5,0,NOVOWELS)[:2]==[(0,0,['x']),(0,0,['j','b'])]
    for k in (0,1):
        mock=shuffled(tiny,Random(12),k)
        assert all(sorted(a[2])==sorted(b[2]) for a,b in zip(tiny,mock))
        if k:assert all(list(map(len,a[2]))==list(map(len,b[2])) for a,b in zip(tiny,mock))
    assert ratio(0,0) is None


if __name__=='__main__':
    if not __debug__ or platform.python_version()!='3.12.3' or platform.python_implementation()!='CPython' or np.__version__!='2.4.6':
        raise SystemExit('Locked environment required')
    check()
    if not sys.argv[1:]:print('M1 invented fixtures passed')
    elif sys.argv[1:]==['--development']:
        try:
            p.collect,p.analyse=collect,analyse
            entry.run()
        except Exception:raise SystemExit('Blocked; no data released') from None
    else:raise SystemExit('Unknown arguments')
