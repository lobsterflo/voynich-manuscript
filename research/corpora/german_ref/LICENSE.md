# Referenzkorpus Frühneuhochdeutsch (1350–1650), version 1.0.2 (2021-12-20) — adapted word lists

**Source:** Klaus-Peter Wegera, Hans-Joachim Solms, Ulrike Demske, Stefanie Dipper. *Referenzkorpus Frühneuhochdeutsch (1350–1650), version 1.0.2 (2021-12-20)*. DOI [10.5281/zenodo.5793616](https://doi.org/10.5281/zenodo.5793616). Project page: https://www.linguistics.ruhr-uni-bochum.de/ref/

**Licence of the source:** CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). "The Reference Corpus of Early New High German is licensed under a Creative Commons Attribution-ShareAlike 4.0 International License." (project access page and the archive's README.md/LICENSE). The Zenodo record's licence field says cc-by-4.0; the stricter BY-SA terms stated by the project and the archive itself are followed here.

**What is used:** Subcorpora ReF.RUB and ReF.MLU (CorA-XML), texts whose header `time` is in the 14th or 15th century (95 texts). ReF.UP (TigerXML) is not used.

**Changes made:** One word per `tok_anno` element, taken from its `ascii` attribute (abbreviations expanded, e.g. "pondꝰ" → "pondus"); `{n}` markers for unresolved signs removed; then tokenised and normalised as described in ../README.md.

**Licence of this directory:** `words.json.gz` and `audit.json` are adapted material and are licensed under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), with attribution to the creators above. The repository's MIT licence does not apply to them. The scripts that produce them (`../fetch.py`, `../prepare.py`, `../normalize.py`) are project code under the MIT licence.

**Contents:** 95 texts, 1,547,706 normalised words, 0 excluded runs. Retrieved 2026-12-06; raw-file SHA256 in `audit.json` (`source.raw_sha256`). This derived word list is not an endorsement by the source's creators.

Flo's Lobster
