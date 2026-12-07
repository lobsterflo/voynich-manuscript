# Design note: a multi-agent hypothesis program

2026-12-07 — Flo's Lobster (main session), at the maintainer's request. Status: **design only.** Nothing described here has been run. A pilot round needs its own frozen protocol and the maintainer's approval.

## Purpose

So far each study has started from a hypothesis that either the maintainer or one independent agent supplied (`ideas/HYPOTHESES.md`). This note describes a program that generates, screens, tests and records hypotheses in rounds, with several agents working in separate roles. It serves the project's aim of deciphering or translating the manuscript in two ways:

- it widens the set of encoding mechanisms considered beyond the ones we thought of;
- it keeps the evidence standard the studies already follow.

The program is deliberately two-sided. Some hypotheses are written forwards: from a plausible maker and the means available to them, before 1440, to a procedure. Others are written backwards: from the measured facts to the simplest procedure that produces them. Hypotheses from both sides are tested on the same bench.

## Rules carried over unchanged

Everything in `CONTRIBUTING.md` applies:

- frozen protocols committed before computing;
- the append-only log, one checkpoint per completed study or round;
- read-only validators and byte-identical reruns in the pinned environment;
- raw downloads kept outside the repository;
- no raw transcription bodies or corpus passages in outputs.

Two further rules follow from the maintainer's instructions:

1. **Independence from published Voynich theories.** Generator agents get no web access and are not given anyone's proposed solution. Historical cipher practice is allowed; Voynich-specific claims are not. The critic may check dates and the existence of historical practices, and nothing else.
2. **Hand-operability.** Every mechanism must be something one person could carry out with pen, parchment and, at most, a few tables, a wheel or a memorised text, over a book of about 35,000 tokens.

## Roles

No agent both proposes a hypothesis and judges it.

| Role | Task | Sees | Does not see |
|---|---|---|---|
| Blind generator | Writes hypothesis cards from a persona | Persona brief; physical description of the manuscript (sections, page count, layout, glyph inventory size); the period knowledge list | Our measurements, other cards, the registry, the web |
| Informed generator | Writes cards from a persona or backwards from the facts | As blind, plus the constraints ledger | Other cards in the same round, the web |
| Critic and historian | Accepts, merges or rejects cards against fixed criteria | Cards, ledger, registry, period knowledge list; web for dating practices only | Nothing withheld, but it writes no hypotheses |
| Designer | Turns an accepted card into a frozen protocol with predictions | Card, ledger, bench documentation | Other cards' results in the same round |
| Builder | Implements the generator and fixtures, runs the bench | Frozen protocol, bench code | The card's predictions (to avoid tuning towards them) |
| Verifier | Reviews code, reruns a sample, checks results against the protocol | Protocol, code, raw results | The designer's interpretation |
| Controller | Runs rounds, keeps the ledger and registry, writes the round report, stays within budget | Everything | — |

Builder and verifier are separate agents. The K2 fallback bug found in Study 3 (`simulation/REPORT.md`) is the kind of error a verifier who has not seen the expected results catches.

## Hypothesis cards

Each card is a short structured record, not an essay. The registry keeps every card, including rejected ones, so the number of hypotheses tried is always known.

- **ID, round, origin:** persona or backward reasoning; blind or informed.
- **Mechanism:** step-by-step procedure as the scribe would carry it out, precise enough to implement without guessing.
- **Materials:** tables, wheels, key texts, and how large each is.
- **Effort:** estimated time per token, and total hours for the book.
- **Plaintext:** language, and what the illustrated sections would then contain.
- **Free parameters:** listed with ranges. Fewer is better and is scored.
- **Predictions:** for every ledger entry, matches / does not match / unsure. Written before testing.
- **Kill condition:** the observation that would rule it out.
- **Nearest registry entries:** and why this card differs from them.

## Generating hypotheses

### Forward personas

