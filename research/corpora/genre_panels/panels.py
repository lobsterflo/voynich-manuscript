"""Genre-matched plaintext panels for the solver ladder (strategy Step 1). Flo's Lobster.

Builds the panels in README.md from sources already in the repository plus one new file
(sources/pg26567.txt, Le Viandier de Taillevent, Project Gutenberg #26567). Nothing derived is
stored: load() rebuilds the word lists deterministically, and audit.json records their counts and
hashes so validate.py can check a rebuild.

Every work has a cross-language group: translations of one work share it (Albucasis' Surgery in
French, Latin and Arabic; Abenguefit, Rhazes, Albategni and Albumasar in Latin and Arabic), and
related works share it within a language (the Menagier and the Viandier). Groups are what any
train/challenge split must keep apart.

  .venv/bin/python -I -B research/corpora/genre_panels/panels.py --audit > research/corpora/genre_panels/audit.json
"""
import gzip
import hashlib
import importlib.util
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
VIANDIER = HERE / 'sources/pg26567.txt'
VIANDIER_SHA = 'a4d7ee13a38b0c17118e04ba8277baa77ff0b80530b36626f998ad5be88b67df'
ALC = ROOT / 'research/multilingual/sources/alc.zip'
REDUCED = set('aeiouy')  # M1's vowel-reduced Latin: remove a, e, i, o, u, y; keep j, v

# (work id, group). Order is the panel order.
PANELS = {
    'french': [('ChirAlbT', 'albucasis_surgery'), ('ImMondePrK', 'image_du_monde'),
               ('menagier', 'menagier_viandier'), ('viandier', 'menagier_viandier'),
               ('phares', 'phares_astrologues'), ('hlanc', 'lancaster_seyntz_medicines')],
    'latin': [('Abeng_SimplMed_la', 'abenguefit_simples'), ('Albucasis_Chirurgia_la', 'albucasis_surgery'),
              ('Rhaz_Alman_B_la', 'rhazes_almansor'), ('Albat_Stellarum_la', 'albategni_stars'),
              ('Albu_Intro_JS_la', 'albumasar_intro')],
    'arabic': [('Abeng_SimplMed_ar', 'abenguefit_simples'), ('Albucasis_Chirurgia_ar', 'albucasis_surgery'),
               ('Rhaz_Alman_ar', 'rhazes_almansor'), ('Albat_Stellarum_ar', 'albategni_stars'),
               ('Albu_Intro_ar', 'albumasar_intro')],
    'german_enhg': [('F205', 'gart_der_gesundheit'), ('F120', 'ulmer_wundarznei'), ('F073', 'brunschwig_cirurgia'),
                    ('F116', 'iatromath_hausbuch'), ('F001', 'megenberg_buch_der_natur')],
    'german_mhg': [('M541H', 'rem_M541H'), ('M121Y', 'rem_M121Y'), ('M545', 'rem_M545'), ('M205P', 'rem_M205P'),
                   ('M008', 'rem_M008')],
    'italian': [('cennini_libro_arte', 'cennini_arte'), ('ficino_consiglio', 'ficino_pestilenza'),
                ('ricette_cucina', 'ricette_cucina'), ('alberti_pittura', 'alberti_pittura')],
    'occitan': [('Français_1049', 'cometa_Français_1049'), ('BmT-2884', 'cometa_BmT-2884'),
                ('Français_25425', 'cometa_Français_25425'), ('Français_13509', 'cometa_Français_13509'),
                ('Additional_10323', 'cometa_Additional_10323')],
    'hebrew': [('he0', 'he_mishneh_torah_new_month'), ('he1', 'he_sefer_hachinukh'),
               ('he2', 'he_shaarei_teshuvah'), ('he4', 'he_tur_orach_chaim'), ('he5', 'he_sefer_haikkarim')],
}
PANELS['latin_reduced'] = PANELS['latin']
CORPUS_DIR = {'latin': 'latin_alc', 'german_enhg': 'german_ref', 'german_mhg': 'german_rem',
              'italian': 'italian_wikisource', 'occitan': 'occitan_cometa'}


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def viandier_words():
    raw = VIANDIER.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == VIANDIER_SHA, 'Viandier source changed'
    text = raw.decode('utf-8')
    start = text.index('*** START OF THE PROJECT GUTENBERG EBOOK')
    start = text.index('\n', start) + 1
    end = text.index('NOTES SUR LA VERSION ELECTRONIQUE')
    body = text[start:end]
    body = body.replace('Produced by Laurent Vogel and the Online Distributed', '', 1)  # producer credit, 5 lines
    body = re.sub(r'Proofreading Team at https://www\.pgdp\.net \(This file was\s+produced from images generously '
                  r'made available by the\s+Bibliothèque nationale de France \(BnF/Gallica\) at\s+http://gallica\.bnf\.fr\)',
                  ' ', body, count=1)
    body = re.sub(r'\(Page \d+\)', ' ', body)
    N = _load('corpora_normalize', 'research/corpora/normalize.py')
    t = N.Text()
    t.add_runs(body)
    return t.words, t.excluded


