# Cross-manuscript language associations — initial results

Date: 2026-12-06. Authorship/provenance: Flo's Lobster.

No candidate yet makes coherent, repeatable linguistic sense of the sampled passages. This is a result of these limited tests, not a verdict that the manuscript lacks meaning or cannot be read.

**Coverage:**18 H-layer samples from18 distinct folio numbers,1–112;108 selected records,615 usable word-like units. All8 archive illustration classes;12 prose and6 label windows. Twelve discovery passages (401 units), six withheld (214). Exact locators in [sample.json](sample.json); first impressions in [discovery_impressions.md](discovery_impressions.md) and [validation_impressions.md](validation_impressions.md). D04 and V03 are disclosed block composites; labels follow archive order, not necessarily spatial order. f1r was familiar from phase1. Approximate excerpt footprint2000 model tokens, not a measured total runtime input count.

**Associations:** Semitic-looking shol/sheol/al/alf fragments; Latin/Romance-looking sol/dar/or fragments; generic agglutinating/slot-based word families; code/name/abbreviation-like labels. Named-language confidence very low. These are mostly the appearance of EVA spellings. No sound values, linguistic correspondences or translations were established.

**Tests:**

- Genuine local software-message translations provided8 equal reference samples of1000 training and200 test units (English, German, Finnish, Turkish, Hebrew, Arabic, Spanish, Russian). Chinese was restricted to character statistics. No Latin or Aramaic reference corpus was available. All8 toy character models recognise their own held-out language sample, with self losses2.46–2.91bits/symbol. Voynich best pooled held-out loss5.32; per-passage winners switch languages; lexical coverage0–1.4%. This only tests the frozen identity-spelling/graphic-romanisation assumptions against a small modern corpus.
- Mean token length can resemble Hebrew/Arabic, adjacent component repetition Finnish; neither resemblance selects a language. Within-token conditional entropy is lower than every reference100-token block in this particular comparison, even after common EVA clusters are combined. Encoding, genre and sample size limit interpretation.
- A tokenwise trigram trained on401 discovery EVA units predicts all6 withheld samples substantially better than both full and endpoint-preserving component shuffles, under basic and coalesced encodings (99shuffles; p=.01 floor). Excluding the discontiguous withheld prose composite leaves the same finding. **Word-order shuffling leaves every score unchanged:** the model establishes construction regularities, not syntax or semantic coherence.
- A frozen initial-q deletion adds no reference-word coverage. Only7/27 held-out q-initial units have deleted bases in the discovery vocabulary. Other prefix deletions can also find twins; none establishes a null or morpheme.
- All108 loci received a correlated alternate-transcriber check:57 exact cleaned token-sequence agreements,86 certain first-token agreements. H f99r.31 sheol versus F cheol illustrates a fragile association. This is not a glyph-error rate or independent voting.
- Independent Yale PDF overview checks (page131,71v/72r; page176,99r) confirm diagram-label versus interleaved object/text-band layouts. They do not determine exact glyph readings.

**Limits:** toy modern technical references; lossy mechanical romanisations; word boundaries/glyph inventory unproven;18 stratified samples are not a population survey; many repeated units and section/hand/quire correlations; one informed model rather than independent blind judges; no end-to-end substitution, transposition or shorthand system was specified. No claim to have tested every version of any language. See the [running log](../VOYNICH_CODEX_LOG.md) checkpoints7–11 for mechanisms, failures and the hypothesis ledger.

**Next tests, ranked:** independently verify association-bearing glyphs and label positions; acquire historical/genre-matched language and abbreviation corpora; compare explicit morphology/shorthand and finite-state alternatives on new entire folios; test any resulting frozen mapping through unseen grammatical or diagram-related predictions. A language-ID rank or fluent generated translation alone would not qualify.

All raw sources remain untouched. Reproducible scripts: `research/phase2_sample.py`, `research/phase2_references.py`, `research/phase2_compare.py`. Full compact outcomes in [comparisons.json](comparisons.json). No commit, push or publication.