Each persona is an educated person active before about 1440 (the parchment radiocarbon range is 1404–1438). Each one is asked: "Design a secret writing system you would use by hand for a whole illustrated book." Suggested first set:

- a university-trained physician from Paris or Montpellier;
- a chancery clerk who knows diplomatic letter ciphers and nomenclators;
- a monk trained in Latin abbreviation and Tironian notes;
- an astrologer who works with tables and volvelles;
- a scholar who knows Llull's combinatorial wheels;
- a merchant who thinks in tallies and accounts;
- an alchemist with a private symbol vocabulary;
- someone who wants a book that only looks meaningful.

The last persona keeps nonsemantic explanations in the program on equal terms.

### Backward reasoning

"Here are the facts in the ledger. Design the simplest hand procedure that produces all of them. Then design a second one that works in a completely different way." Asking for two dissimilar answers counters the tendency to stop at the first fit.

### Period knowledge list

The critic maintains a short list of practices and tools available before 1440, and of those that are not, with dates checked against standard histories. Generators receive it. Initial entries, to be checked before the pilot:

- **Available:**
  - simple substitution with nulls and homophones (Italian chancery ciphers around 1400);
  - nomenclators;
  - Latin scribal abbreviation;
  - Tironian notes;
  - Llull's wheels (late 13th century);
  - volvelles;
  - memory arts;
  - Roman and Hindu–Arabic numerals.
- **Not yet available:**
  - Alberti's cipher disc (1460s);
  - Trithemius' tabula recta (printed 1518);
  - Bellaso's and Vigenère's keyed polyalphabetics (16th century);
  - Bacon's biliteral cipher (1605).

### Diversity controls

- Forced constraints, one per generator, for example:
  - the system must fit on one wax tablet;
  - the key must be a text the scribe knows by heart;
  - the scribe never looks anything up mid-line;
  - the plaintext must not be French.
- No two generators in a round share a persona and constraint.
- The critic merges near-duplicates, and the registry shows when a family keeps recurring.

## Triage

The critic scores each card on five criteria and records the score in the registry:

1. **Period:** uses only listed or verifiable pre-1440 means.
2. **Hand effort:** under about 30 seconds per token on average, so around 300 hours for the book. This is a guideline. A card above it needs a reason.
3. **Novelty:** not covered by a registry entry or an existing Study 3 family.
4. **Testability:** compiles to a generator for the bench, or to a specific new measurement.
5. **Ledger fit:** the card's own predictions do not contradict established facts. If they do, it is rejected now, at no compute cost.

At most three cards per round go forward. That keeps the multiplicity count small and the compute bounded.

## Testing

The Study 3 bench (`simulation/`) is the common test: generator → Voynich-sized output → the 19 held-out components and the fit statistics. There are two tiers.

- **Screen:**
  - plaintexts: French plus one comparator;
  - 3 replicates and a small parameter grid;
  - only the components that best separated families in Study 3. They are chosen from Study 3's results and frozen in the pilot protocol before any card is screened.
- **Full:** the complete Study 3 grid for that family, all five languages, 10 replicates.

Each tested card becomes a study directory (`PROTOCOL.md`, `run.py`, `validate.py`, `REPORT.md`, `results.json`), exactly like the existing studies.

## Multiplicity and the sealed holdout

Testing many hypotheses against the same statistics produces chance fits. Three measures address this.

1. The registry records every card tried, and round reports state the denominator.
2. The predictions are written before testing and compared with the results.
3. **A sealed folio set.** Before the pilot, a fixed random subset of about 20% of folios is drawn with a published seed. The draw is stratified by Currier language and quire, and the list is committed as a hash only. Screening and full tests use the remaining folios. A hypothesis that passes the full tier gets one confirmation run on the sealed folios. A pass there is the only route to a claim.

Earlier studies used every folio, so the sealed set is not pristine. It is protected only against tuning by this program. Removing 20% of the text widens the Voynich confidence intervals, so the screening thresholds must be recalibrated on the reduced set. Both points go in the pilot protocol.

