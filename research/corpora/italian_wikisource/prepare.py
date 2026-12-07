#!/usr/bin/env python3
"""Turn the cached Italian Wikisource API responses into words.json.gz + audit.json.

  uv run python -I -B research/corpora/italian_wikisource/prepare.py --cache DIR [--dump DIR]

Reads only manifest.json and the cache written by fetch.py (every file is checked against the
SHA256 in the manifest). Each page's parsed HTML is reduced to the edited text body: navigation
header/footer, quality banners, tables of contents, page-number markers, footnote markers and
reference lists, hidden elements, headings (modern editorial section titles), tables, verse inserted
in the prose (<poem>), and elements marked as another language (lang="la" etc.) are removed; when the page transcludes scan pages, only
the transcluded text (div.prp-pages-output) is read. Words hyphenated across a <br> line break are
joined. Root pages (title page + table of contents) and the editorial subpages listed in
fetch.WORKS are left out. Pages are read in the order of the work's own tables of contents
(depth first from the root page). Text goes through normalize.Text.add_runs and out through
normalize.write. Flo's Lobster"""
import argparse
import hashlib
import html
import json
import re
import sys
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]  # -I drops the script directory; normalize.py is one level up
import normalize as N  # noqa: E402
from fetch import WORKS  # noqa: E402

# An element is dropped with its whole subtree when it has one of these classes ...
SKIP_CLASSES = {
    'ws-noexport', 'noprint', 'numeropagina', 'metadata', 'reference', 'references', 'mw-references-wrap',
    'mw-editsection', 'tl-testo', 'toc', 'barraCapitolo', 'quality-msg', 'mw-cite-backlink', 'noexport',
    'ws-summary', 'interProject', 'searchbox', 'ricerca-container', 'mw-collapsible',
}
# ... or is one of these tags (headings are the editions' section titles; sup = footnote markers).
SKIP_TAGS = {'style', 'script', 'sup', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'table', 'math', 'figure', 'caption'}
VOID = {'br', 'hr', 'img', 'input', 'link', 'meta', 'wbr', 'col', 'area', 'base', 'source', 'track', 'embed', 'param'}
# drop capitals are separate <div>s but belong to the first word
INLINE_CLASSES = {'dropinitial', 'capolettera', 'dropcap'}
BLOCK = {'p', 'div', 'li', 'dd', 'dt', 'blockquote', 'center', 'pre', 'tr', 'td', 'th', 'section', 'ol', 'ul', 'dl'}
BR = '\u2028'  # marker for a line break inside a block
SCAN = '\x00(\\d+)\x00'  # marker for the start of a transcluded scan page (shown only in --dump)
NUMLINE = r'(?:(?:CAPITOLO|[Cc]apitolo|[Cc]ap\.)[ \t\xa0]+)?[IVXLCDM]+[ \t\xa0]*[.:]?'
L = r'[^\W\d_]'  # one letter
HYPH = '(' + L + ')[-\u2010][ \t]*' + BR + r'\s*(' + L + ')'
INWORD = '(?<=' + L + r')[\[(\u27e8]+(' + L + r'+)[\])\u27e9]+|[\[(\u27e8]+(' + L + r'+)[\])\u27e9]+(?=' + L + ')'


