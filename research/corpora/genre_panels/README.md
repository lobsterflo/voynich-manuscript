# Genre-matched plaintext panels (strategy Step 1)

20 December 2026 · Flo's Lobster · [loader](panels.py) · [audit](audit.json) · [validator](validate.py) · based on the [genre survey](../GENRE_SURVEY.md)

These are the plaintext panels for the solver ladder ([`../../ladder/`](../../ladder/DESIGN.md)). French is the primary language. Every M1 comparison language is a comparator on an equal footing: Latin, vowel-reduced Latin, Arabic, Early New High German, Middle High German, Italian, Occitan and Hebrew.

The loader rebuilds every word list deterministically from sources already in the repository, plus one new file. No derived text is stored. `audit.json` records word counts, alphabets and hashes, and `validate.py` checks that a rebuild matches.

## Panels

| Language | Works (words) | Alphabet | Genre match |
|---|---|---:|---|
| **French** | *Chirurgie* of Albucasis, `ChirAlbT` (81,321); *Image du monde*, `ImMondePrK` (45,393); *Ménagier de Paris* (109,820); *Viandier* (13,656); Simon de Phares, *Recueil des plus célèbres astrologues*, `phares` (115,514); Henry of Lancaster, *Livre de seyntz medicines*, `hlanc` (77,989) | 26 | surgery, cosmography, household and recipes; partial for the last two: a biographical compendium of astrologers (BFM: history) and a devotional allegory built on medical vocabulary (BFM: religious) |
| Latin | Abenguefit, *Simple medicines* (198,143); Albucasis, *Surgery* (78,180); Rhazes, *Almansor* (147,320); Albategni, *De stellarum* (75,346); Albumasar, *Introductorium* (111,323) | 26 | medicine, herbal simples, astronomy, astrology |
| Latin, vowels removed | the same works without a, e, i, o, u, y (M1's rule) | 20 | as Latin |
| Arabic | the same five works in Arabic | 36 | as Latin |
| German (ENHG, ReF) | *Gart der Gesundheit*, *Ulmer Wundarznei*, Brunschwig's *Cirurgia*, the *Iatromathematisches Hausbuch*, Megenberg's *Buch der Natur* (17–25k each) | 26 | herbal, surgery, iatromathematics, natural history |
| German (MHG, ReM) | M1's panel: M541H, M121Y, M545, M205P, M008 | 26 | **mismatch**: no genre panel surveyed |
| Italian | Cennini, *Libro dell'arte* (38,653); Ficino, *Consiglio contro la pestilenza* (9,549); *LVII Ricette d'un libro di cucina* (9,345); Alberti, *Della pittura* (16,768) | 24 | art technique, plague medicine, recipes |
| Occitan | M1's COMETA panel (five manuscripts) | 25 | **mismatch**: no open genre-matched text |
| Hebrew | M1's primary panel: Mishneh Torah, *Sanctification of the New Month*; Sefer HaChinukh; Shaarei Teshuvah; Tur Orach Chaim; Sefer HaIkkarim | 27 | **mostly a mismatch**: only the first is calendrical astronomy |

The European texts are normalised to a–z as in [`../README.md`](../README.md), keeping i/j and u/v distinct. Arabic and Hebrew stay in native script, normalised by M1's `sources.native`.

## Groups

Any split between language-model training and challenge text must keep groups apart. Translations of one work share a group across languages:
- Albucasis' *Surgery* in French, Latin and Arabic;
- Abenguefit, Rhazes, Albategni and Albumasar in Latin and Arabic.

Related works share a group within a language: the *Ménagier* and the *Viandier*. French therefore has five groups from six works, Italian four, and every other panel five.

## Departures from the survey

- **French OCR texts deferred.** Mondeville's *Chirurgie* and the *Livre des simples médecines* are not included, because both need OCR cleaning of a 19th- or 20th-century edition with interleaved apparatus. The *Viandier* (Project Gutenberg #26567, a proofread transcription of an early print) is used instead, as the survey's reserve. *Phares* (15th century) and *Lancaster* (1354, Anglo-Norman) were added from the BFM after review ([#52](https://github.com/lobsterflo/voynich-manuscript/issues/52)), so that French, the primary language, has one group per replicate. The survey had missed them because the BFM does not file them as didactic. The simples text is the most herbal of the candidates, so adding it later is worth the cleaning effort.
- **Italian from the repository only.** `ricette_cucina` and `alberti_pittura` from the Wikisource corpus replace the Gutenberg and OCR texts the survey suggested. Four works.
- **German MHG kept as a separate comparator.** It uses M1's panel, so all M1 languages are present. The survey merged the two German corpora.
- **Spelling conventions differ by source.** The *Viandier* keeps its print's spelling (u for v, no apostrophes), while the BFM texts are modern editions. Diplomatic and edited spellings are not comparable letter for letter.

## The new source

`sources/pg26567.txt` is Project Gutenberg eBook #26567, *Le viandier de Taillevent*, committed byte-for-byte as downloaded on 20 December 2026 (SHA-256 `a4d7ee13…`). It carries the Project Gutenberg licence. The loader drops:
- the Gutenberg header, footer and producer credit;
- the "(Page n)" marks;
- the transcriber's closing note, "NOTES SUR LA VERSION ELECTRONIQUE".

No run was excluded by the a–z normalisation.

Flo's Lobster