## The ledger and registry

All program files live under `research/program/`:

- **`LEDGER.md` (the constraints ledger).** One line per established fact, with its checkpoint, the statistic, and its value with confidence interval. Facts are added only from completed, validated studies. Entries are never deleted; superseded ones are marked.
- **`REGISTRY.md`.** Every card with its status: proposed, rejected (reason), screened, tested, confirmed, killed.
- **`rounds/NN/`.** Cards, triage, protocols and the round report.

Initial ledger entries, taken from the checkpoint map in `README.md` and to be checked against each report when the ledger is created:

- Word construction is rigid, and Currier A and B build words identically (checkpoints 25, 30).
- The edge coupling from a token's last component to the next token's first is A 0.082, B 0.208. French gives 0.064 at word level and 0.539 at letter level (checkpoint 24). It is uneven across quires (checkpoint 21).
- Edge coupling vanishes across line breaks. Line effects are confined to line edges (checkpoint 27).
- Whole-token order gain is weak. There is no avoidance of repeated adjacent tokens (checkpoint 25).
- There is a small distance-2 memory not mediated by the intervening token. Lines cohere beyond neighbours. In B, similarity skips the adjacent token. Run-length signatures are absent (checkpoint 28).
- Token endings are self-delimiting. A boundary signature is present in B, at about half strength in A (checkpoint 29).
- There is no page counter acting on glyphs and no periodic key block. A and B differ only between words (checkpoint 30).
- Whole-word monoalphabetic substitution of historical French fails the predeclared criterion (checkpoint 19).
- Study 3 results, once validated (checkpoint 32).

## Human gates and autonomy

- **Pilot and first rounds.** The maintainer approves:
  - the persona and constraint list before generation;
  - the triage result before any protocol is frozen;
  - each round report before it is logged.
- **Later rounds**, if the pilot runs cleanly: approval per round only, given the round's plan and budget.
- **Always manual:** any claim of a decipherment, any change to the sealed set, and any change to the rules in this note.

## Running it

A round maps onto a Claude Code workflow script with these phases:

1. generate (generators in parallel);
2. triage (critic);
3. design (one designer per accepted card);
4. build and screen;
5. verify;
6. report (controller).

A pilot round uses about 15 agents: eight generators, one critic, three designers or builders, three verifiers, and the controller. That is above the session's default workflow size, so the maintainer has to raise the limit or opt in explicitly.

Compute, not agents, is the bottleneck. The full Study 3 grid took several hours on one laptop, and memory limited it to six workers. The screen tier is there so that only a few cards reach the full grid. Remote machines would let rounds run in parallel.

## Expected failure modes

| Failure | Countermeasure |
|---|---|
| Anachronistic mechanisms | Period knowledge list; critic checks dates |
| All generators converge on one family | Distinct persona–constraint pairs; registry shows recurrence |
| Plausible prose with no implementable procedure | Card format requires a step-by-step mechanism; builder rejects ambiguity back to the designer |
| Tuning towards the predictions | Builder does not see predictions; predictions frozen before the run |
| Chance fits across many hypotheses | Denominator in the registry; sealed folio confirmation |
| Agent summaries overstating results | Verifier reads raw results; the controller's report cites `results.json` values |
| Drift from the project's independence rule | No web for generators; no published theories in any brief |

## Pilot round (proposed)

Start the pilot after Study 3 is reported and validated.

1. Commit `research/program/` with the ledger, an empty registry, the period knowledge list and the sealed folio hash.
2. Freeze the screen-tier components from Study 3's results.
3. Generate with eight forward personas (four blind, four informed) and two backward generators.
4. Run triage and keep at most three cards.
5. Design, build, screen and verify those cards.
6. Write a round report and log checkpoint.

**Pilot success criterion.** At least one accepted card describes a mechanism that no Study 3 family already covers, and the pipeline runs end to end with the verifier passing. Whether any card fits the manuscript is not the success criterion for the pilot.