class Extract(HTMLParser):
    def __init__(self, prp_only, skip_scan=(), drop_verse=False, drop_lines=()):
        super().__init__(convert_charrefs=True)
        self.prp_only, self.skip_scan, self.drop_verse, self.drop_lines = prp_only, set(skip_scan), drop_verse, drop_lines
        self.stack, self.out, self.skip_depth, self.prp_depth, self.scan, self.removed = [], [], 0, 0, None, {}

    def _why(self, tag, a):
        cls = set((a.get('class') or '').split())
        if 'numeropagina' in cls and (a.get('data-pagenum') or '').isdigit():
            self.scan = int(a['data-pagenum'])  # scan page whose transcluded text follows this marker
            self.out.append(f'\x00{self.scan}\x00')  # kept for --dump only, removed before tokenising
        style = (a.get('style') or '').replace(' ', '').lower()
        lang = (a.get('lang') or '').lower()
        if tag in SKIP_TAGS:
            return tag
        if cls & SKIP_CLASSES:
            return 'class:' + sorted(cls & SKIP_CLASSES)[0]
        if self.drop_verse and 'poem' in cls:
            return 'verse'
        if 'display:none' in style or 'visibility:hidden' in style:
            return 'hidden'
        if a.get('id') in ('dati', 'toc', 'box_intestazione'):
            return 'id:' + a['id']
        if lang and not lang.startswith('it'):
            return 'lang:' + lang
        return None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in VOID:
            if tag == 'br':
                self.out.append(BR)
            return
        why = None if self.skip_depth else self._why(tag, a)
        prp = 'prp-pages-output' in (a.get('class') or '').split()
        skipping = bool(why) or self.skip_depth > 0
        block = tag in BLOCK and not set((a.get('class') or '').split()) & INLINE_CLASSES
        self.stack.append((tag, skipping, prp, block))
        if why:
            self.removed[why] = self.removed.get(why, 0) + 1
        self.skip_depth += skipping
        self.prp_depth += prp
        if block:
            self.out.append('\n')

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, -1, -1):  # tolerate unclosed inner tags
            if self.stack[i][0] == tag:
                block = self.stack[i][3]
                for _, skipping, prp, _ in self.stack[i:]:
                    self.skip_depth -= skipping
                    self.prp_depth -= prp
                del self.stack[i:]
                if block:
                    self.out.append('\n')
                break

    def handle_data(self, data):
        if self.skip_depth or (self.prp_only and not self.prp_depth):
            return
        if self.scan in self.skip_scan:
            self.removed['scan_page'] = self.removed.get('scan_page', 0) + 1
            return
        self.out.append(data)

    def text(self):
        """(text for tokenising, the same text with scan-page markers for --dump)"""
        s = ''.join(self.out).replace('\xad', '')
        # a word hyphenated at a line break: join (hyphen, optional spaces, <br>, optional spaces)
        n = len(re.findall(HYPH, s))
        s = re.sub(HYPH, r'\1\2', s)
        # editorial brackets/parentheses inside a word (expanded abbreviation, restored letters), e.g.
        # i[n]tenda, [Gran]de, maravigli(a): keep the letters, drop the brackets, so the word stays whole
        m = len(re.findall(INWORD, s))
        s = re.sub(INWORD, lambda g: g.group(1) or g.group(2), s)
        self.removed.update({k: v for k, v in (('hyphen_joined', n), ('inword_brackets_dropped', m)) if v})
        s = s.replace(BR, '\n')
        # Lines that are edition headings: only a chapter number ('XII.', 'Capitolo IV'), only an editorial
        # supplement in angle brackets ('<Dedica>'), or short and without any lower-case letter ('ELEMENTI').
        out = []
        for line in s.split('\n'):
            bare = re.sub(SCAN, '', line).strip(' \t\xa0')
            kind = ('latin_lines' if any(re.search(x, bare) for x in self.drop_lines) else
                    'numeral_heading_lines' if re.fullmatch(NUMLINE, bare) else
                    'editorial_bracket_lines' if re.fullmatch('\u27e8[^\u27e9]*\u27e9[.:]?', bare) else
                    'uppercase_heading_lines' if re.search('[^\\W\\d_]', bare) and bare == bare.upper()
                    and len(bare.split()) <= 12 else None)
            if kind:
                self.removed[kind] = self.removed.get(kind, 0) + 1
                line = ''.join(f'\x00{x}\x00' for x in re.findall(SCAN, line))  # keep page markers only
            out.append(line)
        s = '\n'.join(out)
        return re.sub(SCAN, '', s), re.sub(SCAN, r'[[scan \1]]', s)


def page_text(h, cfg):
    p = Extract('prp-pages-output' in h, cfg.get('skip_scan', ()), True, cfg.get('latin_lines', ()))
    p.feed(h)
    p.close()
    text, dump = p.text()
    return text, dump, p.removed


def links(h, root):
    """Subpage titles of `root` linked from h, in order of first occurrence."""
    out = []
    for href in re.findall(r'<a href="/wiki/([^"#?]+)"', h):
        t = urllib.parse.unquote(html.unescape(href)).replace('_', ' ')
        if t.startswith(root + '/') and t not in out:
            out.append(t)
    return out


def reading_order(root, htmls):
    """Depth first over the tables of contents from the root; a page is followed only from the root
    or from its parent page. Pages reached by no table of contents come last, sorted by title."""
    seen, order = set(), []

    def visit(t):
        if t in seen or t not in htmls:
            return
        seen.add(t)
        order.append(t)
        for c in links(htmls[t], root):
            if t == root or c.startswith(t + '/'):
                visit(c)
    visit(root)
    return order + sorted(t for t in htmls if t not in seen)


def dati(h):
    m = re.search(r'<div id="dati"([^>]*)>', h)
    return {k: html.unescape(v) for k, v in re.findall(r'data-([a-z]+)="([^"]*)"', m.group(1))} if m else {}


def wikitext(raw):
    return json.loads(raw)['query']['pages'][0]['revisions'][0]['slots']['main']['content']


def clean(v):
    v = re.sub(r'<br\s*/?>', '; ', v)
    v = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', v)
    v = re.sub(r'\[https?://\S+ ([^\]]*)\]', r'\1', v)
    v = re.sub(r"'{2,}|\{\{[^}]*\}\}|<[^>]+>", '', v)
    return re.sub(r'\s+', ' ', html.unescape(v)).strip(' ;')


