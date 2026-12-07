import os as _os; _REPO = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), *[".."] * 5))  # repository root
import json, csv, math, random, gzip, collections as C
ROOT=_REPO + '/'
faces={r['page']:r for r in csv.DictReader(open(ROOT+'research/metadata_audit/faces.csv'))}
recs=[json.loads(l) for l in open(ROOT+'research/results/H_records.jsonl')]
rng=random.Random(5)
prose=[r for r in recs if r['kind']=='P0']
def lang(r): return faces[r['page']]['currier_language_strict']
alltok=[w for r in recs if r['kind'][0]=='P' for s in r['segments'] for w in s if w]
pc=C.Counter(alltok)
for L in ('A','B'):
    ini=[];inter=[]
    for r in prose:
        if lang(r)!=L or r['marker']!='+' or len(r['segments'])!=1: continue
        s=r['segments'][0]
        if len(s)<5 or any(w is None for w in s): continue
        ini.append(s[0]); inter+=s[2:-1]
    def stats(ts,nm):
        ts=[t for t in ts if len(t)>=3]
        a=sum(pc[t]-1>=20 for t in ts)/len(ts); b=sum(pc[t[1:]]>=20 for t in ts)/len(ts); c=sum(pc[t[1:]]>=20 and pc[t]-1<5 for t in ts)/len(ts)
        print(L,nm,'n',len(ts),'P(token is a frequent type) %.3f  P(token minus first glyph is a frequent type) %.3f  P(rare token whose remainder is frequent) %.3f'%(a,b,c))
    stats(ini,'line-initial'); stats(inter,'interior')
    for g in 'oqdys':
        ti=[t for t in ini if t[0]==g and len(t)>=3]; tn=[t for t in inter if t[0]==g and len(t)>=3]
        if len(ti)>30: print('   first glyph',g,'line-initial n %d: remainder frequent %.3f, token frequent %.3f | interior n %d: %.3f, %.3f'%(len(ti),sum(pc[t[1:]]>=20 for t in ti)/len(ti),sum(pc[t]-1>=20 for t in ti)/len(ti),len(tn),sum(pc[t[1:]]>=20 for t in tn)/len(tn),sum(pc[t]-1>=20 for t in tn)/len(tn)))
# French calibration: letters as tokens, 9 per line, word-aligned; and words as tokens 9 per line; lag-1 match ratio of line-initial units vs shuffle
words=json.loads(gzip.decompress(open(ROOT+'research/old_french/analysis/corpus_words.json.gz','rb').read()))
keys=sorted(words)[:40]
def cal(unit,cap):
    obs=0;exp=0.;n=0
    for k in keys:
        ws=words[k][:20000]
        if len(ws)<5000: continue
        lines=[];cur=[]
        for w in ws:
            cur+= list(w) if unit=='letter' else [w]
            if len(cur)>=cap: lines.append(cur);cur=[]
        v=[l[0][0] for l in lines]
        for i in range(0,len(v)-12,12):   # pseudo-paragraphs of 12 lines
            p=v[i:i+12];c=C.Counter(p);N=len(p)
            obs+=sum(p[j]==p[j+1] for j in range(N-1));exp+=sum(x*(x-1) for x in c.values())/(N*(N-1))*(N-1);n+=N-1
    return obs/exp,n
print('French letters-as-tokens, word-aligned lines of ~9: line-initial letter lag-1 ratio %.3f (n=%d)'%cal('letter',9))
print('French words-as-tokens, lines of 9: line-initial first letter lag-1 ratio %.3f (n=%d)'%cal('word',9))
