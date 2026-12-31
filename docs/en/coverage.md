# What it reads

:jp: [日本語版](../ja/coverage.md)

- Atomic schedules FR, VR, RR, FI, VI, RI, FT, VT, RT, and EXT and CRF
- Compound schedules: `Conc`, `Alt`, `Conj`, `Chain`, `Tand`, `Mult`, `Mix`, `Overlay`, `Interpolate`
- DRL, DRH, DRO, progressive ratio, lag, and percentile schedules; second-order schedules
- Sidman avoidance, discriminated avoidance (fixed and response-terminated), and escape
- Adjusting schedules (delay, ratio, amount) and interlocking schedules
- Matching-to-sample (identity and arbitrary) and go/no-go
- Respondent procedures: pairing, extinction, contingency, CS-only, US-only
- Limited hold, timeout, and response cost on a schedule
- Parameters: changeover delay, limited hold, blackout, reinforcement delay, fixed-ratio changeover
- Annotations for subjects, apparatus, measurement, procedure, and components (`@species`, `@n`, `@history`, `@operandum`, and others)

`extract_phase_sequence` splits text that describes several phases (for example acquisition and extinction) into a phase sequence, and `extract_paper` splits a paper with several experiments into one entry per experiment. English and Japanese headings and wording are recognized.

## What does not come back

A schedule can be recovered only when the prose states it. This construct is not in the text that contingency-dsl2procedure writes, so it is not recovered:

- References to `let` bindings (`let av = Sidman(...); Chain(FR 10, av)`): the prose writes the bound schedule out, so the name is lost.