def template_fields(txt, keys):
    """Named template parameters in wikitext; a value runs up to the next line starting with '|' or '}}'."""
    f = {}
    for k in keys:
        m = re.search(r'\n\s*\|\s*' + re.escape(k) + r'\s*=(.*?)(?=\n\s*\||\n\s*\}\})', txt, re.S)
        if m and clean(m.group(1)):
            f[k] = clean(m.group(1))
    return f


INDEX_KEYS = ('Autore', 'Titolo', 'Sottotitolo', 'Curatore', 'Traduttore', 'Editore', 'Città', 'Anno', 'Volume')
TALK_KEYS = ('Edizione', 'Fonte')


def load(cache, entry):
    raw = (cache / entry['file']).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == entry['sha256'], entry['file']
    return raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', type=Path, required=True)
    ap.add_argument('--outdir', type=Path, default=HERE)
    ap.add_argument('--dump', type=Path, help='optional: write the extracted plain text per work here (outside the repo)')
    ap.add_argument('--test', nargs='+', help='development only: process these works, write nothing to outdir')
    args = ap.parse_args()
    cache = args.cache.expanduser().resolve()
    manifest = json.loads((HERE / 'manifest.json').read_text())
    texts = {}
    for wid in sorted(args.test or WORKS):
        w, cfg = manifest['works'][wid], WORKS[wid]
        assert all('file' in p for p in w['pages']), f'{wid}: not fully downloaded, run fetch.py'
        root = w['root']
        htmls = {p['title']: json.loads(load(cache, p))['parse']['text'] for p in w['pages']}
        meta_d = dati(htmls[root])
        subs = [t for t in htmls if t != root]
        skipped = sorted(t for t in subs if any(re.search(x, t[len(root) + 1:]) for x in cfg.get('skip', [])))
        text_pages = set(t for t in subs if t not in skipped) if subs else {root}
        order = [t for t in reading_order(root, htmls) if t in text_pages]
        T, removed, chunks = N.Text(), {}, []
        for t in order:
            s, d, rm = page_text(htmls[t], cfg)
            for k, v in rm.items():
                removed[k] = removed.get(k, 0) + v
            T.add_runs(s)
            chunks.append(d)
        if args.dump:
            args.dump.mkdir(parents=True, exist_ok=True)
            (args.dump / f'{wid}.txt').write_text('\n'.join(f'=== {t}\n{c}' for t, c in zip(order, chunks)))
        ed = {}
        for key, keys, label in (('index', INDEX_KEYS, 'scan_index_page'), ('talk', TALK_KEYS, 'talk_page_infotesto')):
            if (w.get(key) or {}).get('file'):
                f = template_fields(wikitext(load(cache, w[key])), keys)
                if f:
                    ed[label] = dict(f, page=w[key]['title'], revid=w[key]['revid'])
        revs = [p['revid'] for p in w['pages'] if p['title'] in text_pages]
        meta = dict(
            author=(meta_d.get('nomeecognomedellautore') or ed.get('scan_index_page', {}).get('Autore')
                    or 'unknown'),
            title=clean(urllib.parse.unquote(meta_d.get('titolo') or root).replace('_', ' ')),
            date=cfg.get('date') or meta_d.get('annodipubblicazione') or 'unknown',
            translator=meta_d.get('nomeecognomedeltraduttore') or None,
            form=cfg['form'], genre=cfg['genre'],
            wikisource_subject=meta_d.get('argomento') or None,
            source_edition=ed or 'not stated',
            root_page=root, url='https://it.wikisource.org/wiki/' + urllib.parse.quote(root.replace(' ', '_')),
            pages=len(order), revids=revs,
            revids_sha256=hashlib.sha256(json.dumps(revs).encode()).hexdigest(),
            transcluded_scan_pages=len(w.get('transcluded_pagina') or {}),
            skipped_subpages=[t[len(root) + 1:] for t in skipped],
            removed_elements=dict(sorted(removed.items())),
        )
        texts[wid] = (T, wid, meta)
        print(f'{wid}: {len(T.words)} words, {T.excluded} excluded, {len(order)} pages', flush=True)
        if args.test:
            print('   removed:', meta['removed_elements'], '| unsupported:', dict(T.bad_chars.most_common(8)),
                  '| skipped:', meta['skipped_subpages'], '| edition:', meta['source_edition'], '| date:', meta['date'])
    if args.test:
        return
    audit = N.write(args.outdir, texts, source=dict(
        site='https://it.wikisource.org', api='https://it.wikisource.org/w/api.php',
        licence=manifest.get('licence'), manifest='manifest.json', documentation='SOURCE.md'))
    print('total', audit['tokens'], 'excluded', audit['excluded_unsupported_words'])


if __name__ == '__main__':
    main()
