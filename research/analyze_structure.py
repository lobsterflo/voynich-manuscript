#!/usr/bin/env python3
"""Bounded initial H-layer experiments. Run from repo root: python3 research/analyze_structure.py.
Only writes derived files under research/results. Python standard library only.
"""
import collections as C
import hashlib
import json
import math
from pathlib import Path
import random
import re
import platform

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'resources/LSI_ivtff_0d.txt'
OUT = ROOT / 'research/results'
SEED, REPS = 408, 199
BASIC = re.compile(r'[a-z]+\Z')
CLUSTERS = re.compile(r'ckh|cth|cph|cfh|ch|sh|.')

def split_for(page):
    n = re.match(r'f(\d+)', page)[1]
    return 'discovery' if int(hashlib.sha256(n.encode()).hexdigest(),16)%2 == 0 or n in {'1','3','10'} else 'validation'

def clean(body, comma):
    # Tags adjacent to a letter can describe a special variant: exclude affected token.
    body = re.sub(r'\{[^}]*\}', '', body)
    body = body.replace('<->', '#').replace('<$>', '')
    body = re.sub(r'<!@[^>]*>|<@[^>]*>', '~', body)
    body = re.sub(r'<![^>]*>', '', body)  # diagram annotation already separated by #
    body = re.sub(r'<[^>]*>', '~', body)
    body = body.replace('!','').replace('%','~').replace(' ','')
    body = body.replace(',', '.' if comma == 'split' else '')
    # Unknown punctuation stays in a slot and excludes that token, not neighboring positions.
    segments = []
    for seg in re.split(r'#|-(?!$)',body):
        parts = re.split(r'\.',seg.rstrip('-='))
        segments.append([p if BASIC.fullmatch(p) else None for p in parts if p])
    return segments

def load(comma='split'):
    rows, meta, codes = [], {}, C.Counter()
    for lineno,line in enumerate(SOURCE.read_text().splitlines(),1):
        h = re.match(r'^(?:##\s*)?<([^>.;,]+)>\s*(.*)',line)
        if h and not line.startswith('# '):
            meta[h[1]] = dict(re.findall(r'\$([A-Z])=([^\s>}]+)',h[2]))
        m = re.match(r'^<(f[^.,]+)\.(\d+[a-z]?),([@+*=&~]?)([^;]+);([A-Z])>\s*(.*)',line)
        if not m: continue
        page,num,mark,kind,code,body=m.groups(); codes[code]+=1
        if code != 'H': continue
        rows.append(dict(page=page,line=num,marker=mark,kind=kind,body=body,
                         segments=clean(body,comma),meta=meta.get(page,{}),source_line=lineno,
                         split=split_for(page)))
    assert len({(r['page'],r['line'],r['kind']) for r in rows})==len(rows), 'duplicate H loci'
    assert len(rows)==5216, 'unexpected H coverage; audit before proceeding'
    return rows,codes

def tokens(r): return [x for seg in r['segments'] for x in seg]
def good(r): return [x for x in tokens(r) if x]
def mean(xs): return sum(xs)/len(xs) if xs else None
def mi(seqs):
    a,b,p=C.Counter(),C.Counter(),C.Counter()
    for s in seqs:
        for x,y in zip(s,s[1:]): a[x]+=1;b[y]+=1;p[x,y]+=1
    n=sum(p.values())
    return sum(v/n*math.log2(v*n/(a[x]*b[y])) for (x,y),v in p.items())
def interval(v):
    s=sorted(v);return dict(mean=mean(s),p025=s[int(.025*len(s))],p975=s[int(.975*len(s))])
def upper_p(obs, null): return (1+sum(v>=obs for v in null))/(1+len(null))
def transitions(rows):
    result={}
    for split in ['discovery','validation']:
        words=[w for r in rows if r['split']==split for w in good(r)]
        for mode in ['eva_components','coalesced_clusters']:
            seqs=[list(w) if mode=='eva_components' else CLUSTERS.findall(w) for w in words]
            obs=mi(seqs); rng=random.Random(SEED); null=[]
            # 49 permutations suffice as this is a coarse null rejection, not a significance hunt.
            for _ in range(49):
                perm=[]
                for s in seqs:
                    t=s.copy();rng.shuffle(t);perm.append(t)
                null.append(mi(perm))
            result[split+'_'+mode]=dict(words=len(words),observed_MI_bits=obs,null=interval(null),p_upper=upper_p(obs,null),permutations=49)
    return result

