# Italian Wikisource comparison corpus (Trecento/Quattrocento prose)

Medieval Italian prose, mostly composed c. 1300–1500, taken from Italian Wikisource
(https://it.wikisource.org). One text per work; group = text id, so all chapters of a work stay
in one cross-validation fold. Output: `words.json.gz` and `audit.json` written with the shared
`../normalize.py` (`Text`, `normal`, `write`, unchanged).

## What was fetched, when, how

- Source: Italian Wikisource, MediaWiki API only (`https://it.wikisource.org/w/api.php`).
- Retrieved: 2026-12-06T22:16:08Z to 2026-12-07T08:58:45Z (UTC; per-page timestamps in `manifest.json`). 21 works, 1124 pages (root pages and editorial subpages included in the cache).
- `fetch.py` enumerates each work's subpages (`list=allpages`, `apprefix=<root>/`, redirects
  excluded), pins the current revision id of every page, and saves the raw
  `action=parse&oldid=<revid>&prop=text|revid|templates` response of each page in a cache
  directory outside the repository. It also saves the wikitext of the work's scan index page
  (`Indice:…`, edition data) and of its talk page (`Discussione:…`, the `Infotesto` box naming the
  edition and digital source), each pinned by revision id. Generic User-Agent
  `corpus-fetch/0.1 (research script)`, at least 2 s between requests (raised automatically after
  HTTP 429), `maxlag=5`, retries with backoff. The server rate-limited the run repeatedly
  (HTTP 429 with Retry-After of up to about 30 s); the full fetch ran for about 10.5 hours.
- `manifest.json` (committed) records for every page: title, revision id, retrieval time, SHA256 of
  the saved response, cache file name; for each work also the revision ids of all transcluded scan
  pages (`Pagina:` namespace) as current at retrieval time.
- `prepare.py` reads only `manifest.json` and the cache (every file is checked against its SHA256)
  and writes `words.json.gz` and `audit.json`.

Rerun (from the repository root; the cache path is an example):

```
uv run python -I -B research/corpora/italian_wikisource/fetch.py --cache /path/outside/repo/raw/italian_wikisource
uv run python -I -B research/corpora/italian_wikisource/prepare.py --cache /path/outside/repo/raw/italian_wikisource
```

Without `--pin`, `fetch.py` downloads exactly the revision ids pinned in `manifest.json`;
`--pin` re-enumerates the subpages and pins the then-current revisions (this changes the corpus).

## Licence

Wikisource's site licence, as returned by the API (`meta=siteinfo&siprop=rightsinfo`, retrieved
2026-12-07):

> "Creative Commons Attribution-Share Alike 4.0" — https://creativecommons.org/licenses/by-sa/4.0/deed.it

Page footer message (`MediaWiki:Wikimedia-copyright-footer`, Italian, same retrieval):

