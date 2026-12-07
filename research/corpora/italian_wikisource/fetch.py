#!/usr/bin/env python3
"""Fetch medieval Italian prose (c. 1300-1500) from Italian Wikisource via the MediaWiki API.

Raw API responses are saved, byte for byte, in a cache directory OUTSIDE the repository; the
committed manifest.json pins every page by revision id and records title, retrieval date (UTC) and
the SHA256 of the saved response. prepare.py reads only the cache and the manifest.

  # first run: enumerate subpages, pin current revision ids, download
  uv run python -I -B research/corpora/italian_wikisource/fetch.py --cache DIR --pin
  # reproduce: download exactly the pinned revisions (action=parse&oldid=...)
  uv run python -I -B research/corpora/italian_wikisource/fetch.py --cache DIR

Only https://it.wikisource.org/w/api.php is contacted, with a generic User-Agent, at least
2 s between requests, maxlag=5, and exponential backoff on HTTP errors, API errors or empty
responses. Downloaded content is treated as data: it is saved and parsed, never executed.
Flo's Lobster"""
import argparse
import datetime as D
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = 'https://it.wikisource.org/w/api.php'
UA = 'corpus-fetch/0.1 (research script)'
HERE = Path(__file__).resolve().parent
MANIFEST = HERE / 'manifest.json'
PAGINA_NS = 108  # 'Pagina:' namespace on it.wikisource (proofread scan pages transcluded into ns0)

# id -> root page on it.wikisource, plus our own classification (form, genre) and the editorial
# subpages/scan pages that prepare.py leaves out. fetch.py downloads ALL subpages of each root (so the
# cache also holds the editorial apparatus); exclusion happens only in prepare.py. Verse inserted in
# the prose (<poem> blocks: canzoni in the Convivio, Latin verse quoted by Passavanti, ...) is always
# dropped by prepare.py, since this is a prose corpus.
#   skip:        regexes matched against the subpage title (after 'Root/') - modern editorial matter
#   skip_scan:   scan pages (djvu/pdf page numbers) whose transcluded text is dropped (e.g. title page)
#   latin_lines: regexes for whole lines in Latin that the page does not mark with lang= (rubrics, titles)
#   date:        overrides the Wikisource date only where Wikisource gives the edition year instead
#                of a composition date; the value then says where it comes from
ED = r'^(Indice|Nota|Prefazione|Avvertimento|Errata corrige|Frontespizio|Al lettore|Al discreto lettore)$'
WORKS = {
    'decameron': dict(root='Decameron', form='prose', genre='novelle',
                      skip=[ED, r'^Indice dei nomi']),
    'trecentonovelle': dict(root='Il Trecentonovelle', form='prose', genre='novelle'),
    'masuccio_novellino': dict(root='Il Novellino', form='prose', genre='novelle', skip=[ED, r'^Introduzione$']),
    'convivio': dict(root='Convivio', form='prose', genre='philosophical treatise'),
    'compagni_cronica': dict(root="Cronica delle cose occorrenti ne' tempi suoi", form='prose', genre='chronicle',
                             skip=[ED, r'^Intorno alla Cronaca']),
    'anonimo_romano_cronica': dict(root='Cronica', form='prose', genre='chronicle'),
    'milione': dict(root='Milione', form='prose', genre='travel / geography'),
    'frescobaldi_viaggio': dict(root='Viaggio in Terrasanta (Frescobaldi)', form='prose', genre='travel (pilgrimage)'),
    'sanseverino_meraviglie': dict(root='Libro piccolo di meraviglie', form='prose', genre='travel (pilgrimage)'),
    'passavanti_specchio': dict(root='Specchio di vera penitenza', form='prose', genre='devotional / didactic',
                                skip=[ED, r'^Elogio di', r'^Elenco delle']),
    'fioretti': dict(root='I fioretti di Sancto Francesco', form='prose', genre='devotional / hagiography', skip=[ED]),
    'fiore_di_virtu': dict(root='Fiore di virtù', form='prose', genre='didactic / moral', skip=[ED]),
    'cennini_libro_arte': dict(root="Il libro dell'arte", form='prose', genre='technical (painting, recipes)',
                               skip=[ED, r'^Dedica$', r'^Tavola delle voci'],
                               latin_lines=[r'^Finito libro referamus', r'^A dì \d+ di luglio ex stincarum'],
                               date='unknown (Wikisource gives 1859, the year of the printed edition; the '
                                    'Latin explicit of the transcribed manuscript is dated 1437)'),
    'ricette_cucina': dict(root="LVII Ricette d'un libro di cucina", form='prose', genre='culinary (recipes)',
                           skip_scan=[5, 9, 10, 35],  # title page, editor's preface (2 pp.), printer's colophon
                           date="unknown (not stated; edition subtitle: 'del buon secolo della lingua', Bologna 1890)"),
    'ficino_consiglio': dict(root='Consiglio contro la pestilenza', form='prose', genre='medical'),
    'alberti_pittura': dict(root='Della pittura (Alberti)', form='prose', genre='technical (painting, geometry)'),
    'alberti_elementi': dict(root='Elementi di pittura', form='prose', genre='technical (geometry for painters)'),
    'alberti_ludi': dict(root='Ludi rerum mathematicarum', form='prose', genre='mathematics / surveying',
                         latin_lines=[r'^Leonis Bap\. Alb\. ad Illustrissimum']),
    'alberti_grammatica': dict(root='Grammatica della lingua toscana', form='prose', genre='grammar',
                               skip_scan=[180]),  # caption of the edition's facsimile plates
    'alberti_famiglia': dict(root='I libri della famiglia', form='prose', genre='didactic dialogue (household, economy)',
                             latin_lines=[r'^Liber \w+ (de )?Famili[ae]:', r'^et minorum erga maiores']),
    'lunularum_quadratura': dict(root='De lunularum quadratura', form='prose', genre='mathematics',
                                 latin_lines=[r'^Omnium duorum circulorum est proportio']),
}


