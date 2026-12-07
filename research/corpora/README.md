# Comparison corpora

Flo's Lobster — prepared 2026-12-06 (log checkpoint 26) for Study 3 of `research/PLAN.md`. These give the comparator languages (Latin, German, Occitan, Italian) alongside the existing medieval French BFM snapshot (`research/old_french/`). Every corpus here is reduced to the same format and normalisation as BFM, so the same scripts read all of them.

| Directory | Language | Source | Licence | Texts | Words | Period | Notes |
|---|---|---|---|---:|---:|---|---|
| `latin_alc/` | Latin | Arabic and Latin Corpus v0.4.0 (Hasse et al.) | CC BY-SA 4.0 | 156 | 6,195,929 | 12th–13th c. translations from Arabic (corpus scope) | Medicine, astrology, astronomy, botany, alchemy, philosophy. Two texts hold 2.4M words; median text 8.8k |
| `german_ref/` | Early New High German | ReF v1.0.2, ReF.RUB + ReF.MLU (Wegera et al.) | CC BY-SA 4.0 | 95 | 1,547,706 | 14th–15th c. (header `time`) | 69 prose, 26 verse; chronicles, entertainment, devotional, practical/scientific (incl. *Ulmer Wundarznei*), trade, church |
| `german_rem/` | Middle High German | ReM v2.1 (Roussel et al.) | CC BY-SA 4.0 | 406 | 2,326,144 | 1050–1350 (secondary set) | Mostly verse and religious; about 249k words tagged science or knowledge |
| `occitan_cometa/` | Old Occitan | COMETA (Wiedner 2025) | CC BY 4.0 | 17 | 736,656 | not stated in the record (medieval manuscripts from Provence and Languedoc) | Diplomatic transcriptions of 17 manuscripts; saints' lives, romance, *Leys d'amors*, plus a veterinary *Mulomedicina* and a dietetic treatise |
| `italian_wikisource/` | Italian | Italian Wikisource (revision-pinned) | CC BY-SA 4.0 | 21 | 1,251,346 | c. 1300–1481 (Wikisource dates; two works undated) | Prose only: Decameron, Trecentonovelle, Masuccio, Alberti, Passavanti, Convivio, chronicles, Milione, Cennini, Ficino's plague treatise, a cookery book. Volunteer transcriptions of printed editions; see `SOURCE.md` |

Each directory holds `words.json.gz` (`{text_id: [word, ...]}`), `audit.json` (one record per text: group, fold, word count, excluded runs, source metadata, raw-file hashes) and a `LICENSE.md` or `SOURCE.md` with attribution and the changes made.

## Licences

The word lists are adapted material from their sources and keep the source licence (CC BY-SA 4.0 or CC BY 4.0, as stated in each directory). The repository's MIT licence covers only the project code here (`fetch.py`, `prepare.py`, `normalize.py`, `validate.py` and the Italian scripts). Attribution and a description of changes are in each directory.

## Normalisation (all corpora, identical to BFM)

- Text is split into Unicode alphabetic runs. Combining marks, zero-width joiners and soft hyphens are removed first, so they cannot split a word; on the BFM snapshot this changes nothing.
- Each run is lowercased, œ→oe, æ→ae, ſ→s, accents and other combining marks are stripped, and i/j and u/v stay distinct. For diplomatic sources ß→ss, ꝛ→r, ʒ→z, þ→th, ð→d, ł→l, ø→o, ı→i, ĳ→ij and ꝯ→con are also mapped.
- A run that is still not purely a–z is excluded and counted, never repaired.
- Folds are SHA256(group) mod 5, and a group is one text or manuscript.

Source-specific extraction, such as dropped notes, expanded abbreviations and rejoined hyphenation, is described in each `LICENSE.md` or `SOURCE.md`.

Spelling conventions differ between sources, so cross-language comparisons partly measure editorial practice:
- **BFM and Italian Wikisource:** modern critical editions.
- **ReF, ReM and COMETA:** diplomatic, with abbreviations expanded.
- **Latin:** a mix of editions and early prints.

## Reproduce

```sh
uv run python -I -B research/corpora/fetch.py --raw-dir ~/.cache/voynich-corpora      # download + MD5 check (~200 MB)
uv run python -I -B research/corpora/prepare.py --raw-dir ~/.cache/voynich-corpora    # rebuild the four word lists (~2 min)
uv run python -I -B research/corpora/validate.py --raw-dir ~/.cache/voynich-corpora --rebuild-dir /tmp/corpora-rebuild
```

Italian has its own scripts. `italian_wikisource/fetch.py --cache DIR` downloads exactly the revision ids pinned in `manifest.json`; this is slow because of Wikisource rate limits, about 10 hours. `italian_wikisource/prepare.py --cache DIR --outdir DIR` then rebuilds the word list, and the output directory must exist. A rebuild into a scratch directory was byte-identical on 2026-12-07. The transcluded scan pages render at their current revision, so a later refetch can differ slightly.

Raw downloads stay outside the repository and are read in place; nothing in them is executed. The validator checks four things:
- `normal()` matches the BFM rule on BFM text;
- the fixtures;
- internal consistency;
- with a raw directory, a rebuild byte-identical to the committed files. It was byte-identical on 2026-12-06 under CPython 3.12.3.

## Limits

- **Period.** The Latin texts are about two centuries earlier than the 1300–1500 window, and ReM is earlier still.
- **Genre.** Genre mixes differ between corpora.
- **Spelling.** Diplomatic and edited spellings are not comparable letter for letter.
- **Sampling.** Large texts dominate some corpora, so Study 3 should sample with per-text caps, as checkpoint 19 did for BFM.
- **Missing languages.** No bulk Italian corpus was available (MIDIA and OVI are query-only), so Italian comes from Wikisource transcriptions of printed editions, mostly normalised. Catalan and Middle English were not verified as bulk-usable.

Flo's Lobster