> "Il testo è disponibile secondo la licenza Creative Commons Attribuzione-Condividi allo stesso
> modo; possono applicarsi condizioni ulteriori. Vedi le condizioni d'uso per i dettagli."
> (licence link: https://creativecommons.org/licenses/by-sa/4.0/deed.it ; terms of use:
> https://foundation.wikimedia.org/wiki/Special:MyLanguage/Policy:Terms_of_Use/it)

Both are stored in `manifest.json` (`licence`) and `audit.json` (`source.licence`).

The medieval works themselves are in the public domain; the Wikisource transcriptions (and this
derived word list) fall under CC BY-SA 4.0. Note: the Dublin Core metadata block embedded in each
text page still lists `CC BY-SA 3.0` and `GFDL` (an older template); the site licence above is
the current one.

Attribution when reusing `words.json.gz`/`audit.json`:

- Credit: "Italian Wikisource contributors", with a link to https://it.wikisource.org and to the
  work's root page (URLs per work below and in `audit.json`, field `metadata.url`); page histories
  list the individual contributors.
- Licence: CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/ ; derivatives must be
  shared under the same licence.
- Changes: the texts were reduced to word lists: editorial apparatus removed (see below),
  lower-cased, diacritics removed, non-letters dropped, words with characters outside a–z
  excluded (`../normalize.py`).

## Works included

| id | author | title (Wikisource) | date (Wikisource) | genre | words | text pages | edition | proofread from scans |
|---|---|---|---|---|---:|---:|---|---|
| `alberti_elementi` | Leon Battista Alberti | [Elementi di pittura](https://it.wikisource.org/wiki/Elementi_di_pittura) | XV secolo | technical (geometry for painters) | 1,802 | 2 | Cecil Grayson, Laterza, Bari, 1973 | yes |
| `alberti_famiglia` | Leon Battista Alberti | [I libri della famiglia](https://it.wikisource.org/wiki/I_libri_della_famiglia) | XV secolo | didactic dialogue (household, economy) | 119,185 | 6 | Cecil Grayson, Laterza, Bari, 1960 | yes |
| `alberti_grammatica` | Leon Battista Alberti | [Grammatica della lingua toscana](https://it.wikisource.org/wiki/Grammatica_della_lingua_toscana) | 1440 | grammar | 4,037 | 1 | Cecil Grayson, Laterza, Bari, 1973 | yes |
| `alberti_ludi` | Leon Battista Alberti | [Ludi mathematici](https://it.wikisource.org/wiki/Ludi_rerum_mathematicarum) | 1448 | mathematics / surveying | 9,561 | 2 | Cecil Grayson, Laterza, Bari, 1973 | yes |
| `alberti_pittura` | Leon Battista Alberti | [Della pittura](https://it.wikisource.org/wiki/Della_pittura_%28Alberti%29) | 1435 | technical (painting, geometry) | 16,768 | 4 | Cecil Grayson, Laterza, Bari, 1973 | yes |
| `anonimo_romano_cronica` | Anonimo romano | [Cronica; [Vita di Cola di Rienzo]](https://it.wikisource.org/wiki/Cronica) | XIV secolo | chronicle | 61,499 | 28 | "Cronica" di Anonimo romano; A cura di Giuseppe Porta; Milano, Adelphi, 1979 | no |
| `cennini_libro_arte` | Cennino Cennini | [Il libro dell'arte](https://it.wikisource.org/wiki/Il_libro_dell%27arte) | unknown* | technical (painting, recipes) | 38,653 | 189 | Gaetano Milanesi/Carlo Milanesi, Felice Le Monnier, Firenze, 1859 | yes |
| `compagni_cronica` | Dino Compagni | [Cronica delle cose occorrenti ne' tempi suoi](https://it.wikisource.org/wiki/Cronica_delle_cose_occorrenti_ne%27_tempi_suoi) | 1310 | chronicle | 35,028 | 4 | M. Guigoni, Milano, 1860 | yes |
| `convivio` | Dante Alighieri | [Il Convivio](https://it.wikisource.org/wiki/Convivio) | 1307 | philosophical treatise | 71,304 | 4 | Il Convivio; (ridotto a miglior lezione e commentato; da G. Busnelli e G. Vandelli.; Con introduzione di … | no |
| `decameron` | Giovanni Boccaccio | [Decameron](https://it.wikisource.org/wiki/Decameron) | XIV secolo | novelle | 267,222 | 132 | Aldo Francesco Massera, Laterza, Bari, 1927 | yes |
| `ficino_consiglio` | Marsilio Ficino | [Consiglio contro la pestilenza](https://it.wikisource.org/wiki/Consiglio_contro_la_pestilenza) | 1481 | medical | 9,549 | 1 | San Jacopo di Ripoli, Firenze, 1481 | yes |
| `fiore_di_virtu` | Anonimo | [Fiore di virtù](https://it.wikisource.org/wiki/Fiore_di_virt%C3%B9) | XIV secolo | didactic / moral | 27,967 | 40 | Agenore Gelli, Firenze, 1856 | yes |
| `fioretti` | Anonimo | [I fioretti di Sancto Francesco](https://it.wikisource.org/wiki/I_fioretti_di_Sancto_Francesco) | XIV secolo | devotional / hagiography | 55,004 | 60 | Giuseppe Lando Passerini, Società Editrice Toscana, San Casciano in Val di Pesa, 1926 | yes |
| `frescobaldi_viaggio` | Leonardo Frescobaldi | [Viaggio in Terrasanta](https://it.wikisource.org/wiki/Viaggio_in_Terrasanta_%28Frescobaldi%29) | 1385 | travel (pilgrimage) | 24,701 | 1 | Pellegrini scrittori: viaggiatori toscani del Trecento in Terrasanta, a cura di Antonio Lanza e Marcellina … | no |
| `lunularum_quadratura` | Anonimo | [De lunularum quadratura](https://it.wikisource.org/wiki/De_lunularum_quadratura) | XV secolo | mathematics | 481 | 1 | Opera inedita et pauca separatim impressa,; Collana "RACCOLTA DI OPERE INEDITE O RARE DI; OGNI SECOLO … | no |
| `masuccio_novellino` | Masuccio Salernitano | [Il Novellino](https://it.wikisource.org/wiki/Il_Novellino) | XV secolo | novelle | 133,830 | 61 | Luigi Settembrini, Antonio Morano, Napoli, 1874 | yes |
| `milione` | Marco Polo | [Milione](https://it.wikisource.org/wiki/Milione) | 1298 | travel / geography | 58,896 | 209 | "Il Milione" di Marco Polo, ed. a cura di Antonio Lanza; L'Unità - Editori Riuniti; Edizione fuori … | no |
| `passavanti_specchio` | Iacopo Passavanti | [Specchio di vera penitenza](https://it.wikisource.org/wiki/Specchio_di_vera_penitenza) | XIV secolo | devotional / didactic | 106,474 | 75 | Felice Le Monnier, Firenze, 1823 | yes |
| `ricette_cucina` | Anonimo | [LVII Ricette d'un libro di cucina](https://it.wikisource.org/wiki/LVII_Ricette_d%27un_libro_di_cucina) | unknown* | culinary (recipes) | 9,345 | 1 | Zanichelli, Bologna, 1890 | yes |
| `sanseverino_meraviglie` | Jacopo da Sanseverino | [Libro piccolo di meraviglie](https://it.wikisource.org/wiki/Libro_piccolo_di_meraviglie) | 1416 | travel (pilgrimage) | 13,720 | 43 | "LIBRO PICCOLO DI MERAVIGLIE di Jacopo da Sanseverino"; A cura di M. Guglielminetti, Milano 1985; … | no |
| `trecentonovelle` | Franco Sacchetti | [Il Trecentonovelle](https://it.wikisource.org/wiki/Il_Trecentonovelle) | 1399 | novelle | 186,320 | 224 | Il Trecentonovelle; a cura di Emilio Faccioli ; Nuova Universale Einaudi, 1970 | no |
| **total** | | | | | **1,251,346** | | | |

\* `cennini_libro_arte`: Wikisource gives 1859, the year of the printed edition; the Latin explicit
of the transcribed manuscript (dropped from the text) is dated 1437. `ricette_cucina`: no date
given; the 1890 edition's subtitle says only "del buon secolo della lingua". `alberti_pittura`:
Wikisource gives 1435 and names Alberti as translator (his own Italian version of *De pictura*).
`milione`: 1298 is the date of the original dictation (in French, according to the Nota of the
Laterza 1912 edition on Wikisource); the date of this Tuscan version is not stated.

Dates are those given on Wikisource (`AnnoDiPubblicazione` / `dc:date` of the root page), except
where Wikisource gives only the year of the printed edition (noted in the table). No date was
inferred. Editions: from the scan index page (`Indice:`) where the text is transcluded from scans,
otherwise from the talk page's `Infotesto` box; both are in `audit.json` (`metadata.source_edition`).

## Extraction (prepare.py)

Kept: the edited text body only. For scan-based pages only the transcluded text
(`div.prp-pages-output`) is read; otherwise the parser output. Removed:

- root pages (title page, table of contents) and the editorial subpages listed per work
  (prefaces, editors' notes, indexes, errata, dedications of the modern edition);
- navigation header/footer, quality banners, `ws-noexport`/`noprint` elements, tables of
  contents (`tl-testo`), hidden elements, `<style>`, tables (in the Decameron these hold the
  ballate, so that verse is gone too), figures;
- footnote markers (`<sup>`) and reference lists, page-number markers (`numeropagina`);
- headings (`h1`–`h6`) and lines that are only a chapter number, only an editorial supplement in
  ⟨ ⟩, or short and entirely upper case (edition headings such as `CAPITOLO IV.`, `NARRAZIONE.`);
- elements marked with a non-Italian `lang` attribute, and listed whole Latin lines (rubrics,
  explicits) where the page does not mark the language;
- verse inserted in the prose (`<poem>` blocks: the canzoni of the Convivio, Latin verse quoted by
  Passavanti and Masuccio, a few songs elsewhere); specific scan pages (title page, editor's
  preface and printer's colophon of `ricette_cucina`, the plate caption in `alberti_grammatica`)
  where they are transcluded into a text page.

Joined: words hyphenated across a `<br>` line break; letters inside a word that the edition puts
in brackets (`i[n]tenda`, `[Gran]de`, `maravigli(a)`), so expanded abbreviations and restored
letters do not split a word. Pages are read in the order of the work's own tables of contents.
Per-work counts of every removal are in `audit.json` (`metadata.removed_elements`).

## Exclusions and unsupported characters

6 of 1,251,352 alphabetic runs were excluded by `normalize.normal` (not purely a–z after
normalisation): `½` 4 (`alberti_ludi`, fractions), `ǝ` 1 and `и` 1 (`fioretti`, transcription errors).
No other work has exclusions.

## Limitations

- These are printed editions transcribed by volunteers, not manuscripts: the 1481 first edition
  for Ficino, otherwise editions of 1823–1990, several of them modern critical editions. Spelling ranges from diplomatic (Ficino 1481 print: `u` for `v`, abbreviations
  expanded in brackets) to normalised/modernised (most 19th–20th-century editions: accents,
  apostrophes, `i/j`, `u/v` regularised). Orthography therefore varies by edition, not only by
  date or region.
- Several texts are not proofread against scans (Convivio, Anonimo romano, Milione, Frescobaldi,
  Sanseverino, Trecentonovelle, De lunularum quadratura): they were imported from Liber Liber or
  Biblioteca Italiana and their talk pages name the edition, but Wikisource has not verified them.
- Reproducibility: the ns0 pages are pinned by revision id, but `action=parse&oldid=` renders the
  transcluded `Pagina:` scan pages in their current revision. `manifest.json` records those
  revisions as of retrieval; a later refetch can differ where scan pages were edited since.
- Dialect and register: the Anonimo romano Cronica is Romanesco; Masuccio's Novellino has
  southern (Neapolitan) features; the rest is mostly Tuscan/Florentine.
- Short unmarked Latin quotations inside Italian sentences (e.g. in De lunularum quadratura,
  Passavanti, Fiore di virtù) are not removed; only whole Latin lines listed in `fetch.py` are.
- Roman numerals used in running text (quantities in recipes such as `xij`) remain as words.
- Chapter titles that are part of the transmitted text (rubrics) are kept; edition headings are
  removed only by the rules above, so some editorial titles may remain and some authorial
  upper-case rubrics may be lost.
- Edition data come from the scan index linked from the root page; for the two-volume Decameron
  only the first volume's index is recorded (same editor and publisher).
- Dates are Wikisource's; several are centuries only (`XIV secolo`, `XV secolo`), and some are
  dates of the events narrated or of a manuscript rather than of composition.

## Works considered and not included

Checked on it.wikisource (metadata and approximate size via the API) but not fetched; the corpus
was already at about 1.25 million words, and balance across works and genres was preferred.

- Size/balance: Giovanni Villani, *Nuova Cronica* (about 470,000 words, from the 1991 Porta
  edition; its talk page also records an unresolved copyright query) and *Cronica (Villani)*
  (1823 edition, about 600,000 words); Caterina da Siena, *Epistole* (about 350,000);
  Bernardino da Siena, *Prediche volgari* (1427, about 430,000).
- Translations from Latin: *De mulieribus claris* (Albanzani's volgarizzamento), *Monarchia*
  (Ficino's translation), Poggio's *Facezie* (anonymous translation), Manetti's lives (modern
  translation).
- Duplicates or extracts of included works: *Fioretti di San Francesco* (second edition), *Vita di
  Frate Ginepro*, Bernardino's *Novellette ed esempi morali* (extracts from the sermons),
  *Il milione (Laterza, 1912)* (Olivieri's edition of a different redaction; the Tuscan text
  `Milione` was used instead).
- Mixed verse/prose: *Vita nuova* (prosimetrum, small prose share); the Commedia commentaries of
  Buti and Lana (interleaved verse quotations and Latin).
- Not Italian: Friulian, Genoese and Sardinian texts in the century categories.
- Not found under the expected title: the 13th-century *Novellino* (the it.wikisource page
  *Il Novellino* is Masuccio Salernitano's, included as `masuccio_novellino`, XV century); the
  Zambrini *Libro della cucina del secolo XIV* (`ricette_cucina` is a related cookbook fragment);
  prose by Domenico Cavalca (only rime found).
- Available for a later extension: Boccaccio's *Filocolo*, *Fiammetta*, *Corbaccio*,
  *Trattatello*; Alberti's *Theogenius*, *Profugiorum ab ærumna*, *De Iciarchia*; Ficino's
  *El libro dell'amore*; Bruni's *Vita di Dante*; Savonarola; Leonardo's *Favole*; the *Novella del
  Grasso legnaiuolo*; Giordano da Pisa's *Quaresimale fiorentino* (structure not checked).