class Api:
    def __init__(self, pause=2.0):
        self.base = self.pause = pause  # pause grows after HTTP 429 and decays back to the base
        self.last, self.calls = 0.0, 0

    def get(self, **params):
        """Return (raw bytes, parsed JSON). Retries with backoff; never returns an error/empty body."""
        params.update(format='json', formatversion=2, maxlag=5)
        url = API + '?' + urllib.parse.urlencode(sorted(params.items()))
        wait = 10
        for attempt in range(10):
            time.sleep(max(0.0, self.pause - (time.monotonic() - self.last)))
            self.last = time.monotonic()
            try:
                req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Encoding': 'identity'})
                with urllib.request.urlopen(req, timeout=120) as r:
                    raw = r.read()
                if not raw.strip():
                    raise ValueError('empty response')
                d = json.loads(raw)
                if 'error' in d:
                    code = d['error'].get('code')
                    if code in ('missingtitle', 'nosuchrevid', 'invalidtitle'):
                        return raw, d  # permanent: caller decides
                    raise ValueError('API error ' + str(code))
                self.calls += 1
                self.pause = max(self.base, self.pause * 0.97)
                return raw, d
            except (urllib.error.URLError, ValueError, TimeoutError, ConnectionError) as e:
                ra = getattr(e, 'headers', None) and e.headers.get('Retry-After')
                delay = max(wait, int(ra) if ra and str(ra).isdigit() else 0)
                if getattr(e, 'code', None) == 429:
                    self.pause = min(self.pause * 1.5, 15.0)
                print(f'  retry {attempt + 1} in {delay}s (Retry-After={ra}, pause now {self.pause:.1f}s): {e}',
                      file=sys.stderr, flush=True)
                time.sleep(delay)
                wait = min(wait * 2, 300)
        raise SystemExit('giving up on ' + url)


def now():
    return D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def subpages(api, root):
    out, cont = [], {}
    while True:
        _, d = api.get(action='query', list='allpages', apprefix=root + '/', apnamespace=0,
                       apfilterredir='nonredirects', aplimit=500, **cont)
        out += [p['title'] for p in d['query']['allpages']]
        if 'continue' not in d:
            return out
        cont = {k: v for k, v in d['continue'].items() if k != 'continue'}


def current_revids(api, titles):
    """{title: revid} for existing titles (following no redirects)."""
    out = {}
    for i in range(0, len(titles), 50):
        _, d = api.get(action='query', prop='revisions', rvprop='ids', titles='|'.join(titles[i:i + 50]))
        for p in d['query']['pages']:
            if 'revisions' in p:
                out[p['title']] = p['revisions'][0]['revid']
    return out


def licence(api, manifest):
    """Record the site licence as Wikisource states it: siteinfo rightsinfo and the page footer message."""
    _, si = api.get(action='query', meta='siteinfo|allmessages', siprop='rightsinfo|general',
                    ammessages='wikimedia-copyright-footer', amlang='it')
    manifest['licence'] = dict(rightsinfo=si['query']['rightsinfo'],
                               footer_message_it=si['query']['allmessages'][0].get('content'),
                               mediawiki=si['query']['general'].get('generator'), retrieved=now())


