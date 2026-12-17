"""Pinned native-script inputs; no text export. Flo's Lobster."""
from hashlib import sha256
from pathlib import Path
from urllib.parse import quote
import gzip,json,re,sys,unicodedata as ud,zipfile
from xml.etree import ElementTree as ET

HERE=Path(__file__).resolve().parent
R=HERE.parent
CACHE=HERE.parents[2]/'research-notes/multilingual'
MAN=HERE/'sources.json'
HEBREW=['Mishneh Torah, Sanctification of the New Month','Sefer HaChinukh','Shaarei Teshuvah','Orchot Tzadikim','Tur, Orach Chaim','Sefer HaIkkarim, Maamar 1']
ALC=['Avic_Canon','Aver_Colliget','Gazali_Maqasid','Alhaz_Opt','Albucasis_Chirurgia']
LATIN={'latin_alc':[x+'_la' for x in ALC],
 'german_ref':['F019','F131','F281','F205','F206'],
 'german_rem':['M541H','M121Y','M545','M205P','M008'],
 'italian_wikisource':['decameron','trecentonovelle','masuccio_novellino','alberti_famiglia','convivio'],
 'occitan_cometa':['Français_1049','BmT-2884','Français_25425','Français_13509','Additional_10323'],
 'french':['froissart1','beauma1','CoutHector1','melusine','oresme']}
ALC_URL='https://zenodo.org/records/21065898/files/alcorpus_0.4.0.zip?download=1'


def digest(x):return sha256(x).hexdigest()


def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()


def flatten(x):
    if isinstance(x,str):yield x
    else:
        assert isinstance(x,list)
        for item in x:yield from flatten(item)


def normalise(parts,he):
    pattern=r'[א-ת]+' if he else r'[ء-غف-يٱ]+'
    for i,part in enumerate(parts):
        buf=[];indices=[]
        for j,c in enumerate(part):
            if ud.category(c).startswith('M') or c=='ـ':continue
            if he and c in "'\"׳״" and buf and j+1<len(part) and 'א'<=buf[-1]<='ת' and 'א'<=part[j+1]<='ת':continue
            buf.append(c);indices.append(j)
        for m in re.finditer(pattern,''.join(buf)):
            yield m.group(),i,indices[m.start()],indices[m.end()-1]+1


def paragraph(e):
    out=[e.text or '']
    for child in e:
        tag=child.tag.split('}')[-1]
        if tag in ('note','sic','figure','head','del','gap','add'):out.append(' ')
        elif tag in ('lb','pb','milestone'):out.append('' if child.get('break')=='no' else ' ')
        else:out.append(paragraph(child))
        out.append(child.tail or '')
    return ''.join(out)


def native(parts,he):
    counts={k:sum(part.count(c) for part in parts for c in chars) for k,chars in [('abbreviation',"׳״'\""),('hyphen','־-'),('brackets','[]<>'),('parentheses','()')]}
    words=[]
    for word,i,start,end in normalise(parts,he):
        assert 0<=start<end<=len(parts[i]);words.append(word)
    return words,dict(tokens=len(words),mark_counts=counts,units=len(parts),normalised_sha256=digest(canonical(words)))


def load(cache=CACHE):
    inv={'author':"Flo's Lobster",'unicode':ud.unidata_version,'hebrew':[],'arabic':[],'other':{}}
    out={'hebrew':[],'arabic':[]}
    for i,title in enumerate(HEBREW):
        a=json.loads((cache/f'book{i}.json').read_text());v,=a['versions']
        assert not a['warnings'] and v['language']=='he' and v['license'] in ('CC0','CC-BY-SA','CC-BY','Public Domain')
        url='https://www.sefaria.org/api/v3/texts/'+quote(title.replace(' ','_'))+'?version='+quote('hebrew|'+v['versionTitle'])+'&return_format=text_only'
        words,row=native(list(flatten(v['text'])),True)
        row.update(ref=a['ref'],url=url,edition=v['versionTitle'],source=v['versionSource'],licence=v['license'],text_sha256=digest(canonical(v['text'])))
        inv['hebrew'].append(row);out['hebrew'].append(words)
    archive=cache/'alc.zip';inv['alc']={'url':ALC_URL,'sha256':digest(archive.read_bytes()),'licence':'CC BY-SA 4.0'}
    with zipfile.ZipFile(archive) as z:
        assert sum(k.endswith('_ar.xml') for k in z.namelist())==53
        for k in ALC:
            member='alcorpus_0.4.0/'+k+'_ar.xml';raw=z.read(member);root=ET.fromstring(raw)
            assert 'by-sa/4.0' in root.find('.//{*}licence').get('target')
            parts=[paragraph(x) for x in root.find('.//{*}body').iterfind('.//{*}p')]
            words,row=native(parts,False)
            row.update(member=member,sha256=digest(raw),edition=' '.join(''.join(root.find('.//{*}sourceDesc').itertext()).split()),title=root.find('.//{*}titleStmt/{*}title').text)
            inv['arabic'].append(row);out['arabic'].append(words)
    for lang,ids in LATIN.items():
        base=R/'old_french/analysis/corpus_' if lang=='french' else R/'corpora'/lang
        def file(n):return Path(str(base)+n) if lang=='french' else base/n
        raw=file('words.json.gz').read_bytes();audit=file('audit.json').read_bytes()
        meta={r['id']:r for r in json.loads(audit)['files']}
        data=json.loads(gzip.decompress(raw));out[lang]=[data[k] for k in ids]
        inv['other'][lang]=dict(sha256=digest(raw),audit_sha256=digest(audit),ids=ids,tokens=[len(x) for x in out[lang]])
        assert len({meta[k]['group'] for k in ids})==5
        if lang=='latin_alc':assert [meta[k]['metadata']['title'].strip() for k in ids]==[z['title'].strip() for z in inv['arabic']]
        del data
    return out,inv


def verified(cache=CACHE):
    data,inv=load(cache);assert inv==json.loads(MAN.read_text());return data


def fetch(cache):
    import urllib.request as u,time
    inv=json.loads(MAN.read_text());cache.mkdir(parents=True,exist_ok=True)
    for f,row in [('alc.zip',inv['alc'])]+[(f'book{i}.json',r) for i,r in enumerate(inv['hebrew'])]:
        dest=cache/f
        if dest.exists():continue
        time.sleep(1)
        with u.urlopen(row['url'],timeout=90) as res:raw=res.read()
        if f=='alc.zip':assert digest(raw)==row['sha256']
        else:assert digest(canonical(json.loads(raw)['versions'][0]['text']))==row['text_sha256']
        with dest.open('xb') as stream:stream.write(raw)


if __name__=='__main__':
    if not __debug__ or sys.version_info[:3]!=(3,12,3):raise SystemExit('Locked interpreter required')
    if sys.argv[1:]==['--fetch']:fetch(CACHE)
    elif sys.argv[1:]:raise SystemExit('Unknown arguments')
    data=verified();print({k:list(map(len,v)) for k,v in data.items()})
