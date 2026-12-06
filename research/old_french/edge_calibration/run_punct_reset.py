#!/usr/bin/env python3
"""BFM punctuation reset sensitivity; aggregate-only output. Flo's Lobster."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import gzip,hashlib,json,re,zipfile,unicodedata as U
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; OLD=HERE.parent/'analysis'; SRC=HERE.parent/'bfm2026'
spec_path=ROOT/'research/edge_language_controls/run.py'
import importlib.util
spec=importlib.util.spec_from_file_location('edge',spec_path);E=importlib.util.module_from_spec(spec);spec.loader.exec_module(E)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def normal(w):
 s=''.join(c for c in U.normalize('NFD',w.lower().replace('œ','oe').replace('æ','ae').replace('ſ','s')) if U.category(c)!='Mn')
 return s if re.fullmatch('[a-z]+',s) else None
def load():
 audit=json.loads((OLD/'corpus_audit.json').read_text()); byid={r['id']:r for r in audit['files']}
 out={'stream':[],'punctuation':[]}; token_counts={}; boundary_counts={}
 with zipfile.ZipFile(SRC/'texts.zip') as z:
  for info in sorted(z.infolist(),key=lambda x:x.filename):
   if not info.filename.endswith('.txt'):continue
   tid=Path(info.filename).stem;r=byid[tid]
   if r['excluded_unsupported_words']:continue
   text=z.read(info).decode('utf-8-sig');text=re.sub(r'\[[^\]]*\]',' ',text);lines=text.splitlines();text='\n'.join(line for line in lines if '[' not in line and ']' not in line)
   scored_text=U.normalize('NFC',text.lower());matches=list(re.finditer(r'[^\W\d_]+',scored_text));ws=[];pun=[];prev_end=0
   for m in matches:
    w=normal(m.group())
    if w is None:continue
    gap=scored_text[prev_end:m.start()] if ws else ''
    ws.append(tuple(w));pun.append(bool(re.search(r'[.?!]',gap)));prev_end=m.end()
   assert len(ws)==r['tokens'],(tid,len(ws),r['tokens'])
   # Ensure no unexpected unsupported word was silently dropped.
   variants=[ws,[]]
   for i,w in enumerate(ws):
    if i and pun[i]:variants[1].append(None)
    variants[1].append(w)
   base=dict(id=tid,group=r['group'],unit=tid,fold=r['fold'])
   for key,words in zip(['stream','punctuation'],variants):out[key].append(base|{'words':words})
 return out
def summarize(rows):
 scores={};folds=[]
 for f in range(5):
  train=[r for r in rows if r['fold']!=f];test=[r for r in rows if r['fold']==f]
  assert not {r['group'] for r in train}&{r['group'] for r in test}
  m=E.Model(train);z=m.score(test);scores.update(z)
  n=sum(v['tokens'] for v in z.values());a=sum(v['adjacencies'] for v in z.values());b=sum(v['baseline'] for v in z.values());c=sum(v['context'] for v in z.values())
  folds.append(dict(fold=f,train_tokens=sum(sum(w is not None for w in r['words']) for r in train),test_tokens=n,test_adjacencies=a,test_resets=n-a,gain_bits_per_token=(b-c)/n,gain_bits_per_adjacency=(b-c)/a))
 n=sum(v['tokens'] for v in scores.values());a=sum(v['adjacencies'] for v in scores.values());b=sum(v['baseline'] for v in scores.values());c=sum(v['context'] for v in scores.values())
 return dict(tokens=n,adjacencies=a,resets=n-a,gain_bits_per_token=(b-c)/n,gain_bits_per_adjacency=(b-c)/a,folds=folds)
def main():
 src=SRC/'texts.zip';assert sha(src)=='74655832b87714a7d73282ab75db234d6e720ddfcec46ba28ab6c03381e3bcf9'
 raw=load();assert sum(sum(w is not None for w in r['words']) for r in raw['stream'])==6259603
 a=summarize(raw['stream']);b=summarize(raw['punctuation'])
 prior=json.loads((HERE/'results.json').read_text())['results']['BFM']['observed']
 assert a['tokens']==prior['tokens'] and a['adjacencies']==prior['adjacencies']
 assert abs(a['gain_bits_per_token']-prior['gain'])<1e-12
 assert a['resets']==217 and b['tokens']==a['tokens'] and b['resets']>=a['resets']
 out=dict(authorship="Flo's Lobster",protocol_sha256=sha(HERE/'PUNCT_RESET_PROTOCOL.md'),input_sha256=sha(src),tokens=a['tokens'],source_text_only=a,punctuation_resets=b,delta_bits_per_token=b['gain_bits_per_token']-a['gain_bits_per_token'],punctuation_rule='reset before a token if .?! occurs in the source-text gap since the prior alphabetic run; no line resets')
 (HERE/'punct_reset_results.json').write_text(json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps({k:v for k,v in out.items() if k not in ['source_text_only','punctuation_resets']}|{'source_text_gain':a['gain_bits_per_token'],'punctuation_gain':b['gain_bits_per_token'],'delta':out['delta_bits_per_token'],'tokens':a['tokens'],'source_resets':a['resets'],'punctuation_resets':b['resets'],'folds':b['folds']},indent=2))
if __name__=='__main__':main()
