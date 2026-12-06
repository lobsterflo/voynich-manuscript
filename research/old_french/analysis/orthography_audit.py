#!/usr/bin/env python3
"""Native BFM character audit, no passages. Flo's Lobster."""
import collections as C,json,re,unicodedata as U,zipfile
from pathlib import Path
from prepare import dump,sha
HERE=Path(__file__).resolve().parent

def main():
 audit=json.loads((HERE/'corpus_audit.json').read_text());files=[];total=C.Counter();excluded=C.Counter()
 with zipfile.ZipFile(HERE.parent/'bfm2026/texts.zip') as z:
  for row in audit['files']:
   s=z.read(row['member']).decode('utf-8-sig');s=re.sub(r'\[[^\]]*\]',' ',s);s='\n'.join(l for l in s.splitlines() if '[' not in l and ']' not in l);s=U.normalize('NFC',s.lower());c=C.Counter(ch for ch in s if ch.isalpha());total.update(c)
   files.append(dict(id=row['id'],native_lowercase_letter_counts=c,letter_count=sum(c.values()),native_i_j_u_v_counts={ch:c[ch] for ch in 'ijuv'},non_ascii_letter_occurrences=sum(n for ch,n in c.items() if ord(ch)>127),ligature_and_long_s_counts={ch:c[ch] for ch in ['œ','æ','ſ']},folded_letter_counts=row['character_counts']))
 dump(HERE/'orthography_audit.json',dict(authorship="Flo's Lobster",date='2026-12-06',corpus_audit_sha256=sha(HERE/'corpus_audit.json'),method='Same bracket exclusions as prepare.py; NFC/lowercase native alphabetic codepoints before accent/ligature folding; no word lists.',native_lowercase_letter_counts=total,files=files))
 print('Native orthography counts saved for219 files; no words emitted.')
if __name__=='__main__':main()
