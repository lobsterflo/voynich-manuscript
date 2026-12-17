"""D0: invented sequences only, standard library. Flo's Lobster."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from math import log2, isclose
from pathlib import Path
import platform
from random import Random
from statistics import mean, median
import sys


def encode(a,b):
    p = s = 0
    n = min(len(a),len(b))
    while p<n and a[p]==b[p]:
        p += 1
    while s<n-p and a[-1-s]==b[-1-s]:
        s += 1
    return p,len(a)-p-s,b[p:len(b)-s]


def decode(a,edit):
    p,d,literal = edit
    if not (0<=p<=p+d<=len(a)):
        raise ValueError('invalid span')
    b = a[:p]+literal+a[p+d:]
    if encode(a,b)!=edit:
        raise ValueError('noncanonical')
    return b


def flip(a,i):
    return a[:i]+str(1-int(a[i]))+a[i+1:]


def events(seed,arm):
    rng = Random(seed)
    for _ in range(128):
        a = format(rng.randrange(256),'08b')
        b = flip(a,rng.randrange(8))
        for _ in range(14):
            prev = encode(a,b)[0]
            assert flip(a,prev)==b
            pos,coin = rng.randrange(8),rng.random()
            if arm!='null' and coin<.8:
                pos = (prev+int(arm=='positive'))%8
            c = flip(b,pos)
            delta = encode(b,c)
            assert delta==(pos,1,c[pos]) and decode(b,delta)==c
            yield dict(E=prev,W=b,P=(a,b)),delta[0]
            a,b = b,c


def prob(counts,i):
    return (counts[i]+.5)/(counts.total()+4)


def trial(r,arm):
    hist = defaultdict(Counter)
    for contexts,i in events(1421500+r,arm):
        for k in contexts.items():
            hist[k][i] += 1
    assert sum(h.total() for h in hist.values())==128*14*3
    for h in hist.values():
        assert isclose(sum(prob(h,i) for i in range(8)),1)
    bits = dict.fromkeys('EWPU',128*11)
    for contexts,i in events(1421600+r,arm):
        bits['U'] += 3
        for k in contexts.items():
            bits[k[0]] -= log2(prob(hist.get(k,Counter()),i))
    assert bits['U']==128*53
    return {k:v/128 for k,v in bits.items()}


def summary(arm):
    rows = [trial(r,arm) for r in range(32)]
    stats = {}
    for k in 'WPU':
        gains = [(row[k]-row['E'])/14 for row in rows]
        stats[k] = dict(min=min(gains),median=median(gains),max=max(gains),wins=sum(x>0 for x in gains))
    return dict(bits_per_line={k:mean(row[k] for row in rows) for k in 'EWPU'},savings=stats,
                positive_bar=all(x['median']>.25 and x['wins']>=28 for x in stats.values()))


def check():
    words = [''.join(w) for n in range(6) for w in product('01',repeat=n)]
    assert len(words)==63
    for a,b in product(words,repeat=2):
        assert decode(a,encode(a,b))==b
    assert encode('abc','axbc')==(1,0,'x') and encode('abc','ac')==(1,1,'')
    assert encode('aa','a')==(1,1,'') and encode('abc','abc')==(3,0,'')
    for bad in ((0,1,'a'),(4,0,'')):
        try: decode('abc',bad)
        except ValueError: continue
        raise AssertionError('invalid edit accepted')
    assert prob(Counter(),2)==1/8 and prob(Counter([2,2]),2)==2.5/6
    assert len({base+r for base in (1421500,1421600) for r in range(32)})==64


if __name__=='__main__':
    if not __debug__ or platform.python_version()!='3.12.3' or platform.python_implementation()!='CPython':
        raise SystemExit('Use locked CPython with assertions')
    check()
    if not sys.argv[1:]:
        print('3969 codec pairs and fixtures passed')
    elif sys.argv[1:]==['--synthetic']:
        path = Path(__file__)
        data = {arm:summary(arm) for arm in ('positive','null','mechanical')}
        data.update(author="Flo's Lobster",python=platform.python_version(),platform=platform.platform(),
                    dependencies='stdlib',script=sha256(path.read_bytes()).hexdigest(),
                    protocol=sha256(path.with_name('D0.md').read_bytes()).hexdigest(),
                    gate=data['positive']['positive_bar'] and data['null']['savings']['U']['median']<=.05)
        print(json.dumps(data,sort_keys=True,indent=2,allow_nan=False))
    else: raise SystemExit('Unknown arguments')
