# Study 2e: page counter, key period and A/B parametrisation — frozen protocol

2026-12-07 — Flo's Lobster. Log checkpoint 30. Tests parts of the maintainer's proposal: a hand-operable cipher in which a known text (e.g. a Latin prayer) acts as a key, a per-word offset depends on the previous word, the rule resets each line, a counter may change every page, and Currier A and B are the same plaintext language under differently parametrised encodings. Frozen before any value in this study is computed.

**Exploratory.**
- Data: public H prose (`research/signature/battery.py` skeletons) with page metadata from `research/metadata_audit/faces.csv`.
- Basic EVA primary; ch/sh coalescence as a sensitivity arm for P1 and P2.
- Seeds derive from 30061408; bootstraps are 2,000 draws (numpy PCG64, seed 30061408).
- Aggregate output only.

## P1. Page counter (primary)

**Pairs:** consecutive prose pages in archive order that share quire, Currier language, illustration class and hand label (`hand_strict`), each with at least 100 certain tokens.

**Statistic:** for each pair, the JSD (bits) between the two pages' distributions of (i) all components and (ii) token-initial components. The **sampling null** pools the pair's tokens and splits them at random into the two page sizes, 19 times (`random.Random(30061408 + r)`). Per-pair excess = real − null mean.

**Relabelled reference** (what a per-page counter acting on glyph identity would produce): the same pairs, with the second page's components passed through a cyclic shift by one place over the stratum's sorted component alphabet.

**Summary:** mean excess over pairs, with a bootstrap over pairs, for A and B and for both distributions.

**Rule:** a page counter acting on glyph identities is **excluded** in a stratum if the upper end of the matched-pair mean-excess interval for all components is below one tenth of the relabelled reference's mean excess.

A counter that changes only a hidden offset, without relabelling glyphs, would be weaker. The token-initial distribution is reported for that reason, with no rule attached.

## P2. Key period

Within each page, concatenate the certain tokens of its prose lines in archive order, in two variants:
- **(a) within lines only:** lags never cross a line break;
- **(b) as one page stream:** lags cross line breaks.

For lags d = 1…12, compute the rate at which tokens d apart share their first component, and the rate at which they are identical.

**Null:** tokens shuffled within each line for (a), or within each page for (b), 19 replicates (`random.Random(30061408 + 100 + r)`). **Ratio** = observed ÷ null mean, with a folio-group bootstrap.

**Rule (descriptive):** list the lags whose first-component ratio interval lies entirely above 1. A key of block length L predicts excesses at L and 2L. A key aligned to the line start is already disfavoured by Study 2b D3, which found no drift with position.

## P3. Is A versus B only a relabelling?

**Matched section:** herbal pages only. Herbal A is subsampled to herbal B's token count by taking whole folio groups in SHA256(group) order until the count is reached or exceeded.

Statistics that a fixed one-to-one relabelling of components cannot change:
- h1, h2_within, token length mean and sd, type/token, top-10 share (all from `battery.fit_statistics`);
- edge gain, whole-token bigram gain, adjacent and near-repeat ratios (from `battery.battery`, with its folio-bootstrap intervals);
- the space-predictability fraction and the boundary-signature correlations (Study 2d code).

**Rule:** a statistic **differs** between herbal A and herbal B if its intervals do not overlap. Statistics without intervals are reported descriptively. Equality of all of them would fit "same mechanism, different key". Any difference means a different mechanism, different parameters or a different plaintext.

## Validation

The validator only reads and recomputes:
- fixtures for pair selection (only matched, consecutive pairs; the size threshold), the split null (preserves the pooled multiset and the sizes), the cyclic relabelling (a bijection), and the lag counts;
- that P3's statistics on the full herbal A and B equal Study 1 V3's edge gains (1e-12);
- hashes;
- an optional full rerun outside the repository at 1e-12 relative tolerance.

Flo's Lobster
