"""V0 digital feasibility; no image examples or text scores. Flo's Lobster."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import median,mean
from math import comb,log
from io import BytesIO
import csv,json,sys,site,re
import numpy as np
import PIL
from PIL import Image
D=Path(__file__).resolve().parent
R=D.parent.parent
sys.path.insert(0,str(D.parent/'rosetta'))
import preview_v2 as v
import preview as p
PDF=R/'assets/beinecke-ms408-yale.pdf'
MAN=R.parent/'research-notes/visual-audit/manifest.json'
PH='b048d09835c66522cc7a6d93e3edf4693edacc403aa79f738c47a421d840f761'
MH='317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309'


def design():
    for n in range(1,201):
        for k in range(n+1):
            if sum(comb(n,j) for j in range(k,n+1))*20<=2**n:
                power=sum(comb(n,j)*7**j*3**(n-j) for j in range(k,n+1))/10**n
                if power>=.8: return dict(n=n,k=k,power=power)
                break


def join(doc,items):
    index=defaultdict(list); names=Counter(); found={}
    for i,pg in enumerate(doc):
        lines=pg.get_text().splitlines()
        if lines: index[lines[0]].append((i,lines))
    for c in items:
        ann=c['items'][0]['items']; assert len(c['items'])==len(ann)==1 and ann[0]['target']==c['id']
        assert ann[0]['motivation']=='painting' and not c.get('annotations')
        label=c['label']['none'][0]; tag=c['id'].split('/')[-1]
        matches=[i for i,lines in index[label] if tag in [l.strip() for l in lines]]
        assert len(matches)==1 and matches[0] not in found.values()
        names[label]+=1; found[tag]=matches[0]
    assert len(found)==len(items)==213 and len(doc)==214
    return {'f'+c['label']['none'][0]:found[c['id'].split('/')[-1]] for c in items
            if simple(c['label']['none'][0],names)}


def simple(label,names): return names[label]==1 and bool(re.fullmatch('[0-9]+[rv]',label))


def mask(a,k=10):
    r,g,b=a.astype(np.int16).transpose(2,0,1)
    return (g-r>=k)&(g-b>=k)&(g>=55)


def strokes(a):
    b=a.copy()
    for y in range(14,254,20):
        for x in range(12,245,12): b[y:y+2,x:x+7]=25
    return b


def inspect(doc,i):
    refs=doc[i].get_images(); assert len(refs)==1
    with Image.open(BytesIO(doc.extract_image(refs[0][0])['image'])) as img:
        w,h=img.size; x,y=w//20,h//20
        a=np.asarray(img.convert('RGB').crop((x,y,w-x,h-y)).resize((256,256),Image.Resampling.BILINEAR))
    green=mask(a); frac=float(green.mean())
    if frac<.01: return None
    tiles=green.reshape(8,32,8,32).mean(axis=(1,3)); assert tiles.mean()==frac
    return (frac,mean(abs(float(mask(a,k).mean())-frac) for k in (5,15)),1-float(mask(strokes(a)).mean())/frac)


def pair(candidates):
    edges=[]
    for a,(sa,ka,na) in candidates.items():
        for b,(sb,kb,nb) in candidates.items():
            if a<b and sa!=sb and ka==kb and max(na,nb)<=1.5*min(na,nb):
                edges.append((log(max(na,nb)/min(na,nb)),a,b))
    used=set(); quires=set()
    for _,a,b in sorted(edges):
        sa,key,_=candidates[a]; sb=candidates[b][0]
        if not used.intersection((sa,sb)):
            used.update((sa,sb)); quires.add(key[0])
    return len(used)//2,len(quires)


def collect(records,pages,allowed):
    import pymupdf as pdf
    assert pdf.VersionBind=='1.27.2.2' and PIL.__version__=='13.0.0'
    assert p.digest(PDF)==PH and p.digest(MAN)==MH
    faces={r['page']:r for r in csv.DictReader((R/'research/metadata_audit/faces.csv').open())}
    prose=Counter(); labels=set()
    for row in records:
        if row['page'] in pages and pages[row['page']][0] in allowed:
            prose[row['page']]+=sum(w is not None for s in row['segments'] for w in s)
    for line in (R/p.DATA).open():
        row=json.loads(line); a=row['page']
        if a in pages and pages[a][0] in allowed and row['kind'].startswith('L'): labels.add(a)
    with pdf.open(PDF) as doc:
        links=join(doc,json.loads(MAN.read_text())['items'])
        valid={a for a in links if a in faces and a in pages and pages[a][0] in allowed and faces[a]['panel_scope']=='single_panel'}
        def size(names):
            n=len({pages[a][0] for a in names})
            return dict(faces=len(names),groups=n) if n>=5 else None
        herb=set(); cand={}; metrics=[]
        for a in sorted(valid):
            r=faces[a]; hand=r['hand_strict']; lang=r['currier_language_strict']; q=r['quire_strict']; sheet=r['bifolio']
            if not (r['illustration']=='H' and r['layout_family']=='P' and hand.isdigit() and lang in ('A','B') and re.fullmatch('[A-Z]',q) and sheet and sheet!='UNKNOWN' and prose[a]>=30): continue
            herb.add(a); result=inspect(doc,links[a])
            if result is not None:
                cand[a]=(sheet,(q,hand,lang,a[-1]),prose[a]); metrics.append(result)
    out=dict(pdf=PH,catalogue=MH,canvas_count=213,pdf_pages=214,simple_unique=len(links),
             aligned=size(valid),label_bearing=size(valid&labels),herbal=size(herb),candidate=size(cand),design=design(),
             extraction=pdf.VersionBind,pillow=PIL.__version__,protocol=p.digest(D/'PROTOCOL.md'),audit=p.digest(Path(__file__)))
    if out['candidate']:
        sheets=len({s for s,_,_ in cand.values()}); qs=len({k[0] for _,k,_ in cand.values()})
        coverage,delta,stress=zip(*metrics); n,k=pair(cand)
        out.update(sheets=sheets,quires=qs,ceiling=sheets//2,mean_green=mean(coverage),median_shift=median(delta),
                   mean_stress_loss=mean(stress),matched=dict(pairs=n,quires=k) if n>=3 else None,
                   support=n>=10 and k>=5)
    return out,0


def check():
    a=np.full((256,256,3),(225,207,171),dtype=np.uint8)
    assert not mask(strokes(a)).any(); a[10:110,10:110]=(40,90,25)
    assert mask(a).sum()==10000 and 0<mask(strokes(a)).sum()<10000
    assert not simple('5v (part)',Counter({'5v (part)':1})) and not simple('5v',Counter({'5v':2}))
    assert pair({'a':(1,'x',40),'b':(1,'x',40),'c':(2,'x',60),'d':(3,'x',90)})==(1,1)
    assert design()['power']>=.8


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3): raise SystemExit('Locked environment required')
    check()
    if sys.argv[1:]==[]: print('Fixtures passed',design())
    elif sys.argv[1:]==['--development']:
        try:
            sys.path.append(site.getusersitepackages())
            p.collect,p.analyse=collect,lambda result,_:result
            v.run()
        except Exception as e:
            import traceback
            print(type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__)],file=sys.stderr)
            raise SystemExit('Blocked without releasing inputs') from None
    else: raise SystemExit('Unknown arguments')