def position(rows, feature=None):
    usable=[r for r in rows if len(tokens(r))>=3 and tokens(r)[0] is not None]
    discover=[r for r in usable if r['split']=='discovery']
    first=C.Counter(tokens(r)[0][0] for r in discover)
    interior=C.Counter(w[0] for r in discover for w in tokens(r)[1:-1] if w)
    scores={c:(v/sum(first.values()))/(interior[c]/sum(interior.values())) for c,v in first.items() if v>=30 and interior[c]}
    selected=feature or max(scores,key=scores.get)
    def effect(rs, arrays=None):
        ts=arrays if arrays is not None else [tokens(r) for r in rs]
        f=[t[0].startswith(selected) for t in ts if t[0]]
        ins=[w.startswith(selected) for t in ts for w in t[1:-1] if w]
        return mean(f)-mean(ins)
    result={'selected_initial':selected,'discovery_enrichment_candidates':scores}
    for split in ['discovery','validation']:
        rs=[r for r in usable if r['split']==split]
        ts=[tokens(r) for r in rs]
        f=[t[0].startswith(selected) for t in ts]
        ins=[w.startswith(selected) for t in ts for w in t[1:-1] if w]
        obs=effect(rs); rng=random.Random(SEED);null=[]
        # Randomize only certain-token slots; missing slots do not move.
        for _ in range(REPS):
            arrays=[]
            for t in ts:
                vals=[w for w in t if w];rng.shuffle(vals);it=iter(vals)
                arrays.append([next(it) if w else None for w in t])
            null.append(effect(rs,arrays))
        result[split]=dict(lines=len(rs),first_count=sum(f),first_total=len(f),interior_count=sum(ins),interior_total=len(ins),difference=obs,null=interval(null),p_upper=upper_p(obs,null),
            initial_component_first=C.Counter(t[0][0] for t in ts),
            initial_component_interior=C.Counter(w[0] for t in ts for w in t[1:-1] if w),
            final_component_last=C.Counter(t[-1][-1] for t in ts if t[-1]),
            final_component_interior=C.Counter(w[-1] for t in ts for w in t[1:-1] if w),
            mean_component_length_first=mean([len(t[0]) for t in ts]),
            mean_component_length_interior=mean([len(w) for t in ts for w in t[1:-1] if w]))
    return result

def repetition(rows):
    segs=[seg for r in rows for seg in r['segments']]
    def counts(ss):
        same=total=0
        for seg in ss:
            for a,b in zip(seg,seg[1:]):
                if a and b:total+=1;same+=(a==b)
        return same,total
    same,total=counts(segs);null=[];rng=random.Random(SEED)
    for _ in range(REPS):
        shuffled=[]
        for s in segs:
            vals=[w for w in s if w];rng.shuffle(vals);it=iter(vals)
            shuffled.append([next(it) if w else None for w in s])
        null.append(counts(shuffled)[0])
    lines=C.defaultdict(list)
    for r in rows:
        t=tokens(r)
        if len(t)>=4 and all(t):lines[tuple(t)].append(r['page']+'.'+r['line'])
    dup=[dict(tokens=k,loci=v) for k,v in lines.items() if len(v)>1]
    examples=[]
    for r in rows:
        for s in r['segments']:
            for a,b in zip(s,s[1:]):
                if a and a==b:examples.append(dict(locus=r['page']+'.'+r['line'],token=a))
    # Non-edge control restricts randomizations to interior slots, preserving line endpoints.
    interior=[]
    for r in rows:
        ss=[s.copy() for s in r['segments']]
        if ss and ss[0]:ss[0]=ss[0][1:]
        if ss and ss[-1]:ss[-1]=ss[-1][:-1]
        interior.extend(ss)
    si,ti=counts(interior);ni=[]
    for _ in range(REPS):
        perm=[]
        for s in interior:
            vals=[w for w in s if w];rng.shuffle(vals);it=iter(vals)
            perm.append([next(it) if w else None for w in s])
        ni.append(counts(perm)[0])
    return dict(adjacent_identical=same,eligible_pairs=total,rate=same/total,null_counts=interval(null),p_upper=upper_p(same,null),
                interior_only=dict(observed=si,pairs=ti,null_counts=interval(ni),p_upper=upper_p(si,ni)),
                duplicate_clean_lines_ge4=dup,eligible_clean_lines=sum(len(v) for v in lines.values()),examples=examples[:30])

