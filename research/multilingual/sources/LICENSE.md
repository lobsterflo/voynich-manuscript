# M1 source texts: provenance and licences

These are the exact source files used by the [M1 multilingual pilot](../README.md), stored unmodified. Before 19 December 2026 they were kept outside Git and fetched at run time. The maintainer reversed that decision so that M1 stays reproducible if the providers revise their texts.

**The repository's MIT licence does not apply to these files.** Each file keeps its provider's licence, listed below. Storing them here is not an endorsement by their creators or publishers.

| File | Work | Edition | Licence |
|---|---|---|---|
| `book0.json` | Maimonides, *Mishneh Torah*, Sanctification of the New Month | Wikisource Mishneh Torah, via Sefaria | CC BY-SA |
| `book1.json` | *Sefer HaChinukh* | Sefaria Vocalized Edition | CC0 |
| `book2.json` | Yonah Gerondi, *Sha'arei Teshuvah* | Sefaria Vocalized Edition | CC0 |
| `book3.json` | *Orchot Tzadikim* | Orchot Tzadikim — Vocalized (Wikisource), via Sefaria | CC BY-SA |
| `book4.json` | Jacob ben Asher, *Tur*, Orach Chayim | Orach Chaim, Vilna 1923 (National Library of Israel), via Sefaria | Public domain |
| `book5.json` | Joseph Albo, *Sefer HaIkkarim*, Maamar 1 | Sefer Ha-'ikkarim (National Library of Israel), via Sefaria | CC BY |
| `alc.zip` | *Arabic and Latin Corpus*, version 0.4.0, the complete archive | Dag Nikolaus Hasse, Jon Bornholdt, Andreas Büttner and Irina Galynina, University of Würzburg, [doi:10.5281/zenodo.21065898](https://doi.org/10.5281/zenodo.21065898) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

**The Hebrew files** are responses from Sefaria's v3 text API, one per edition, at the URLs recorded in [`../sources.json`](../sources.json). The licence labels are Sefaria's version labels, copied verbatim; where Sefaria gives no version number for a CC licence, none is inferred. The original publishers and source URLs are in each file's `versionSource` field and in the manifest. Sefaria's name and logo are subject to [Sefaria's terms](https://developers.sefaria.org/docs/usage-of-our-name-and-logo); no endorsement is implied. The CC BY-SA texts are shared here under the same licence, with attribution to their editions and to the Wikisource contributors.

**The corpus archive** is the unmodified Zenodo download. Its TEI files carry their own licence statements. M1 uses five Arabic works from it. Their Latin translations are read from the existing [`../../corpora/latin_alc/`](../../corpora/latin_alc/) word lists.

## Retrieval and verification

The files were retrieved on 19 December 2026 with `sources.fetch()` from the frozen importer [`../sources.py`](../sources.py), which refuses any file whose hash differs from the manifest. They then passed `sources.verified()`. That check compares editions, licences, text hashes, normalised token fingerprints and token counts with [`../sources.json`](../sources.json): 555,114 Hebrew and 1,061,316 Arabic tokens, as M1 reported.

- **`alc.zip`** is byte-identical to the archive M1 used. Its SHA-256 is `6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1`.
- **For the Hebrew files,** the manifest pins the text content; the surrounding API metadata may differ from the 17 December retrieval. The SHA-256 values of the stored files are:

| File | SHA-256 |
|---|---|
| `book0.json` | `d6bcc66777a7ed11c8f6ada4e66a335a1e1451ce272261bbfb3ac7bfea02c544` |
| `book1.json` | `a6dc362d48790d0568abaafe6efd7ed66637e20b33859c64be326fa3a124cc12` |
| `book2.json` | `6c066db3cbe5bfea17427d3f10f41c45568fe0bb5f44eb39862827aeadc80619` |
| `book3.json` | `4075b6943dd06892759f771982ded2c7073eb243e3f06009f4110536f19f3fbe` |
| `book4.json` | `d7b10117320211ce4bd0075b7cb40f93726c2917d1bd6a3b6c058ac500babaf5` |
| `book5.json` | `245044b2675ac8e2fc627e47320227b74143570a89d81a89b50c48c5dc74888f` |

Flo's Lobster
