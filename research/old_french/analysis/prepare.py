#!/usr/bin/env python3
"""Local BFM audit; aggregates to stdout only. Flo's Lobster."""
from pathlib import Path
import collections as C, gzip, hashlib, json, re, unicodedata as U, zipfile, xml.etree.ElementTree as E
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SRC=HERE.parent/'bfm2026'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def packed(p,x):
 with p.open('wb') as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as g:g.write(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def metadata():
 ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 with zipfile.ZipFile(SRC/'BFM2022-metadata.xlsx') as z:
  ss=[''.join(t.itertext()) for t in E.fromstring(z.read('xl/sharedStrings.xml'))]; rows=[]
  for row in E.fromstring(z.read('xl/worksheets/sheet1.xml')).find('s:sheetData',ns):
   d={}
   for c in row:
    v=c.find('s:v',ns);d[re.sub('[0-9]','',c.attrib['r'])]=ss[int(v.text)] if c.attrib.get('t')=='s' else v.text if v is not None else ''
   rows.append(d)
  headers=rows[0];return [{headers[k]:v for k,v in r.items()} for r in rows[1:]]
def normal(w):
 s=''.join(c for c in U.normalize('NFD',w.lower().replace('œ','oe').replace('æ','ae').replace('ſ','s')) if U.category(c)!='Mn')
 return s if re.fullmatch('[a-z]+',s) else None
def main():
 md=metadata();assert len({r['id'] for r in md})==len(md);md={r['id']:r for r in md}
 parent={i:i for i in md}
 def find(i):
  while parent[i]!=i:i=parent[i]
  return i
 def union(a,b):parent[find(a)]=find(b)
 seen={}
 for i,m in sorted(md.items()):
  keys=[('deaf',m.get('DEAF','').rstrip('*')),('author_title',m.get('auteur',''),m.get('titre',''))]
  for family in ['SBath','SGenPr','quenouilles','louis11_','grchron']:
   if i.startswith(family):keys.append(('conservative_family',family))
  for k in keys:
   if k in seen:union(i,seen[k])
   else:seen[k]=i
 groups=C.defaultdict(list)
 for i in md:groups[find(i)].append(i)
 names={i:min(g) for g in groups.values() for i in g};strata=C.defaultdict(list)
 for g in groups.values():
  name=min(g);cent=C.Counter(md[i].get('siècle','unknown') for i in sorted(g)).most_common(1)[0][0];form=C.Counter(md[i].get('forme','unknown') for i in sorted(g)).most_common(1)[0][0];strata[cent,form].append(name)
 folds={}
 for stratum,gs in sorted(strata.items()):
  for j,g in enumerate(sorted(gs,key=lambda x:hashlib.sha256(('French19|'+x).encode()).digest())):folds[g]=j%5
 out=[];bodies={};tot=C.Counter();brackets=C.Counter()
 with zipfile.ZipFile(SRC/'texts.zip') as z:
  for info in sorted(z.infolist(),key=lambda i:i.filename):
   if not info.filename.endswith('.txt'):continue
   i=Path(info.filename).stem;assert i in md
   raw=z.read(info);s=raw.decode('utf-8-sig');spans=re.findall(r'\[[^\]]*\]',s);brackets['closed_spans']+=len(spans);brackets['span_characters']+=sum(map(len,spans))
   # Exclude complete bracket annotations and any residual line with an unmatched bracket.
   s=re.sub(r'\[[^\]]*\]',' ',s);ls=s.splitlines();bad=[l for l in ls if '[' in l or ']' in l];s='\n'.join(l for l in ls if '[' not in l and ']' not in l)
   brackets['residual_lines_excluded']+=len(bad);brackets['residual_line_characters']+=sum(map(len,bad))
   native=re.findall(r'[^\W\d_]+',U.normalize('NFC',s.lower()));ws=[normal(w) for w in native];words=[w for w in ws if w]
   c=C.Counter(words);chars=C.Counter(''.join(words));tot.update(tokens=len(words),characters=sum(chars.values()),files=1,bytes=len(raw));m=md[i]
   out.append(dict(id=i,member=info.filename,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),metadata=m,group=names[i],fold=folds[names[i]],metadata_status='BFM2022 exact ID match',tokens=len(words),types=len(c),characters=sum(chars.values()),excluded_unsupported_words=sum(w is None for w in ws),native_word_runs=len(native),accented_or_ligature_runs=sum(any(ord(ch)>127 for ch in w) for w in native),character_counts=chars))
   bodies[i]=words
 assert set(bodies)==set(md)
 report=dict(authorship="Flo's Lobster",date='2026-12-06',source_files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(SRC.iterdir()) if p.is_file()},files=out,totals=tot,groups=len(groups),fold_groups=dict(C.Counter(folds.values())),metadata_match_count=len(out),newer_unmatched_count=0,bracket_exclusions=brackets,strata={key:dict(C.Counter(r['metadata'].get(key,'unknown') for r in out)) for key in ['siècle','genre','forme','dialecte']})
 dump(HERE/'corpus_audit.json',report);packed(HERE/'corpus_words.json.gz',bodies)
 protected={str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted((ROOT/'research').rglob('*')) if p.is_file() and HERE not in p.parents and p.name!='VOYNICH_CODEX_LOG.md'}
 for p in sorted((ROOT/'resources').rglob('*')):
  if p.is_file():protected[str(p.relative_to(ROOT))]=dict(bytes=p.stat().st_size,sha256=sha(p))
 dump(HERE/'protected.json',protected)
 log=ROOT/'research/VOYNICH_CODEX_LOG.md';dump(HERE/'log_prefix.json',dict(bytes=log.stat().st_size,sha256=sha(log)))
 print(json.dumps(dict(totals=tot,groups=len(groups),matched=len(out),bracket_exclusions=brackets)))
if __name__=='__main__':main()
