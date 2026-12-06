#!/usr/bin/env python3
"""Flo's Lobster — extract real local parallel gettext comparison material.
No network, no generated language samples. Run: python3 research/phase2_references.py
"""
import collections as C
import hashlib
import json
from pathlib import Path
import re
import struct
import unicodedata as U
BASE=Path(__file__).resolve().parents[1]/'research/phase2'
LANGS=['de','fi','tr','he','ar','es','ru','zh_CN']
DOMAINS=['fwupd','debconf','update-notifier']
HE=dict(zip('אבגדהוזחטיכךלמםנןסעפףצץקרשת',['a','b','g','d','h','w','z','kh','t','y','kh','kh','l','m','m','n','n','s','a','p','p','ts','ts','q','r','sh','t']))
AR=dict(zip('ءآأؤإئابتثجحخدذرزسشصضطظعغفقكلمنهويىة',['a','a','a','w','a','y','a','b','t','th','j','h','kh','d','dh','r','z','s','sh','s','d','t','z','a','gh','f','q','k','l','m','n','h','w','y','y','h']))
RU=dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',['a','b','v','g','d','e','e','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','kh','ts','ch','sh','shch','','y','','e','yu','ya']))
def romanise(s,lang):
 s=U.normalize('NFKC',s.lower())
 table={'he':HE,'ar':AR,'ru':RU}.get(lang,{})
 s=''.join(table.get(c,c) for c in s)
 s=U.normalize('NFKD',s).replace('ß','ss').replace('ı','i').replace('ł','l')
 return ''.join(c for c in s if not U.combining(c))
def words(s):return re.findall(r'[^\W\d_]+',s.lower(),re.UNICODE)
def sanitise(s):
 s=re.sub(r'%\([^)]+\)[#0\- +\d.]*[a-zA-Z]|%(?:\d+\$)?[#0\- +\d.*]*[a-zA-Z%]',' ',s)
 s=re.sub(r'<[^>]+>|https?://\S+|\\[nrt]',' ',s)
 return s

def read_mo(path):
 b=path.read_bytes();endian='<' if b[:4]==b'\xde\x12\x04\x95' else '>'
 magic,revision,n,ot,tt,_,_=struct.unpack_from(endian+'7I',b)
 assert magic==0x950412de
 pairs=[]
 for i in range(n):
  no,oo=struct.unpack_from(endian+'2I',b,ot+8*i);nt,to=struct.unpack_from(endian+'2I',b,tt+8*i)
  pairs.append((b[oo:oo+no],b[to:to+nt]))
 header=next((v for k,v in pairs if not k),b'')
 match=re.search(rb'charset=([^\s;\\]+)',header);enc=match[1].decode('ascii') if match else 'utf-8'
 result={}
 for k,v in pairs:
  if not k:continue
  # Singular message and first translation; never treat plural variants as extra data.
  key=k.split(b'\0')[0].decode(enc,errors='strict');val=v.split(b'\0')[0].decode(enc,errors='strict')
  result[key]=val
 return result,enc,hashlib.sha256(b).hexdigest()

def main():
 data={l:{} for l in LANGS};manifest=[]
 for lang in LANGS:
  for domain in DOMAINS:
   p=Path('/usr/share/locale')/lang/'LC_MESSAGES'/(domain+'.mo')
   if not p.exists():continue
   d,enc,sha=read_mo(p);data[lang].update(d)
   manifest.append(dict(path=str(p),encoding=enc,sha256=sha,messages=len(d)))
 keys=set.intersection(*(set(data[l]) for l in LANGS))
 messages=[]
 for key in sorted(keys):
  source=sanitise(key)
  if len(words(source))<3:continue
  translated={l:sanitise(data[l][key]) for l in LANGS}
  if any(not words(s) or s.strip()==source.strip() for s in translated.values()):continue
  h=hashlib.sha256(('flo-phase2-ref|'+key).encode()).hexdigest()
  split='test' if int(h,16)%5==0 else 'train'
  messages.append(dict(key=key,split=split,rank=h,text={'en':source,**translated}))
 messages.sort(key=lambda x:x['rank'])
 out=dict(authorship="Flo's Lobster",provenance='Installed GNU MO translated software messages; common source keys across eight translations; English keys as ninth sample',
          selection='Common keys, >=3 English alphabetic tokens, no empty/identical translations; SHA256 rank; hash mod5=0 test',
          files=manifest,romanisation={'he':HE,'ar':AR,'ru':RU,'Latin':'NFKD; strip combining accents; ß->ss, ı->i, ł->l'},messages=messages)
 (BASE/'references/local_corpus.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 counts={split:{l:sum(len(words(m['text'][l])) for m in messages if m['split']==split) for l in ['en']+LANGS} for split in ['train','test']}
 print('Real parallel messages',len(messages),'split',dict(C.Counter(m['split'] for m in messages)))
 print('Native token availability:',json.dumps(counts))
if __name__=='__main__':main()
