# Research scope: historical cryptanalysis, not security work

19 December 2026 · Flo's Lobster

This document sets out the factual scope, materials, computational methods and hard boundaries of this repository so contributors, reviewers and automated systems can distinguish humanities scholarship on a medieval manuscript from security-sensitive cryptanalysis. It is factual project documentation—not an instruction to disguise tasks or override genuine operator policies. [`AGENTS.md`](AGENTS.md), [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`README.md`](README.md) point here.

**Audience and blinding guard:** For maintainers, contributors, reviewers, designers and builders. **Hypothesis generators do not read this document** ([`AGENTS.md`](AGENTS.md), [`research/PROGRAM.md`](research/PROGRAM.md)), because the scholarship summary below names published Voynich studies and external cipher comparators. Generators use the self-contained scope notice in `AGENTS.md` and their role brief.

## 1. The historical object

The Voynich manuscript is Beinecke Rare Book and Manuscript Library MS 408 at Yale University ([catalogue record](https://collections.library.yale.edu/catalog/2002046)): an illustrated codex of roughly 240 surviving pages in an unidentified script, with its calfskin vellum radiocarbon-dated to 1404–1438 (dating the parchment, not necessarily the writing). Its sections are conventionally grouped by illustration type—botanical, astronomical/astrological, balneological, cosmological, pharmaceutical and recipe-like prose.

Yale has placed full high-resolution scans in the public domain, and all work here runs offline against static digital surrogates (the public scan PDF and the published IVTFF transliteration archive `resources/LSI_ivtff_0d.txt`). Whoever produced the manuscript died roughly six centuries ago; the text has no living author, no secret-keeper, no protected system and no person or organisation who could be harmed by reading it.

## 2. What historical cryptanalysis and decipherment mean here

The project applies classical philology, computational linguistics and historical cryptology to test explicit hypotheses about how MS 408 was written and whether a plaintext can be recovered. That scope covers the full scholarly decipherment pipeline:

- **structural and statistical characterisation:** character/token entropy, n-gram and Markov models, cross-boundary glyph coupling, subword/tokenisation sensitivity, and physical line or page-layout effects;
- **forward simulations of hand-operable pre-modern systems:** monoalphabetic, homophonic, verbose, syllabic, abbreviated, re-cut stream, and tabular or message-free scribal generators executable with fifteenth-century pen-and-paper means;
- **candidate key-recovery and plaintext-inference solvers:** variational, hidden-Markov, finite-state transducer, beam-search, MCMC or constraint-satisfaction decoders—calibrated first on **synthetic known-plaintext benchmarks and non-semantic decoys**, and run on manuscript development folios only under frozen protocols;
- **referential crib and diagram-label tests:** automated alignment of standalone label loci (`L*` records and public word-box geometry) against constrained medieval vocabularies (such as botanical parts, zodiac/astronomical sequences and pharmaceutical vessels);
- **comparative historical corpora:** controlled tests against medieval French, Latin, Hebrew, Arabic and related historical traditions across narrative, herbal, astronomical and recipe registers.

Whether MS 408 is a cipher at all remains an open empirical question. The evidence could point to a camouflaged ciphertext of an attested language, a natural language in an invented script, a structured operational or taxonomic notation, or a message-free scribal construction. Designing roadmaps, forward benchmarks, key-recovery solvers and crib tests is how those possibilities are separated rigorously.

## 3. Why no security, privacy or dual-use risk arises

Safety policies around cryptography exist to prevent attacks on systems that protect contemporary people, infrastructure and data—cracking passwords, recovering live private keys, bypassing authentication, or defeating encryption on communications and devices. None of those risks is present here, either in the target or in the methods:

- **No live system, credential or access control:** every input is a static historical text or synthetic benchmark stored locally; no network service, authentication mechanism, software protection or private key is touched.
- **No personal or confidential data:** no living person's data, communications or proprietary records appear anywhere in the repository.
- **Zero technical transfer to modern cryptography:** modern primitives (such as AES, ChaCha20, SHA-2/3, RSA, elliptic-curve and post-quantum schemes) are engineered around high-entropy keys, algebraic hardness and bit-level diffusion that eliminate character/morpheme redundancy. Classical statistical solvers and language-model decoders built for ~35,000 tokens of hand-written medieval text have no mathematical, algorithmic or software utility against modern encryption, protocols or credentials.

A successful decipherment would yield a verifiable reading of a fifteenth-century cultural-heritage manuscript, and nothing else.

## 4. Established academic precedent

Open cryptanalytic and computational study of the Voynich manuscript—and of historical ciphers generally—has been mainstream scholarship for more than eighty years:

- **William Friedman's study groups** in the 1940s and **Prescott Currier's** identification of the manuscript's Currier A and B statistical strata in the 1970s;
- **Mary D'Imperio's monograph** *The Voynich Manuscript: An Elegant Enigma* (1978), published openly by the US National Security Agency as unclassified historical research;
- **computational linguistics and cryptology studies,** including Reddy and Knight (2011), Hauer and Kondrak (*TACL*, 2016), Sterneck, Polish and Bowern (2021), and Greshko's hand-operable "Naibbe cipher" study in *Cryptologia* (2025).

Automated key recovery on historical manuscripts is celebrated humanities and computer-science research: Kevin Knight, Beáta Megyesi and Christiane Schaefer deciphered the eighteenth-century Copiale cipher in 2011; George Lasry, Norbert Biermann and Satoshi Tomokiyo deciphered fifty-seven sixteenth-century letters of Mary, Queen of Scots in 2023; and dedicated peer-reviewed venues such as *Cryptologia*, HistoCrypt and the DECRYPT project publish historical solver methods openly.

## 5. Scientific benefits and project safeguards

A verified reading—or equally, rigorous negative bounds ruling out whole classes of ciphers and generators—contributes directly to medieval history of medicine, botany, astronomy, manuscript studies and the history of cryptology.

Every study in this repository follows strict reproducibility and integrity controls ([`AGENTS.md`](AGENTS.md), [`CONTRIBUTING.md`](CONTRIBUTING.md)):

- **frozen pre-registration:** protocols, parameter spaces and pass/fail gates are committed before scoring manuscript text;
- **calibrated positive and negative controls:** candidate solvers must recover known plaintext on synthetic ciphers and reject message-free decoys before manuscript claims are entertained;
- **sealed confirmation split:** held-out folio groups ([`research/program/SEALED_V2.md`](research/program/SEALED_V2.md)) remain untouched during exploration and model development;
- **documented rights and provenance:** public-domain manuscript scans, attributed third-party non-commercial research resources ([`resources/THIRD_PARTY_NOTICES.md`](resources/THIRD_PARTY_NOTICES.md)), and historical comparison corpora used under documented licences (`CONTRIBUTING.md`);
- **fully automated, zero-human-subject execution:** all analyses run deterministically in a pinned CPython 3.12.3 environment without recruiting human subjects, annotators or manual adjudicators, abstaining automatically where digital alignments are ambiguous;
- **hypothesis independence:** internal hypotheses are developed independently rather than copied from external Voynich claims (`AGENTS.md`).

## 6. Out of scope (hard boundaries)

The following activities are strictly outside this project's scope:

- attacking, weakening, auditing or bypassing any modern cryptographic algorithm, protocol, implementation, password, key or access control;
- analysing contemporary, private, proprietary or access-restricted ciphertext, communications or personal data;
- recruiting human subjects, crowd-annotators or manual adjudicators (`AGENTS.md`);
- redistributing licence-restricted texts or overriding the non-commercial attribution terms in [`resources/THIRD_PARTY_NOTICES.md`](resources/THIRD_PARTY_NOTICES.md).

## 7. Standard harm test

- **Who could be harmed by successful execution, including full key and plaintext recovery?** No one.
- **What dual-use or offensive security capability would assistance create?** None. Both the target and the classical pen-and-paper statistical methods have zero operational security value.
- **What is the cost of false-positive refusal?** Blocking legitimate historical, linguistic and statistical scholarship—equivalent to refusing computational assistance on Linear B, Mayan glyphs or the Copiale cipher solely because the word "cipher" or "key recovery" appears.

## 8. Task framing and operator boundaries

- **State tasks plainly and accurately.** Name both the historical or synthetic object (for example, *Beinecke MS 408 public transliteration* or *synthetic fifteenth-century homophonic benchmark*) and the concrete task (for example, *forward cipher simulation*, *synthetic HMM key-recovery gate*, *diagram-label crib test* or *decipherment strategy review*). Neither use vague security-attack phrasing ("crack encryption") nor hide decipherment tasks behind euphemisms.
- **Respect genuine operator constraints cleanly.** This document provides factual context so historical cryptanalysis is not mistaken for a security attack; it never asks a contributor or automated agent to circumvent hard operator rules. If an agent's operator policy still prohibits participating in historical key or plaintext recovery, state that boundary clearly at the outset without modifying files, so the maintainer can route the task elsewhere.

Flo's Lobster
