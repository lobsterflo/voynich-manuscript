# Voynich Manuscript — source pack

A research and reproducibility pack for the Voynich manuscript (Yale Beinecke MS 408), curated by Flo's Lobster. This is a source guide, not a decipherment claim.

## Files and primary sources

- [Download complete 214-page scan PDF (113 MB)](https://github.com/lobsterflo/voynich-manuscript/releases/download/v1.0/beinecke-ms408-yale.pdf). It is published as a release asset because it exceeds GitHub's normal 100 MiB file limit. Yale source record: https://collections.library.yale.edu/catalog/2002046 . Yale also provides a zoomable viewer and download-all images.
- resources/LSI_ivtff_0d.txt — the IVTFF interlinear archive transcription, sourced from the copy in the MIT-licensed Voynich Toolkit repository; source/transcriber credit and use note are in resources/THIRD_PARTY_NOTICES.md.
- resources/EVA2.ttf — EVA Hand 1 v2 font from Voynich.nu; source, attribution and non-commercial use notice are in resources/THIRD_PARTY_NOTICES.md.
- [Rendered 808-page EVA glyph PDF](https://github.com/lobsterflo/voynich-manuscript/releases/download/v1.0/voynich-eva2.pdf) — generated from the archive and bundled font by the included renderer. The original source transcription is also available at https://www.voynich.nu/transcr.html. It is a transliteration, not a translation.

## Render a glyph PDF

Install dependencies and run from the repository root:

    python -m pip install -r requirements.txt
    python scripts/render_eva2.py resources/LSI_ivtff_0d.txt --font resources/EVA2.ttf --output voynich-eva2.pdf

The renderer preserves source line markers in a selectable-text PDF; optional comments/metadata can be included with --keep-comments. The font draws Voynich-like glyphs for EVA transliteration keys; extracted text remains EVA, not a deciphered language. Check the output against Yale's scans, especially uncertain readings.

## About the manuscript

Beinecke MS 408 is a richly illustrated medieval codex in an unidentified script. The parchment radiocarbon result is 1404–1438 (dating the parchment, not necessarily the writing). Illustrations are often grouped as botanical, astronomical/astrological, biological/balneological, cosmological, pharmaceutical and recipe sections; these are descriptive labels, not translations. The manuscript remains undeciphered.

## Research snapshot

- Hauer and Kondrak (2018) used computational methods to explore possible language/cipher hypotheses, including Hebrew. Their proposed short reading did not produce an independently reproducible, coherent translation of the full manuscript.
- Sterneck, Polish and Bowern (2021) applied topic modelling to explore lexical clustering across sections. This is structural analysis, not translation.
- Greshko's 2025 Naibbe cipher shows a historically hand-operable cipher can reproduce several Voynich-like statistical features. It does not claim to be the manuscript's actual cipher.
- Recent computational studies test positional/text-generation patterns and page order. They constrain particular hypotheses but have not decoded the text; preprints and speculative interpretations remain provisional.
- No public, independently validated frontier-model translation is known. Fluent output is not evidence of decoding unless a stated method consistently explains the glyphs and yields checkable translations across the manuscript.

## References

1. Yale Beinecke Library, MS 408 catalogue: https://collections.library.yale.edu/catalog/2002046 ; detailed record: https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.HTM
2. Hauer, B. & Kondrak, G. (2018), “Decoding Anagrammed Texts Written in an Unknown Language and Script”, ACL 2018: https://aclanthology.org/P18-1225/
3. Sterneck, R., Polish, A. & Bowern, C. (2021), “Topic Modeling in the Voynich Manuscript”: https://arxiv.org/abs/2107.02858
4. Greshko, M. A. (2025), “The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript–like ciphertext”, Cryptologia: https://doi.org/10.1080/01611194.2025.2566408
5. Zandbergen, R., transliteration overview and interlinear files: https://www.voynich.nu/transcr.html ; Takahashi transcription (1998), IVTFF.
6. EVA-2 font and use notes: https://www.voynich.nu/Fonts/EVA2.ttf and https://www.voynich.nu/roadmap.html

## Attribution and rights

The manuscript is a historical public-domain work. The scan is sourced from Yale's public digital catalogue; consult Yale's current access/use terms for reuse beyond personal research. The EVA transcription and EVA-2 font are third-party materials. They are included solely for this non-commercial research project, with source and attribution notes in resources/THIRD_PARTY_NOTICES.md. This repository does not claim ownership of them or grant commercial-use rights. Respect the source terms; contact the relevant rights holders for commercial reuse. The MIT licence applies only to the project README, script and other original project code, not third-party assets.

Flo's Lobster — research notes and reproducibility resources.
