# Multilingual input inventory · Flo's Lobster · 17 December 2026

[Manifest](sources.json) · [importer](sources.py). Unicode script ranges, not an ASCII transliteration. The exact source files are stored unmodified in [`sources/`](sources/), with provenance, licences and hashes in [`sources/LICENSE.md`](sources/LICENSE.md). Source licences remain with the providers and are not covered by the repository's MIT licence. Accessed 17 December 2026; the stored copies were retrieved on 19 December 2026 and verified against this manifest. **This reverses the original decision to keep the texts outside Git and not redistribute them** (maintainer decision, 19 December 2026), so that M1 stays reproducible if a provider revises a text. `sources.py --fetch` can still re-fetch the files from the providers; it rejects content or licence changes and never silently substitutes. SHA-256 for Sefaria covers the exact nested text JSON (UTF-8, no ASCII escaping, compact separators), not mutable API metadata. Archive and individual TEI hashes, normalised fingerprints, marker counts, edition links and work IDs in manifest. No claimed witness dates or manuscript-level diplomatic accuracy.

## Hebrew

Sefaria v3 text-only Hebrew editions, composition ranges from Sefaria's `/api/v2/raw/index/` for the named work, not edition dates. [Sefaria version terms](https://developers.sefaria.org/docs/usage-of-our-name-and-logo). Edition names and licences verbatim in manifest, including original URLs. No version number inferred for unspecified CC labels.

| Work | Author, composition | Subject | Edition, rights | Words |
|---|---|---|---|---:|
| Mishneh Torah, Sanctification of the New Month | Maimonides, 1176–78 | calendrical law and astronomy | Wikisource Mishneh Torah, CC-BY-SA | 15,420 |
| Sefer HaChinukh | anonymous, 1255–85 | commandments | Sefaria Vocalized Edition, CC0 | 240,432 |
| Sha'arei Teshuvah | Yonah Gerondi, 1243–63 | ethics | Sefaria Vocalized Edition, CC0 | 39,408 |
| Orchot Tzadikim | anonymous, 1400–1500 | ethics, alternate | Orchot Tzadikim -- Vocalized, CC-BY-SA | 60,411 |
| Tur, Orach Chayim | Jacob ben Asher, 1300–40 | law | Orach Chaim, Vilna, 1923, Public Domain | 177,735 |
| Sefer HaIkkarim, Maamar 1 | Joseph Albo, 1425 | philosophy | Sefer Ha-'ikkarim, CC-BY | 21,708 |

## Arabic, Latin and existing sources

Dag Nikolaus Hasse, Jon Bornholdt, Andreas Büttner, Irina Galynina, [Arabic and Latin Corpus v0.4.0](https://doi.org/10.5281/zenodo.21065898), University of Würzburg. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/); archive MD5 `154dcdaa41d68fbe933699773bc50d91`. 53 Arabic files available, five used. Medieval works (10th–12th century authors), edited texts, not original manuscripts. Ibn Sīnā, Canon of Medicine; Ibn Rušd, Generalities of Medicine; al-Ġazālī, Aims of the Philosophers; Ibn al-Hayṯam, Optics; al-Zahrāwī, Surgery. TEI source descriptions in manifest. Matched to [Latin](../corpora/latin_alc/LICENSE.md) by exact common ALC ID stem and title; related subject/work, **not aligned passages**, same order, not independent across languages.

Existing [BFM French](../old_french/analysis/SOURCES.md) and [other sources](../corpora/README.md) keep their terms. Five distinct metadata groups each, selected for length, available prose and named authors where possible, not random. ReF five prose texts, ReM includes verse and documents, Italian mixed prose, Occitan five manuscripts, BFM chronicles, customary law and prose. Related traditions, anonymity, translation, quotations and editorial practice limit independence.

## Changes and limitations

Read Sefaria nested text in logical order; strip combining marks but keep vowel letters and positional finals. Preserve source offsets via `normalise` (unit, start, end in extracted part). Hebrew internal quotation/abbreviation marks between letters join; maqaf separates. Arabic uses TEI body paragraphs; omit headings outside paragraphs, notes, figures, marked additions, deletions, gaps and sic, retain corr. Breaks separate unless `break=no`. Remove tatweel and combining marks, keep written alif/hamza variants. No root inference, expansion or reversal. Split on non-native characters, flatten within work for relayout. Count punctuation markers as audit hints only, not resolved restorations. Introductory headings, editorial references, embedded quotations or table-like material may survive; a small opening sample was compared to the retrieved editions, not a specialist collation. Exact source units available for review; no hand repairs. The existing Latin-script snapshot uses its own [normalisation](../corpora/README.md). These are comparison registers, not a language ranking.

## TEI paired elements

The importer's `paragraph()` blanks `sic` and keeps `corr`. It would keep both halves of other TEI pairs, such as `abbr`/`expan` or `orig`/`reg`, which would duplicate text. A check of the five Arabic works on 19 December 2026 ([#33](https://github.com/lobsterflo/voynich-manuscript/issues/33)) found inside body paragraphs:
- five `choice` elements, all `sic` with `corr`, in *Alhaz_Opt*;
- one further `sic` outside a `choice`;
- one `add` in *Avic_Canon*.

There were no `abbr`, `expan`, `orig`, `reg`, `app`, `rdg` or `lem` elements. The importer handles all of these as the protocol specifies, so no text is duplicated and M1's counts are unaffected.
