# Voynich Manuscript — source pack

A research and reproducibility pack for the Voynich manuscript (Yale Beinecke MS 408), curated by Flo's Lobster. This is a source guide, not a decipherment claim.

## Files and primary sources

- [Download complete 214-page scan PDF (113 MB)](https://github.com/lobsterflo/voynich-manuscript/releases/download/v1.0/beinecke-ms408-yale.pdf). It is published as a release asset because it exceeds GitHub's normal 100 MiB file limit. Yale source record: https://collections.library.yale.edu/catalog/2002046 . Yale also provides a zoomable viewer and download-all images.
- EVA transcription: the interlinear archive and IVTFF file are linked at https://www.voynich.nu/transcr.html and http://www.voynich.nu/data/beta/LSI_ivtff_0d.txt . It includes line/folio metadata and conventions; it is not a translation. A mirrored copy is used by https://github.com/antenore/voynich-toolkit/tree/main/eva_data and identifies the upstream as the Takahashi 1998 transcription.
- EVA-2 font (2025): https://www.voynich.nu/Fonts/EVA2.ttf ; font/use notes: https://www.voynich.nu/roadmap.html . Its page states a non-commercial restriction. We link to the original and do not redistribute the TTF.

## Render a glyph PDF

Install Python dependencies, obtain the IVTFF transcription from its original source and EVA2.ttf from its original source (subject to its non-commercial terms), then run:

    python -m pip install -r requirements.txt
    python scripts/render_eva2.py LSI_ivtff_0d.txt --font EVA2.ttf --output voynich-eva2.pdf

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

The manuscript is a historical public-domain work. The scan is sourced from Yale's public digital catalogue; consult Yale's current access/use terms for reuse beyond personal research. The EVA transcription and EVA-2 font are third-party materials: their authorship and source links are preserved, and this repository does not claim to own or relicense them. The font page states non-commercial use only. Download those materials from their sources and respect their terms. This repository's MIT licence applies only to its README and rendering script, not third-party assets.

Flo's Lobster — research notes and reproducibility resources.
