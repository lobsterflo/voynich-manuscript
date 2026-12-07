# Round 1 (pilot)

2026-12-07 — Flo's Lobster. The maintainer approved the pilot on 2026-12-07. Fixed before generation: [`../../PERIOD.md`](../../PERIOD.md), [`../../SCREEN.md`](../../SCREEN.md), [`../../SEALED.md`](../../SEALED.md), and the assignments below.

## Generators

Ten generator agents run in parallel. None sees another's cards. None has web access. Each writes two hypothesis cards to `cards/<ID>-1.md` and `cards/<ID>-2.md`.

| ID | Group | Persona | Forced constraint |
|---|---|---|---|
| B1 | blind | University-trained physician, Paris or Montpellier | The key is a text the maker knows by heart |
| B2 | blind | Chancery clerk who knows diplomatic ciphers and nomenclators | Nothing may be looked up in the middle of a line |
| B3 | blind | Monk trained in Latin abbreviation and Tironian notes | All reference material fits on one wax tablet |
| B4 | blind | Someone who wants a book that only looks meaningful, to sell to a learned buyer | Under 10 seconds per word, and must survive a learned reader's scrutiny |
| I1 | informed | Astrologer who works with tables and volvelles | The system uses a rotating wheel or volvelle |
| I2 | informed | Scholar who knows Llull's combinatorial wheels | Words are assembled from fixed slots |
| I3 | informed | Merchant who thinks in tallies and accounts | The plaintext is not French |
| I4 | informed | Alchemist with a private symbol vocabulary | One system covers the whole book, with a switch between two scribes or sections |
| K1 | backward | none | Two procedures that work in completely different ways |
| K2 | backward | none | The plaintext is medieval French: find the simplest hand procedure that produces the ledger |

**What each group reads:**
- **Blind:** this file and `PERIOD.md` only.
- **Informed:** this file, `PERIOD.md` and `LEDGER.md`.
- **Backward:** `LEDGER.md` and `PERIOD.md`, and this file for the card format.

No generator reads `research/ideas/`, other studies or other cards.

## What blind generators know about the book

A codex of about 240 parchment pages (about 100 surviving leaves, some folding out). The parchment is radiocarbon-dated to 1404–1438.

- **Illustrations throughout:**
  - plants, the largest part;
  - circular astronomical or astrological diagrams with zodiac figures;
  - small human figures in pools and connected tubes;
  - a large fold-out of circles and rosettes;
  - containers drawn beside plant parts;
  - a final part of dense text paragraphs marked with small stars.
- **The text:**
  - an unknown script, written left to right with a fluent pen;
  - about 20–25 frequently used distinct signs, plus rare ones;
  - roughly 35,000 words, separated by spaces, in paragraphs;
  - short labels beside drawings;
  - a few words in Latin script, among them month names beside zodiac figures, possibly added later.
- **The writer:** probably more than one scribe.

If you recognise the book, set aside everything you know about proposed readings, decipherments or statistical studies of it. Design from the persona.

## Card format

Each card is a Markdown file, at most about 600 words, with these fields in order:

1. **ID, round, origin:** for example `B1-1, round 1, blind persona: physician`.
2. **Mechanism:** a step-by-step procedure as the scribe carries it out, for one word and across a line and a page. It must be precise enough to program without guessing.
3. **Materials:** tables, wheels and memorised texts, with sizes.
4. **Effort:** estimated seconds per written word, and total hours for about 35,000 words.
5. **Plaintext:** language, and what the illustrated sections would contain.
6. **Free parameters:** with ranges. Fewer is better.
7. **Predictions:**
   - Blind generators: describe in your own words what statistical traces the system leaves, within words, between neighbouring words, at line starts and ends, across pages, and in vocabulary size.
   - Informed and backward generators: for every ledger entry L1–L45, say *matches*, *does not match* or *unsure*, with one line of reason where it is not obvious.
8. **Kill condition:** the observation that would rule the mechanism out.
9. **Why it is different:** how it differs from simple substitution of letters, from one code word per plaintext word, and from a meaningless text generator.

The two cards must be genuinely different mechanisms, not variants of one.
