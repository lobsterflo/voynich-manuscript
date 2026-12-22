# Corpus survey (19 December 2026): genre-matched plaintext for the solver ladder

Strategy Step 1. Survey by a delegated agent; [V] = opened and checked, [R] = from the repo's audit or licence notes, [I] = inferred. Not yet reviewed; nothing has been downloaded or committed from it.

## Can each language fill a five-work panel (prose, ≥ ~10k words, medical, herbal, astronomical or recipe)?

| Language | Usable works | Already in repo | Five-work panel? |
|---|---|---|---|
| French | 8 | 3 strong (BFM) | Yes; two of the five need OCR cleaning; astronomy thin |
| Latin | 20+ | all in `latin_alc` | Yes from the repo; all 12th–13th-c. translations from Arabic |
| Arabic | 15+ | all in `alc.zip` | Yes from the repo (composed 9th–12th c.); a 1250–1500 set exists only under CC BY-NC-SA (OpenITI) |
| German | 6 | 6 (ReF, ReM) | Yes from the repo |
| Italian | 9 | 2, plus 2 just under 10k | Yes, with two or three OCR texts |
| Hebrew | 2 | 1 | No: three short; nothing medical, herbal or recipe under an open licence |
| Occitan | 0 | 0 | No: fall back to the existing COMETA panel and record the mismatch |

## Recommended panels

- **French:** `ChirAlbT` (Albucasis surgery, 81k, BFM), `menagier` (Ménagier de Paris, 110k, BFM), `ImMondePrK` (Image du monde, cosmography, 45k, BFM), Mondeville *Chirurgie* (Bos 1897–98, OCR; vol. 2 Public Domain Mark, vol. 1 Google scan), *Livre des simples médecines* (Dorveaux 1913, BIU Santé OCR, Etalab). Reserves: *Viandier* (Project Gutenberg #26567, clean, 15.7k; related to the Ménagier), *Régime du corps* (licence ambiguous: Wikisource CC BY-SA vs Wellcome "In Copyright"), *Tresor* cosmography.
- **Latin (repo):** `Abeng_SimplMed_la`, `Albucasis_Chirurgia_la`, `Rhaz_Alman_B_la`, `Albat_Stellarum_la`, `Albu_Intro_JS_la` or `Ptol_Quadrip_PT_la`.
- **Arabic (repo):** `Abeng_SimplMed_ar`, `Albucasis_Chirurgia_ar`, `Rhaz_Alman_ar` or `Aver_Colliget_ar`, `Albat_Stellarum_ar`, `Albu_Intro_ar` or `Albu_Coni_ar`.
- **German (repo):** `F205` (Gart der Gesundheit), `F120` (Ulmer Wundarznei), `F073` (Brunschwig, Cirurgia), `F116` (Iatromathematisches Hausbuch), `F001` (Megenberg, Buch der Natur). No recipe text ≥10k (`M539` Buch von guter Speise, 8.2k).
- **Italian:** `cennini_libro_arte`, `ficino_consiglio` (9.5k), Zambrini's *Libro della cucina* (PG #33954, clean), Ristoro *Composizione del mondo* (OCR, PD mark), Crescenzi Book VI (OCR, PD mark). Reserves: Pietro Ispano, *Sidrach* (PG #44549), Rusio.
- **Hebrew:** *Mishneh Torah*, Sanctification of the New Month (repo); Gersonides *Milḥamot* V.2–3 (Sefaria, public domain). Gap of three works.
- **Occitan:** gap; existing COMETA panel as fallback.

## Risks

- Licences: OpenITI is NC (hash-pin only); Gloning's cookery transcriptions non-profit only; *Régime du corps* unresolved; Google-scan request for non-commercial use on several IA copies (record it).
- OCR: all new French and Italian texts except the Gutenberg ones are OCR of 19th–20th-c. editions with apparatus interleaved; needs a sampled error check and a deterministic apparatus filter.
- Independence: Albucasis' *Surgery* appears in Arabic, Latin and French; Abenguefit and Rhazes in Arabic and Latin; Viandier and Ménagier are related; most vernacular medical texts are translations. Group translations of one work together.
- Folds: `ChirAlbT` and `ImMondePrK` share a hash fold, as do `F116` and `F001`; a one-work-per-fold panel needs an explicit pre-registered assignment.
- Dating: Latin and Arabic repo texts composed before 1200; several German texts are printed books.

Flo's Lobster
