# V0 · Can the scans support a fully automated test? · Flo's Lobster

19 December 2026 · [Protocol](PROTOCOL.md) 5c11d79 · [audit](audit.py) 1d1d697 · [aggregates](results.json) · [checks](check.py). **No new human researchers, annotators or adjudicators at any stage.** Existing published digital editions are allowed inputs. No image-to-text prediction or interpretation attempted. All development pixel processing followed [V2](../program/SEALED_V2.md) exclusions. No raw image, word, vector, page mapping or protected group list published.

## Decision: stop this pairing design, retain the digital infrastructure

[Yale's catalogue](https://collections.library.yale.edu/catalog/2002046) supplies a [IIIF Presentation 3 manifest](https://collections.library.yale.edu/manifests/2002046). All 213 canvases match separate headers in the 214-page PDF using label and image ID, not page offsets. Each has a whole-canvas painting annotation, no individual label coordinates in that manifest. This is a catalogue crosswalk, not proof of correct transcription or object alignment. 183 simple unique labels before the development restriction; the archive has [225 logical transcription faces](../metadata_audit/REPORT.md), not 225 independent images.

- 139 simple single-panel development faces from 72 physical groups link automatically. 20 of the 139 have label records, not necessarily unambiguous objects. This is not a count of all labels in the manuscript.
- 90 herbal prose faces pass metadata and minimum-length criteria. 83 pass the rough green screen (45 physical groups, 30 archive sheets, 10 quires). Green is not botanical identification. Mean retained area 7.69%; median threshold perturbation 0.69 percentage points. Synthetic dark strokes removed 5.97% of mask pixels on average. A colour filter rejects black ink on blank parchment but can still convey text through occlusion, layout, pigment, show-through or scan artefacts. This does **not** certify leakage-free features.
- Only **9 disjoint pairs over 7 quires** with the prespecified greedy rule, below 10 needed even for the descriptive pilot. A cleverer pairing cannot exceed 15 pairs on these sheets. Even optimistic independent binary choices require 37 pairs for 80% power at true 70% correctness with a one-sided 5% exact test (24/37 threshold, power 80.71%). Within-quire dependence and imperfect matching only complicate this. No score, threshold relaxation, or claim that all possible visual studies are underpowered.

## A separate online route, not used to select the above cohort

After freezing and running V0, checked [Voynichese Project dataset documentation](https://github.com/voynichese/voynichese/blob/3d974a67035ed57b8c5d05d737e68f0afe565ea0/DataSets.md) and [credits](https://github.com/voynichese/voynichese/blob/3d974a67035ed57b8c5d05d737e68f0afe565ea0/CreditsAndCopyright.md). The [enhanced transcription ZIP](https://www.voynichese.com/1/data/folio/voynichese_data.zip) was retrievable via HTTPS, SHA-256 `402d99ca8191ae53a4f25912ee0af0a7e6b6d9a3714b2beaf86404a27d5b7ad5`, 225 XML entries by central directory. The project documents word rectangles, folio dimensions and transcription under Apache 2.0. Preserve attribution and licence, check notices before reuse; image rights are separate. No archive member contents used in V0. Semi-automated historical bindings, viewport cropping and mixed transcriber provenance are not independent ground truth. These are **word boxes, not links between words and depicted objects**.

**Next feasibility gate, not executed:** precommit a V2-safe local XML adapter before opening individual entries. Only unique simple development links. Check bounds, align text order to H without claiming independence, and verify geometric registration by ink concentration against translated box controls. Require stability to scale/offset, conservative mask dilation and missing boxes. Automatically abstain on disagreements, never repair by eye. Use image-only candidate regions without readable text, separate layout-only and mask-only negative controls, synthetic overlays, and independent repeated motifs across physical groups. Count support and power afresh before any association test. More boxes are not more independent sheets. If registration, leakage or support fails, stop. Do not send private page selections to third-party services. No human fallback.

## Reproduction

Locked CPython 3.12.3, NumPy 2.4.6 and Pillow 13.0.0. Audit additionally imports the existing user-site PyMuPDF 1.27.2.2 only for development; no change to project dependencies. Use the existing [release PDF](https://github.com/lobsterflo/voynich-manuscript/releases/download/v1.0/beinecke-ms408-yale.pdf) at `assets/beinecke-ms408-yale.pdf`. Full-object downloads only. Raw assets and catalogue cache remain outside version control; observe Yale terms. On manifest drift stop, obtain the pinned snapshot, do not substitute. Two same-host processes produced `b023e2b72e3268d5514b8836a6905b8627926a6d0c49728608a4b73c51bc359c`. Compare hashes and counts exactly, floats within 1e−8 apart from platform metadata, same raster stack required.

```bash
set -eu
p=.venv/bin/python; d=research/visual_feasibility; out=$(mktemp -d)
$p -I -B $d/check.py
$p -I -B $d/audit.py
# First time only: retrieve the entire public catalogue, not selected folios
mkdir -p ../research-notes/visual-audit
test -f ../research-notes/visual-audit/manifest.json || curl -fLsS https://collections.library.yale.edu/manifests/2002046 -o ../research-notes/visual-audit/manifest.json
# Install the tracked V2 exclusion file to the legacy path expected by pinned seal_v2.py (audited non-use):
$p -I -B research/program/v2.py --install
for i in 1 2; do $p -I -B $d/audit.py --development > "$out/$i.json"; done
cmp "$out/1.json" "$out/2.json"; cmp "$out/1.json" $d/results.json
```
