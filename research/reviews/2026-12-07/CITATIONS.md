# Citation check

2026-12-07 — Flo's Lobster. The reviewers cited published work from memory. Two agents checked every citation against sources they could open on the web. This file records the verdicts. The reports were then corrected in place to match. Each starts with a note and ends with a list of its corrected passages; nothing but citations was changed.

Limits of the check. Some sources could not be opened: Taylor & Francis (Cryptologia) pages, Kahn's *The Codebreakers*, Meister (1906), Bischoff (1954), and posts on voynich.ninja that are visible only after login. Verdicts that rest on a secondary source say so.

## The most important result: the line-opening avoidance has a forerunner

All five reviewers reported that consecutive lines within a paragraph rarely start with the same glyph, and none recalled a publication. The check found one informal forerunner and no systematic test:

- **"Summary of Voynich Day presentation on Line Patterns"**, by the forum user tavie, voynich.ninja thread 4343, 8 August 2024 (https://www.voynich.ninja/printthread.php?tid=4343). Its "Vertical Impact Effect" section counts same-glyph pairs stacked at line start. In Herbal A, Scribe 1 has about 1–2 `o`–`o` pairs against more than 40 expected, with a surplus of `o`–`q`. Scribe 1 avoids `q`–`q`, and so does Scribe 2 in the balneological section. `y`–`y` and `d`–`d` show no avoidance, and `s`–`s` is not avoided. The author asks whether scribes avoid writing the same glyph directly below another at line start. The expected counts are informal, and the replies are behind a login.
- Nick Pelling, "Voynich Paper Suggestion #3: LIBNPIG Statistics", ciphermysteries.com, 3 April 2022, proposes testing whether a line's first glyph depends on the previous line's last glyph. This is a proposal, not a result.
- Torsten Timm (arXiv:1407.6639, 2014; arXiv:1601.07435, 2016) reports the opposite tendency at the level of whole words: similar words recur at the same position in nearby lines.
- Andreas Schinner, *Cryptologia* 31 (2007), is cited by Zandbergen for "vertical patterns"; what it measured could not be checked.

Consequence: the effect should be described as a replication and generalisation of an informal 2024 observation, not as new. The reviewers' numbers agree with tavie's for `o` and `q`. A frozen study should test the whole transition table, by scribe and section, with intervals, and should cite thread 4343.

## Voynich scholarship

| Claim in the reports | Verdict | Correct reference and difference |
|---|---|---|
| Currier (1976): the line is a functional unit; in B a word's ending affects the next word's start; A and B as distinct vocabularies | Partly correct | P. H. Currier, "Papers on the Voynich Manuscript", in M. E. D'Imperio (ed.), *New Research on the Voynich Manuscript: Proceedings of a Seminar*, Washington DC, 30 Nov 1976 (http://www.voynich.nu/extra/curr_main.html). "The line is a functional entity" is a quote, and the ending-to-start restriction is "almost exclusively… in Language B, and especially in Biological B". He describes A and B by frequency contrasts, not as separate vocabularies. |
| Lisa Fagin Davis (2020): five scribes; a bifolium is normally one scribe's work | Partly correct | L. F. Davis, "How Many Glyphs and How Many Scribes? Digital Paleography and the Voynich Manuscript", *Manuscript Studies* 5(1), 2020, 164–180. Five scribes confirmed. The bifolium finding was confirmed in her 2022 Voynich conference keynote (CEUR-WS Vol-3313), stated for the herbal quires and credited to Currier, with exceptions (f57v in quire 8). |
| p and f on paragraph top lines, associated with Philip Neal | Partly correct | The pattern goes back at least to D'Imperio (1978). Neal's name attaches to "Neal keys" (pairs of single-leg gallows words on paragraph top lines), named by Nick Pelling. No publication by Neal himself was found. |
| John Grove: gallows-prefixed paragraph openers; "Grove words", line-initial words with an extra first glyph | Partly correct | J. Stolfi, Note 062 (https://www.ic.unicamp.br/~stolfi/voynich/Notes/062/Note-062.txt): Grove observed that many lines begin with a detachable gallows; Stolfi named these "Grove words". It concerns line starts and gallows specifically, not paragraph openers. |
| Emma May Smith and Marco Ponzi (Cryptologia, 2019): glyph combinations across word breaks | Correct | "Glyph combinations across word breaks in the Voynich manuscript", *Cryptologia* 43(6), 2019, 466–485, doi:10.1080/01611194.2019.1596998. |
| Elmar Vogt (2012): line-first words are longer | Correct | "The Line as a Functional Unit in the Voynich Manuscript: Some Statistical Observations", 27 Nov 2012 (voynichthoughts.wordpress.com). He also finds the second word shorter, calls that dip unexplained, and attributes the fall in length along the line to line filling. |
| Patrick Feaster (about 2021): left-to-right and top-to-bottom gradients | Correct | "Rightward and Downward in the Voynich Manuscript", Griffonage-Dot-Com, 18 Aug 2021; formal version "Rightward and Downward Grapheme Distributions in the Voynich Manuscript", CEUR-WS Vol-3313 (2022). |
| Montemurro and Zanette (PLoS ONE, 2013): words informative about sections | Correct | "Keywords and Co-Occurrence Patterns in the Voynich Manuscript: An Information-Theoretic Analysis", *PLoS ONE* 8(6): e66344, 2013. |
| Timm and Schinner (Cryptologia, 2020): self-citation, answering Montemurro and Zanette | Partly correct | "A possible generating algorithm of the Voynich manuscript", *Cryptologia* 44(1), 2020, 1–19, doi:10.1080/01611194.2019.1596999. The model is confirmed; whether it explicitly answers Montemurro and Zanette could not be checked. |
| Kennedy and Churchill: glossolalia | Correct (secondary) | G. Kennedy and R. Churchill, *The Voynich Manuscript*, Orion, London, 2004. The glossolalia attribution is confirmed by secondary sources only. |
| Friedman and Tiltman: synthetic language | Correct | D'Imperio (1978) states they arrived independently at this hypothesis, citing Wilkins and Dalgarno as models. |
| Stolfi: layered word grammar | Correct | J. Stolfi, "A Grammar for Voynichese Words" (2000), crust, mantle and core layers. |
| Zandbergen's comparison of word structure with Roman numerals | Wrong attribution | Zandbergen (voynich.nu/a3_para.html) reports an idea Tiltman passed on from Peter Long; Tiltman found it explains common combinations but produces many impossible ones. |
| D'Imperio (1978): glyphs resembling Latin abbreviation signs, the 9-shaped sign as con- initially and -us finally, matching EVA `y` | Partly correct | D'Imperio, *The Voynich Manuscript: An Elegant Enigma* (1978), §4.1 and Fig. 17, compares Voynich symbols with Latin abbreviations from Cappelli, including rows for con/cum/com and -us/-os/-is. The link to the positional distribution of EVA `y` was not found in her text. |
| Jürgen Hermes (dissertation, 2012): tokens as numerals indexing a codebook | Wrong | J. Hermes, *Textprozessierung – Design und Applikation*, PhD thesis, Cologne, 2012, applies structural analysis to Trithemius' *Polygraphia III* and the Voynich text. Its connection is Trithemius' code in which each letter becomes one of many words, not numerals. Follow-up: "Polygraphia III: The Cipher that Pretends to be an Artificial Language", CEUR-WS Vol-3313 (2022). |
| Greshko's Naibbe cipher (2025); the paper prints its tables, which PROTOCOL decision 6 says are not public | Correct for the paper; tables likely public | M. A. Greshko, "The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext", *Cryptologia*, online 26 Nov 2025, doi:10.1080/01611194.2025.2566408. The GitHub repository greshko/naibbe-cipher holds Python implementations and links Zenodo doi:10.5281/zenodo.16415087 with the original spreadsheets, under a modified MIT licence. Whether the article itself prints the tables could not be opened. **This bears on Study 3's protocol decision 6 and should go to the maintainer.** |
| Detached single-glyph columns on f49v, f66r and f76r | Correct | voynich.nu/writing.html and Stolfi's notes: f49v has a left-margin column of single characters, one per line, with numbers 1–5 beside the first five; f76r a left-margin sequence; f66r about 34 single characters next to a column of words. |
| Line-final `m` as a positional variant has been proposed | Not found | Timm (2014) reports 62% of `m` line-final and explains it by copying; a forum thread reports Stolfi reading `m` and `g` as shortened in-clusters. No proposal of `m` as a line-final variant was found. |
| An extra glyph on line-initial words is a community observation | Correct | Grove's detachable gallows (via Stolfi); Timm (2014) on lines starting with `y`, `o`, `d`, `s`; Pelling (2022); voynich.ninja thread 5644 (April 2026). |

## History of cryptography, texts and art history

| Claim in the reports | Verdict | Correct reference and difference |
|---|---|---|
| Progressive and autokey keying "documented from Cardano (1550) and Bellaso (1553)" | Partly correct | Cardano's autokey: *De subtilitate* (1550). Bellaso 1553 (*La cifra del Sig. Giovan Battista Bellaso*) is a polyalphabetic keyed by a phrase, not an autokey; his autokey is in *Il vero modo di scrivere in cifra* (1564). The progressive key is Trithemius' (*Polygraphia*, printed 1518). No progressive or autokey keying before 1440 in Europe was found. The reviewer's point stands: such keying is after the period. |
| Alberti (1460s), Trithemius (1518), Bellaso and Vigenère (16th c.), Bacon (1605) | Correct except Bacon | Alberti's *De componendis cifris* about 1466–67; Vigenère 1586. Bacon only alludes to the biliteral cipher in 1605 and describes it in *De augmentis scientiarum* (1623). This list is in `PROGRAM.md`. |
| Lavinde 1379; Mantua 1401 with vowel homophones | Largely correct | Gabriele de Lavinde's keys for Clement VII (1379), edited in Meister, *Die Geheimschrift im Dienste der päpstlichen Kurie* (1906). Mantua key for Simeone de Crema (1401) with several homophones per vowel. Pelling dates the family about 1395–1403 and disputes Kahn's reading of the homophones as a defence against frequency analysis. Nulls in Lavinde were not confirmed. |
| Fontana, about 1420–40, invented alphabets in illustrated technical books | Correct | Giovanni Fontana, *Bellicorum instrumentorum liber*, about 1420, Munich BSB Cod. icon. 242; captions begin in Latin and continue in a cipher of invented signs. |
| Bischoff's 1954 survey | Correct (content not checked) | B. Bischoff, "Übersicht über die nichtdiplomatischen Geheimschriften des Mittelalters", *MIÖG* 62 (1954), 1–27. |
| Al-Qalqashandi (1412), after Ibn ad-Durayhim: a letter replaced by letters whose numerical values sum to it (Kahn, ch. 2) | Correct; cite a different source | The *Ṣubḥ al-aʿshā* was completed in 1412 and follows Ibn ad-Durayhim (1312–1361), whose treatise describes this abjad-sum technique (m = 40 written as 10 + 30). Source: Mrayati, Meer Alam and at-Tayyan (eds.), *Arabic Origins of Cryptology*, vol. 3, pp. 69–70. That Kahn ch. 2 describes it was not confirmed. |
| Boccaccio's *Amorosa visione* (1340s), acrostic of over a thousand letters | Correct | Written 1342–43; the first letters of the terzine spell three sonnets, roughly 1,400 letters. |
| Verba ignota in the *Ars notoria* (13th–15th c.) and the *Liber iuratus* | Partly correct | *Ars notoria*: late 12th or early 13th century, with strings of unknown words in its prayers (Véronèse, *L'Ars notoria au Moyen Âge*, 2007). *Liber iuratus Honorii*: probably 13th century, first securely attested 1347; no source was found that it contains such strings. |
| Llull's letter notation for qualities and degrees in his medical works; wheels late 13th century | Correct, with a date nuance | *Liber principiorum medicinae* (1274–83) uses A–D for the four qualities and further letters for their degrees (M. Pereira, *Itinerari* 61/1, 2022). The rotating figures belong to 1290–1308. |
| Macer, the *Regimen Salernitanum* and *De balneis Puteolanis* are verse | Correct | All three are Latin verse. |
| Plant pictures compared with the north Italian alchemical herbals (Toresella, Segre Rutz) | Partly correct | Toresella made the comparison ("Gli erbari degli alchimisti", 1996). Segre Rutz wrote the standard study of the tradition (*Il giardino magico degli alchimisti*, 2000) but did not compare it with the Voynich manuscript. |
| Month names read as Occitan, Catalan or northern French | Partly correct | Occitan: Stolfi, Pelling. French: Toresella. Catalan appears only in forum discussion. |
| f116v and colour notes in German | Correct | Zandbergen, voynich.nu/origin.html. |
| Zodiac figures compared with south German calendars | Partly correct | Zandbergen compares them with zodiac cycles in south German manuscripts, not specifically calendars. |
| Architecture with north Italian or Alpine models | Correct | Swallowtail merlons; Zandbergen, origin.html. |
| Radiocarbon range 1404–1438 | Correct | University of Arizona, announced 2009–2011. Zandbergen's recalculation gives 1404–1435 at 95%. No peer-reviewed paper. |
| Positional letter forms: Hebrew finals, r rotunda, long and round s | Correct | Standard; cite Derolez, *The Palaeography of Gothic Manuscript Books* (2003). |

## Corrections that bear on a report's argument

- **Line-opening avoidance**: forerunner exists (above). It no longer counts as a new observation.
- **Hermes** (philology report): the codebook-of-numerals idea is not his; drop the attribution.
- **Greshko's tables** (contrarian report): implementations and spreadsheets are public on GitHub and Zenodo. If confirmed, Study 3's protocol decision 6, that the tables are not public, rests on a wrong premise.
- **Roman numerals** (information theory report): Peter Long via Tiltman, not Zandbergen.
- **Bellaso** (cryptology report): the misdating does not change the argument, because every progressive or autokey source postdates 1440.

Flo's Lobster
