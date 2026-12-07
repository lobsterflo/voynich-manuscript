# Study T: second transliteration (Zandbergen–Landini) — frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 36. Frozen and committed before any comparison is computed.

## Question

Every result so far rests on one transcription, the H layer (Takahashi) of the interlinear archive. No human annotator is available to check the scans (maintainer, 2026-12-07). The substitute is a second, independent transliteration of the whole manuscript. Two questions:

1. **Where do the two transliterations disagree** on prose: which glyph distinctions, and which word spaces?
2. **Do the measured targets move?** That is, the 19 held-out components and the fit set used in Study 3.

Exploratory.

**Prior exposure.** Before freezing, the following were inspected, and no text was compared:
- the ZL file's header and markup;
- a count of its markup symbols, including its own alternative-reading markers (most frequent: o/a, s/r, a/o, r/s);
- the overlap of line loci with H. Of 4,119 H prose lines, 4,117 have a ZL line with the same page and line number, and all of those are prose in ZL. Unmatched: one line each on f112r and f112v.

## Data

- **H:** `research/results/H_records.jsonl`, P records, exactly as in the Study 2 and 3 skeletons (`signature/battery.py`).
- **ZL:** the Zandbergen–Landini transliteration, version 3b of 13 May 2025 (`https://www.voynich.nu/data/ZL3b-n.txt`, SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`).
  - The maintainer has settled the licence question for research use.
  - The file is not committed. `fetch.py` downloads it to a directory outside the repository and checks the hash.
  - Only counts and statistics are committed; no ZL text.

## Parsing ZL (fixed)

A data line is `<page.line,marker type>` followed by its text. Prose lines have type starting with `P`. The text is converted to H's conventions, then parsed by the same function that produced the H records (`analyze_structure.clean`, comma mode `split`):

1. Remove inline comments `<!…>`, and the paragraph markers `<%>` and `<$>`.
2. Alternative readings `[x:y…]`. The **primary version** takes the first option. The **alternative version** takes the second (if that is `?`, the token becomes uncertain). A token containing an alternative is counted as ZL-uncertain.
3. Braces `{…}` (ZL's marking of unusual glyph joins):
   - if the content is only lowercase letters, keep the letters and drop the braces;
   - otherwise the token becomes uncertain.
4. Rare-glyph codes `@nnn;`: the token becomes uncertain.
5. Everything else goes to `clean()` unchanged:
   - `<->` is a segment break;
   - `,` (uncertain space) splits tokens, as in H;
   - `?` and any non-`a–z` character make the token uncertain;
   - `!` is removed;
   - a `-` that does not end the line is a segment break.

**Page metadata:** for both transliterations, from `metadata_audit/faces.csv` (`currier_language_strict`) and the checkpoint 19 folio groups, exactly as in `battery.skeletons()`. ZL prose lines on pages without a folio group are excluded and counted.

## Part 1: where they disagree

**Unit:** the 4,117 prose loci present in both. Each line becomes a string of EVA glyphs, `.` for a space, `#` for a segment break and `?` for an uncertain token.

**Character alignment.** The two strings of a locus are aligned by minimum edit distance with unit costs. Ties are broken in a fixed order: match or substitution, then deletion from H, then insertion. A locus whose edit distance exceeds half the longer string's length counts as misaligned. It is reported and excluded from the tallies.

**Reported, overall and for Currier A and B separately:**

- **Agreement:**
  - the share of identical lines;
  - glyph agreement per 1,000 aligned H glyphs;
  - substitution, insertion and deletion rates.
- **Confusion table:** the 30 most frequent substitution pairs (unordered, e.g. a↔o), with counts and rates per 1,000 occurrences of the pair's glyphs in H.
- **Named distinctions,** reported whatever their rank:
  - a↔o, r↔s, y↔o, a↔y, k↔t, c↔s (ch/sh), e↔c and e↔h (the e-series against ch), i and n run differences;
  - **spaces:** a space in H only, in ZL only, or in both.
- **Token agreement:** the share of H's certain tokens that have an identical token at the aligned position. Tokens are aligned by minimum edit distance over token sequences, with the same tie-break.
- **ZL's own uncertainty:** counts of ZL alternative readings by glyph pair. Also the Spearman correlation, over glyph pairs, between ZL alternative-pair counts and H–ZL substitution-pair counts. This asks whether the transcriptions disagree where ZL itself marks doubt. It is descriptive.

## Part 2: do the targets move?

Skeletons are built from ZL exactly as `battery.skeletons('eva')` builds them from H: P lines in file order, with the same page metadata, folio groups and folds. Three texts:

- **H:** the Study 3 targets (recomputed and checked to equal `simulation/results.json`);
- **ZL primary;**
- **ZL alternative.**

For each, and for Currier A and B separately:
- `score.heldout(text, 32061408 % 2**31)`, the Study 3 held-out components with Study 3's seed;
- `score.fit(text)`;
- `score.line_lengths(text)`.

**Decision rule (fixed).** For each of the 19 components:
- **Transliteration-sensitive** if the ZL primary value lies outside H's value ± the Voynich half-width used in Study 3 (`simulation/report.py`, `halfwidths()`).
- **Robust** otherwise.
- Components with half-width 0 (no interval in the earlier studies) are reported as differences only and marked **no interval**.

The same comparison is reported for ZL alternative against ZL primary. It measures how far ZL's own marked doubts move each target.

**Consequences (fixed):**
- Ledger entries whose statistic is transliteration-sensitive get an appended qualifying entry in `program/LEDGER.md`. Existing entries are not edited.
- Study 3 is not rerun under this protocol. If any component that decided Study 3's pattern (H1, H2, H3, H4, H7, H12, or the vocabulary fit) is sensitive, the report says so, and a Study 3 rerun on ZL targets becomes a follow-up.

## Implementation and validation

- **Files:** `research/transliteration/fetch.py`, `run.py`, `validate.py`, `REPORT.md`, `results.json`.
- **Validator** (read-only):
  - checks the ZL hash;
  - checks parser fixtures on synthetic strings, one per markup rule;
  - checks that the H-side targets equal `simulation/results.json` exactly;
  - checks that the alignment tallies are internally consistent (matches + substitutions + deletions = aligned H glyphs);
  - reruns `run.py` and compares at 1e-12 relative tolerance;
  - checks that `results.json` contains no token strings longer than 4 characters outside the fixed glyph-pair keys.

Flo's Lobster
