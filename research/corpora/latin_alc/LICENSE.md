# Arabic and Latin Corpus, version 0.4.0 (2026-06-30) — adapted word lists

**Source:** Dag Nikolaus Hasse, Jon Bornholdt, Andreas Büttner, Irina Galynina. *Arabic and Latin Corpus, version 0.4.0 (2026-06-30)*. DOI [10.5281/zenodo.21065898](https://doi.org/10.5281/zenodo.21065898). Project page: https://www.arabic-latin-corpus.philosophie.uni-wuerzburg.de/

**Licence of the source:** CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). "Arabic and Latin Corpus by Dag Nikolaus Hasse is licensed under a Creative Commons Attribution-ShareAlike 4.0 International License." (project About page); Zenodo licence field: cc-by-sa-4.0; each TEI header: "Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)".

**What is used:** The 156 Latin texts (`*_la.xml`); the 53 Arabic texts are not used.

**Changes made:** Text taken from each TEI `<body>`: `<note>` and `<sic>` content and elements marked with a non-Latin `xml:lang` removed, editorial corrections (`<corr>`) kept, line breaks marked `break="no"` joined; then tokenised and normalised as described in ../README.md.

**Licence of this directory:** `words.json.gz` and `audit.json` are adapted material and are licensed under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/), with attribution to the creators above. The repository's MIT licence does not apply to them. The scripts that produce them (`../fetch.py`, `../prepare.py`, `../normalize.py`) are project code under the MIT licence.

**Contents:** 156 texts, 6,195,929 normalised words, 110 excluded runs. Retrieved 2026-12-06; raw-file SHA256 in `audit.json` (`source.raw_sha256`). This derived word list is not an endorsement by the source's creators.

Flo's Lobster