def alc_arabic(member):
    S = _load('m1_sources', 'research/multilingual/sources.py')
    with zipfile.ZipFile(ALC) as z:
        root = ET.fromstring(z.read('alcorpus_0.4.0/' + member + '.xml'))
    parts = [S.paragraph(x) for x in root.find('.//{*}body').iterfind('.//{*}p')]
    words, _ = S.native(parts, False)
    return words


def hebrew(i):
    S = _load('m1_sources', 'research/multilingual/sources.py')
    a = json.loads((ROOT / f'research/multilingual/sources/book{i}.json').read_text())
    v, = a['versions']
    words, _ = S.native(list(S.flatten(v['text'])), True)
    return words


def load():
    """{language: [dict(id, group, words)]}, deterministic."""
    out = {}
    bfm = json.loads(gzip.decompress((ROOT / 'research/old_french/analysis/corpus_words.json.gz').read_bytes()))
    corp = {}
    for lang, works in PANELS.items():
        rows = []
        for wid, group in works:
            if lang == 'french':
                if wid == 'viandier':
                    words = viandier_words()[0]
                else:
                    words = bfm[wid]
            elif lang == 'arabic':
                words = alc_arabic(wid)
            elif lang == 'hebrew':
                words = hebrew(int(wid[2:]))
            else:
                d = CORPUS_DIR['latin' if lang == 'latin_reduced' else lang]
                if d not in corp:
                    corp[d] = json.loads(gzip.decompress((ROOT / 'research/corpora' / d / 'words.json.gz').read_bytes()))
                words = corp[d][wid]
                if lang == 'latin_reduced':
                    words = [r for r in (''.join(c for c in w if c not in REDUCED) for w in words) if r]
            rows.append(dict(id=wid, group=group, words=list(words)))
        out[lang] = rows
    return out


def digest(words):
    return hashlib.sha256(json.dumps(words, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def audit(panels=None):
    panels = panels or load()
    res = {}
    for lang, rows in panels.items():
        alpha = sorted({c for r in rows for w in r['words'] for c in w})
        res[lang] = dict(alphabet=''.join(alpha), alphabet_size=len(alpha),
                         works=[dict(id=r['id'], group=r['group'], words=len(r['words']),
                                     letters=sum(map(len, r['words'])), sha256=digest(r['words'])) for r in rows])
    _, excl = viandier_words()
    return dict(author="Flo's Lobster", viandier_sha256=VIANDIER_SHA, viandier_excluded_runs=excl,
                sources_sha256={p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in (
                    'research/old_french/analysis/corpus_words.json.gz', 'research/multilingual/sources/alc.zip',
                    'research/corpora/latin_alc/words.json.gz', 'research/corpora/german_ref/words.json.gz',
                    'research/corpora/german_rem/words.json.gz', 'research/corpora/italian_wikisource/words.json.gz',
                    'research/corpora/occitan_cometa/words.json.gz', 'research/corpora/normalize.py',
                    'research/multilingual/sources.py')}, panels=res)


if __name__ == '__main__':
    sys.dont_write_bytecode = True
    if '--audit' in sys.argv:
        print(json.dumps(audit(), ensure_ascii=False, sort_keys=True, indent=1))