def section_prediction(rows, grouped_null=False):
    pages=C.defaultdict(list);metadata={}
    for r in rows:pages[r['page']].extend(good(r));metadata[r['page']]=r['meta']
    train=[p for p in pages if split_for(p)=='discovery']
    test=[p for p in pages if split_for(p)=='validation']
    def label(p): return metadata[p].get('I','?')
    support={s:C.Counter(label(p) for p in ps) for s,ps in [('train',train),('test',test)]}
    classes=sorted(c for c,n in support['train'].items() if n>=5 and support['test'][c]>=5)
    train=[p for p in train if label(p) in classes];test=[p for p in test if label(p) in classes]
    out=dict(support=support,classes=classes,train_pages=train,test_pages=test)
    for mode in ['tokens','eva_components']:
        features={p:C.Counter(pages[p] if mode=='tokens' else ''.join(pages[p])) for p in train+test}
        vocab=set(k for p in train for k in features[p]);v=len(vocab)
        def fit_predict(labels):
            counts={c:C.Counter() for c in classes}
            for p,c in zip(train,labels):counts[c].update({k:n for k,n in features[p].items() if k in vocab})
            totals={c:sum(counts[c].values()) for c in classes}
            logs={c:{k:math.log((counts[c][k]+1)/(totals[c]+v)) for k in vocab} for c in classes}
            # Equal class priors: evaluate balanced accuracy. Unknown test features ignored.
            return [max(classes,key=lambda c:sum(n*logs[c][k] for k,n in features[p].items() if k in vocab)) for p in test]
        labels=[label(p) for p in train];actual=[label(p) for p in test]
        def score(pred):return mean([mean([a==b for a,b in zip(actual,pred) if a==c]) for c in classes])
        pred=fit_predict(labels);obs=score(pred);null=[];rng=random.Random(SEED)
        for _ in range(REPS):
            if grouped_null:
                # Shuffle complete label vectors among folios with equal panel count.
                # Both faces stay coupled; foldouts are not split into extra replicates.
                groups=C.defaultdict(list)
                for i,p in enumerate(train):groups[re.match(r'f(\d+)',p)[1]].append(i)
                strata=C.defaultdict(list)
                for inds in groups.values():strata[len(inds)].append(inds)
                y=labels.copy()
                for sets in strata.values():
                    shuffled=sets.copy();rng.shuffle(shuffled)
                    for target,source in zip(sets,shuffled):
                        for i,j in zip(target,source):y[i]=labels[j]
            else:
                y=labels.copy();rng.shuffle(y)
            null.append(score(fit_predict(y)))
        confusion={c:C.Counter(b for a,b in zip(actual,pred) if a==c) for c in classes}
        out[mode]=dict(balanced_accuracy=obs,chance=1/len(classes),null=interval(null),p_upper=upper_p(obs,null),confusion=confusion,
                       predictions=[dict(page=p,actual=a,predicted=b,quire=metadata[p].get('Q'),hand=metadata[p].get('H'),inherited_L=metadata[p].get('L')) for p,a,b in zip(test,actual,pred)])
    return out

def main():
    OUT.mkdir(exist_ok=True)
    rows,codes=load();prose=[r for r in rows if r['kind']=='P0']
    # Small parser checks target IVTFF traps rather than mirror corpus outcomes.
    assert clean('ch!ol.daiin<-><!plant>qok?y<$>','split')==[['chol','daiin'],[None]]
    assert clean('a,b.o<!@252>r.%','join')==[['ab',None,None]]
    inventory=dict(source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),python=platform.python_version(),seed=SEED,permutations=REPS,
                   code_rows=codes,H_rows=len(rows),H_pages=len({r['page'] for r in rows}),kinds=C.Counter(r['kind'] for r in rows),
                   P0_rows=len(prose),P0_slots=sum(len(tokens(r)) for r in prose),P0_valid_tokens=sum(len(good(r)) for r in prose),
                   P0_uncertain_slots=sum(tokens(r).count(None) for r in prose),
                   H_body_characters=C.Counter(''.join(r['body'] for r in rows)),
                   top_tokens=C.Counter(w for r in prose for w in good(r)).most_common(25),
                   raw_P0_comma_rows=sum(',' in r['body'] for r in prose),
                   prose_split_pages={s:len({r['page'] for r in prose if r['split']==s}) for s in ['discovery','validation']})
    (OUT/'inventory.json').write_text(json.dumps(inventory,indent=2)+'\n')
    with (OUT/'H_records.jsonl').open('w') as f:
        for r in rows:f.write(json.dumps(r)+'\n')
    print('Inventory:',len(rows),'H rows;',len(prose),'P0 rows;',inventory['P0_valid_tokens'],'valid P0 tokens',flush=True)
    results={}
    for name,fn in [('transitions',transitions),('position',position),('repetition',repetition),('section_prediction',section_prediction)]:
        results[name]=fn(prose)
        (OUT/(name+'.json')).write_text(json.dumps(results[name],indent=2)+'\n')
        print('Completed',name,flush=True)
    joined,_=load('join');jp=[r for r in joined if r['kind']=='P0']
    nointrusion=[r for r in prose if '<->' not in r['body']]
    sens=dict(comma_join_position=position(jp,results['position']['selected_initial']),
              no_intrusion_position=position(nointrusion,results['position']['selected_initial']),
              comma_join_repetition=repetition(jp))
    (OUT/'sensitivity.json').write_text(json.dumps(sens,indent=2)+'\n')
    # Compact resume-friendly summary; full tables remain in JSON.
    summary={'inventory':{k:v for k,v in inventory.items() if k not in ['H_body_characters','code_rows']},
             'transitions':results['transitions'],'position':{s:results['position'][s] for s in ['selected_initial','discovery','validation']},
             'repetition':{k:v for k,v in results['repetition'].items() if k!='examples'},
             'section':{m:{k:v for k,v in results['section_prediction'][m].items() if k!='predictions'} for m in ['tokens','eva_components']},
             'sensitivity':{k:v['validation'] if 'position' in k else {kk:vv for kk,vv in v.items() if kk!='examples'} for k,v in sens.items()}}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('Saved results under',OUT)
if __name__=='__main__':main()