def pin(api, manifest, works):
    """Enumerate each work's pages and pin their current revision ids."""
    for wid in works:
        w = WORKS[wid]
        _, d = api.get(action='query', titles=w['root'], redirects=1, prop='revisions', rvprop='ids')
        root = d['query']['pages'][0]['title']
        titles = [root] + subpages(api, root)
        talk = 'Discussione:' + root  # 'Infotesto' on the talk page names the edition for non-scan texts
        rev = current_revids(api, titles + [talk])
        manifest['works'][wid] = dict(root=root, pages=[dict(title=t, revid=rev[t]) for t in titles if t in rev],
                                      talk=dict(title=talk, revid=rev[talk]) if talk in rev else None)
        print(f'{wid}: {len(titles)} pages pinned', flush=True)


def download(api, cache, manifest, sel):
    for wid in sel:
        w = manifest['works'][wid]
        wd = cache / wid
        wd.mkdir(parents=True, exist_ok=True)
        pagina = set()
        for n, p in enumerate(w['pages']):
            f = wd / f"{p['revid']}.json"
            if f.exists() and 'sha256' not in p:  # saved by an interrupted run: keep it if it is the pinned revision
                d = json.loads(f.read_bytes())
                if d.get('parse', {}).get('revid') == p['revid']:
                    p.update(sha256=sha256(f.read_bytes()), file=f'{wid}/{f.name}', retrieved=D.datetime.fromtimestamp(
                        f.stat().st_mtime, D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
            if not (f.exists() and p.get('sha256') == sha256(f.read_bytes())):
                raw, d = api.get(action='parse', oldid=p['revid'], prop='text|revid|templates', disablelimitreport=1)
                if 'error' in d:
                    raise SystemExit(f"{p['title']} rev {p['revid']}: {d['error']}")
                assert d['parse']['revid'] == p['revid'] and d['parse']['title'] == p['title'], p
                f.write_bytes(raw)
                p.update(sha256=sha256(raw), retrieved=now(), file=f'{wid}/{f.name}')
                if n % 25 == 24:
                    save(manifest)
                    print(f'  {wid}: {n + 1}/{len(w["pages"])}', flush=True)
            d = json.loads(f.read_bytes())
            pagina |= {t['title'] for t in d['parse'].get('templates', []) if t['ns'] == PAGINA_NS and t.get('exists')}
        # Record the revisions of the transcluded scan pages as rendered at retrieval time (see SOURCE.md).
        if 'transcluded_pagina' not in w or set(w['transcluded_pagina']) != pagina:
            w['transcluded_pagina'] = dict(sorted(current_revids(api, sorted(pagina)).items()))
            w['transcluded_pagina_recorded'] = now()
        # Index page of the scanned edition and the talk page ('Infotesto': edition, source) - wikitext only.
        root = next(p for p in w['pages'] if p['title'] == w['root'])
        text = json.loads((wd / f"{root['revid']}.json").read_bytes())['parse']['text']
        m = re.search(r'data-urldellaversionecartaceaafronte="([^"]+)"', text)
        idx = m and html.unescape(m.group(1)).replace('_', ' ')  # titles as the API normalises them
        if idx and idx.startswith('Indice:'):
            if (w.get('index') or {}).get('title') != idx:
                w['index'] = dict(title=idx, revid=current_revids(api, [idx]).get(idx))
            wikitext(api, wd, wid, w['index'], 'index.json')
        if w.get('talk'):
            wikitext(api, wd, wid, w['talk'], 'talk.json')
        save(manifest)
        print(f"{wid}: {len(w['pages'])} pages, {len(pagina)} transcluded scan pages", flush=True)


def wikitext(api, wd, wid, entry, name):
    """Download the wikitext of one pinned revision (entry: dict with title, revid) unless cached."""
    f = wd / name
    if entry.get('revid') and not (f.exists() and entry.get('sha256') == sha256(f.read_bytes())):
        raw, _ = api.get(action='query', prop='revisions', revids=entry['revid'], rvprop='ids|content', rvslots='main')
        f.write_bytes(raw)
        entry.update(sha256=sha256(raw), retrieved=now(), file=f'{wid}/{name}')


def save(manifest):
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1, sort_keys=True) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', type=Path, required=True, help='raw response directory outside the repository')
    ap.add_argument('--pin', action='store_true', help='enumerate pages and pin current revision ids')
    ap.add_argument('works', nargs='*', help='subset of work ids (default: all)')
    args = ap.parse_args()
    cache = args.cache.expanduser().resolve()
    repo = HERE.parents[2]
    assert repo != cache and repo not in cache.parents, 'cache must be outside the repository'
    cache.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else dict(api=API, user_agent=UA, works={})
    api = Api()
    sel = args.works or sorted(WORKS)
    licence(api, manifest)
    if args.pin:
        pin(api, manifest, sel)
        save(manifest)
    missing = [w for w in sel if w not in manifest['works']]
    assert not missing, f'not pinned yet (run with --pin): {missing}'
    download(api, cache, manifest, sel)
    save(manifest)


if __name__ == '__main__':
    main()
