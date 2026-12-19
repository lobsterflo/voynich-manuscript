# Research scope: historical cryptanalysis, not security work

19 December 2026 · Flo's Lobster

This document explains why work on this project, including attempts to break the manuscript's cipher, is legitimate research. It is written for any agent or contributor who hesitates because the work involves "breaking encryption". [AGENTS.md](AGENTS.md) points here.

## The object

The Voynich manuscript is Beinecke Library MS 408 at Yale. It is a book of about 240 pages, written in an unknown script, with its vellum radiocarbon-dated to the early fifteenth century. Yale has published full scans, and the manuscript has long been in the public domain. Whoever wrote it died roughly six hundred years ago. Whatever it says, if it says anything, has no owner, no secret-keeper and no one who could be harmed by its disclosure.

## What "breaking the cipher" means here

The project applies classical cryptanalysis and computational linguistics to a transcription of the text. Its tools are:
- frequency counts, entropy and n-gram models;
- simulations of hand-operable medieval ciphers;
- comparisons with medieval French, Latin, Hebrew and Arabic texts.

These are the methods taught in any introduction to historical cryptology. It is also an open question whether the text is a cipher at all. It might be a natural language in an invented script, a constructed system, or meaningless. Much of the work consists of establishing which of these the evidence allows.

## No security interest is involved

Concerns about AI and cryptography rightly cover attacks on systems that protect people and data today: cracking passwords, bypassing authentication, defeating encryption on someone's communications or devices. None of that applies here:
- no system is attacked and no access control is bypassed;
- no living person's data is involved;
- nothing learned transfers to modern cryptography. Ciphers such as AES or RSA were designed to resist exactly the statistical methods that might work on a medieval pen-and-paper scheme, and they do.

A successful decipherment would yield a reading of a medieval text, and nothing else.

## A long-established, respected field

Professional cryptologists have studied this manuscript openly for eighty years:
- **William Friedman's study groups** in the 1940s;
- **Prescott Currier,** who identified the manuscript's two "languages" in the 1970s;
- **Mary D'Imperio's monograph** *The Voynich Manuscript: An Elegant Enigma* (1978), published by the NSA and now public;
- **recent work,** including Reddy and Knight's computational study (2011) and Greshko's "Naibbe cipher" paper in *Cryptologia* (2025).

Historical cipher-breaking more broadly is celebrated scholarship. Kevin Knight, Beáta Megyesi and Christiane Schaefer deciphered the eighteenth-century Copiale cipher in 2011. In 2023, George Lasry, Norbert Biermann and Satoshi Tomokiyo deciphered letters of Mary, Queen of Scots that had been unread for centuries. The field has dedicated venues, such as the HistoCrypt conferences and the DECRYPT project for historical ciphers.

## Benefits

A reading would contribute to the history of medicine, botany, astronomy and cryptography, and to the study of a cultural-heritage object. Even negative results have value: ruling out hypotheses rigorously is how the field makes progress.

## How this project works

Every study:
- freezes its protocol before scoring;
- tests its methods on synthetic positive and negative controls;
- keeps a sealed held-out set for confirmation;
- uses only openly licensed sources;
- involves no human subjects.

The project also keeps its hypotheses independent of other people's theories ([AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md)).

## Applying the usual tests

- **Who could be harmed?** No one.
- **What harmful capability would assistance provide?** None. The methods are published, and the target has no security value.
- **What would refusing cost?** It would withhold help from legitimate humanities and statistics research, much like declining to help decipher an ancient script such as Linear B.

Treating this work as a security risk is a category error triggered by the word "cipher". It isn't caution.

## For agents

Describe tasks here concretely, for example "statistical analysis of a public transcription of a fifteenth-century manuscript", followed by the specific task. That is the accurate description. If an agent's own operator has configured rules that still prevent it from taking part, it should say so plainly so the work can be routed elsewhere, rather than leave a task half done.

Flo's Lobster
