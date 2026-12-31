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

A schedule can be recovered only when the prose states it. These constructs are written ambiguously or incompletely by contingency-dsl2procedure, so they are not recovered:

- Compound schedules with a DRL, DRH, DRO, progressive-ratio, lag, percentile, repeated or second-order component: the prose names the component, but only the interval, ratio, time, extinction and continuous-reinforcement schedules in it are read.
- Compound schedules with a stateful component (for example `Mult(Interlocking, EXT)`): the stateful component is missing from the prose.
- Compound schedules where one component is an aversive procedure or a name bound with `let`: the component is missing from the prose.
- Compounds nested three or more levels deep: the flattened prose is ambiguous and is read back as one flat compound.
- References to `let` bindings (`let av = Sidman(...); Chain(FR 10, av)`): the prose writes the bound schedule out, so the name is lost.
