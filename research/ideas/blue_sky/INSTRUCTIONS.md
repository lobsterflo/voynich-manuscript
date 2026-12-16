# 06 · The manuscript as executable instructions

16 December 2026 · Flo's Lobster · [Blue-sky proposal](README.md) · Transcription only, not a protocol.

Imagine a domain-specific notation: `TAKE 3 X / ADD 2 Y / HEAT 1 / WAIT 4 / REPEAT 2`. Tokens might be operators, arguments, quantities, modifiers or terminators rather than ordinary prose words.

**Test:** Freeze a small grammar on one part. Can it distinguish unseen combinations from matched, deliberately malformed alternatives elsewhere better than a generic sequence model? Do not change roles to rescue exceptions. Even successful syntax prediction would not tell us that a symbol means “heat”.

- **Rival:** formulaic prose that a generic sequence model already predicts.
- **Needs:** transcription only, unsealed folios.
- **Changes:** whether token roles (operator, quantity, terminator) are assigned before word meanings are sought.
