#!/usr/bin/env python3
"""Turn verified raw corpora (see fetch.py) into committed words.json.gz + audit.json.
Raw archives are read in place from the cache directory; nothing is executed from them.

  uv run python -I -B research/corpora/prepare.py --raw-dir ~/.cache/voynich-corpora [names...]

Flo's Lobster"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script directory
import argparse, csv, io, re, tarfile, zipfile
import xml.etree.ElementTree as ET
import normalize as N
from fetch import SOURCES

HERE = Path(__file__).resolve().parent
XML_LANG = '{http://www.w3.org/XML/1998/namespace}lang'
JOIN = '\x00'


def local(tag):
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else ''


def tei_text(body):
    """Latin TEI body: drop notes, <sic> readings and non-Latin elements; honour break="no"."""
    out = []

    def walk(el):
        tag = local(el.tag)
        if tag in ('lb', 'pb', 'cb', 'milestone'):
            out.append(JOIN if el.get('break') == 'no' else ' ')
        elif tag in ('p', 'head', 'div', 'ab', 'l', 'lg', 'item'):
            out.append(' ')
        if el.text:
            out.append(el.text)
        for ch in el:
            t = local(ch.tag)
            lang = ch.get(XML_LANG)
            if t not in ('note', 'sic') and not (lang and lang != 'la'):
                walk(ch)
            if ch.tail:
                out.append(ch.tail)
        if tag in ('p', 'head', 'div', 'ab', 'l', 'lg', 'item'):
            out.append(' ')

    walk(body)
    return re.sub(r'-?\s*' + JOIN + r'\s*', '', ''.join(out))


def latin_alc(raw):
    texts = {}
    with zipfile.ZipFile(raw / 'alcorpus_0.4.0.zip') as z:
        for info in sorted(z.infolist(), key=lambda i: i.filename):
            if not info.filename.endswith('_la.xml'):
                continue
            root = ET.fromstring(z.read(info))
            body = next(e for e in root.iter() if local(e.tag) == 'body')
            t = N.Text()
            t.add_runs(tei_text(body))
            header = next(e for e in root.iter() if local(e.tag) == 'teiHeader')
            title = next((e for e in header.iter() if local(e.tag) == 'title'), None)
            author = next((e for e in header.iter() if local(e.tag) == 'author'), None)
            tid = Path(info.filename).stem
            texts[tid] = (t, tid, dict(
                title=' '.join(''.join(title.itertext()).split()) if title is not None else 'unknown',
                author=' '.join(''.join(author.itertext()).split()) if author is not None else 'unknown',
                period='12th-13th c. Arabic-Latin translations (corpus scope); no per-text date in TEI'))
    return texts, 'Arabic and Latin Corpus v0.4.0 (Hasse, Würzburg), Zenodo 10.5281/zenodo.21065898, CC BY-SA 4.0'


def ref_header(s):
    h = s[s.find('<header>') + 8:s.find('</header>')]
    return {m.group(1): m.group(2).strip() for m in re.finditer(r'^([\w-]+): (.*)$', h, re.M)}


def german_ref(raw):
    texts = {}
    with tarfile.open(raw / 'ReF-v1.0.2.tar.gz') as tf:
        for m in sorted(tf.getmembers(), key=lambda m: m.name):
            parts = Path(m.name).parts
            if not (m.isfile() and m.name.endswith('.xml') and len(parts) >= 3 and parts[-2] in ('ref-rub', 'ref-mlu')):
                continue
            s = tf.extractfile(m).read().decode('utf-8')
            h = ref_header(s)
            if h.get('time', '')[:2] not in ('14', '15'):
                continue
            root = ET.fromstring(s)
            t = N.Text()
            for tok in root.iter('tok_anno'):
                # ascii layer: abbreviations expanded (pondꝰ -> pondus); {n} marks unresolved signs
                t.add_runs(re.sub(r'\{\d+\}', '', tok.get('ascii', tok.get('utf', ''))))
            tid = Path(m.name).stem
            texts[tid] = (t, tid, dict(subcorpus=parts[-2], **{k: h.get(k, 'unknown') for k in
                         ['text', 'text-author', 'date', 'time', 'genre', 'text-type', 'medium', 'language-area']}))
    return texts, 'Referenzkorpus Frühneuhochdeutsch v1.0.2 (ReF.RUB, ReF.MLU; time 14th-15th c.), Zenodo 10.5281/zenodo.5793616, CC BY-SA 4.0'


def german_rem(raw):
    texts = {}
    with zipfile.ZipFile(raw / 'ReM-v2.1_tei.zip') as z:
        for info in sorted(z.infolist(), key=lambda i: i.filename):
            if not info.filename.endswith('.xml'):
                continue
            root = ET.fromstring(z.read(info))
            t = N.Text()
            for w in root.iter():
                if local(w.tag) == 'w':
                    t.add_runs(w.get('norm', ''))
            header = next(e for e in root.iter() if local(e.tag) == 'teiHeader')
            terms = [(e.get('type'), (e.text or '').strip()) for e in header.iter() if local(e.tag) == 'term']
            title = next((e for e in header.iter() if local(e.tag) == 'title'), None)
            cls = next((e.text for e in header.iter() if local(e.tag) == 'classCode'), None)
            dates = sorted({(e.text or '').strip() for e in header.iter() if local(e.tag) == 'origDate'})
            tid = Path(info.filename).stem
            texts[tid] = (t, tid, dict(title=' '.join(''.join(title.itertext()).split()) if title is not None else 'unknown',
                                      topics=[v for k, v in terms if k == 'topic'],
                                      text_type=[v for k, v in terms if k == 'text-type'],
                                      form={'P': 'prose', 'V': 'verse', 'U': 'charter'}.get(cls, 'unknown'),
                                      orig_date=dates, period='ReM scope 1050-1350'))
    return texts, 'Referenzkorpus Mittelhochdeutsch v2.1 (TEI, norm attribute), Zenodo 10.5281/zenodo.13982324, CC BY-SA 4.0'


COMETA_CONTENTS = {  # from the Zenodo record description (15300719)
    'BmC-34': 'Roman de Flamenca', 'BmT-2884': "Las leys d'amors", 'Arsenal_6355': 'Vida de Santa Enimia',
    'Français_1049': 'Trepas du roy Robert; Libre de vicis et de vertutz (A); Barlam et Josaphas',
    'Français_2232': 'Roman de Philomena (P)', 'Français_13503': 'Vie de sainte Douceline',
    'Français_13504': "Vie de saint Elzéar; vision de Marguerite d'Oingt; Vie de Sainte Delphine",
    'Français_13509': 'Vida de sant Honorat (R); fragment de sermon; Lettre de Jesus Crist',
    'Français_25425': 'Chanson de la Croisade contre les Albigeois', 'Latin_901': 'Plaintes de la Vierge',
    'NAF_6195': 'Vida de sant Honorat (M)',
    'NAF_11151': 'sentences arbitrales (1280, 1298); Mulomedicina (veterinary); la recepta del vi',
    'NAF_11180': 'Planh de la Vierge', 'Additional_10323': 'Vida de sant Honorat (O)',
    'Additional_21218': 'Roman de Philomena (B)', 'Harley_3041': 'Tenson entre Aicart et Girard',
    'Harley_7403': 'Évangile de Nicodème; XV signes; bois de la Croix; traité de diététique; repentir du pécheur; doctrinal',
}


def occitan_cometa(raw):
    texts = {}
    for name in sorted(COMETA_CONTENTS):
        s = (raw / f'{name}.txt').read_text(encoding='utf-8')
        s = re.sub(r'-[ \t]*\r?\n[ \t]*', '', s)           # rejoin words hyphenated at line ends
        s = re.sub(r'\.\s*[IVXLCDM]+\s*\.', ' ', s)          # drop dotted Roman numerals (.VII.)
        t = N.Text()
        t.add_runs(s)
        texts[name] = (t, name, dict(manuscript=name, contents=COMETA_CONTENTS[name],
                                     transcription='diplomatic, HTR + manual correction; abbreviations expanded; u/v regularised'))
    return texts, "COMETA (Wiedner 2025), Zenodo 10.5281/zenodo.15300719, CC BY 4.0"


PREPARE = dict(latin_alc=latin_alc, german_ref=german_ref, german_rem=german_rem, occitan_cometa=occitan_cometa)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw-dir', type=Path, required=True)
    ap.add_argument('--out-dir', type=Path, default=HERE, help='parent directory for outputs (default: committed location)')
    ap.add_argument('names', nargs='*', default=sorted(PREPARE))
    args = ap.parse_args()
    for name in args.names:
        raw = args.raw_dir.expanduser().resolve() / name
        texts, source = PREPARE[name](raw)
        out = args.out_dir.resolve() / name
        out.mkdir(parents=True, exist_ok=True)
        raw_files = {fn: N.sha(raw / fn) for _, fn, _ in SOURCES[name]}
        a = N.write(out, texts, dict(description=source, raw_sha256=raw_files))
        print(f"{name}: {a['texts']} texts, {a['tokens']:,} words, {a['excluded_unsupported_words']:,} excluded runs", flush=True)


if __name__ == '__main__':
    main()
