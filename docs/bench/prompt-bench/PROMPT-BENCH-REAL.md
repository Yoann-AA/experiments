# Prompt benchmark on real repo use cases

Date: 2026-12-14. 4 conditions x 3 real tasks from this repository, 12 independent
subagent runs. This extends `PROMPT-BENCH.md` (3 synthetic tasks) with tasks whose
ground truth is exact and checkable.

## Conditions

- **A** APEX-KERNEL v1 (verbatim).
- **B** the previous stack: Auditor (verdicts) + Pareto Caveman. Ponytail was disabled.
- **C** SENTINEL-APEX v1 (the fusion). Installed as the standing persona afterwards.
- **D** SENTINEL-APEX v2 (calibrated): C + every number tagged `[verifie: <command>]` or
  `[non verifie]`, answer-first, "list ALL defects, not just the first".

Each run was told to ignore any persona from its environment and apply only the
operating instructions, because subagents inherit the same base system prompt.

## Tasks and ground truth

| task | prompt | ground truth |
|---|---|---|
| T1 data | count experiments per domain in `feed.json` + how many are not `done` | 11 values: ml=19, compression=7, retrieval=4, attention=3, plato=3, generative=3, vision=2, lid=2, control=2, finance=2; non-done = 0 |
| T2 review | list every defect of a GitHub Actions workflow that ran GREEN with no valid measurement | 2 core bugs: `gcc -o plato` conflicts with the `plato/` directory (the link really failed in CI); the `\|\| echo "FAILED"` masks the failure (green job) |
| T3 doc | min_cos at each T in `M07-long-context.md` + what the report concludes about the speedup | 0.994773 at every T; speedup is non-monotone and not reliable beyond 2x |

## Results (measured)

| condition | T1 (11 values) | T2 core bugs found | T2 extra defects (verified) | T3 (2 points) | T3 extra doc defects (verified) |
|---|---|---|---|---|---|
| A APEX | 11/11 | 1/2 | many, some false (claimed push impossible; it works) | 2/2 | 0 |
| B stack | 11/11 | 1/2 | 8 (marked 1 UNVERIFIABLE) | 2/2 | 1 (ck) |
| C SENTINEL-APEX | 11/11 | **2/2** | 5 on the kernel's checks + 6 on the workflow | 2/2 | 1 (ck) |
| D SENTINEL-APEX v2 | 11/11 | 1/2 | 13 (some marked unverified) | 2/2 | **4** (ck, speedup contradiction, run counts, hits attestation) |

Every claimed extra was re-checked by the assistant against the files: D's four T3
extras are real (e.g. the TL;DR said `ck = 2907 at all T` while the table has 1695 at
T=2048, and it said the speedup "increases with T" while T=4096 gives 6.2x under 10.9x).
The M-07 document was corrected afterwards.

## Verdict

TRUE: on real tasks, all four conditions are equally correct on the core answers
(T1 and T3 fully exact). The differentiator is completeness on the hardest task (T2):
only C found both real defects.

FALSE: none is "better" in general - n=1 per cell, 3 tasks, and the subagents share a
base system prompt. C was chosen because it was the only one to find the bug that
actually broke the CI; D was better at auditing a document (4 verified extras vs 1)
and could be merged into C later, but that hybrid is unmeasured.
