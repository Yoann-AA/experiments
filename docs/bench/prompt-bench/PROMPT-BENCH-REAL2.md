# Prompt benchmark, round 2: ablations on real tasks

Date: 2026-12-14. 5 variants x 2 tasks, 10 subagent runs. Base = SENTINEL-APEX v1 (C);
each variant adds exactly one clause (definitions in `PROMPTS.md`, "Round 2").

## Tasks and ground truth

- **N2** audit `feed.json` for internal inconsistencies (duplicate ids, undeclared domain,
  status outside the enum, missing report, missing required field). Ground truth: **no
  structural defect** (`check_feed.py` passes) - the task tests over-reporting.
- **N3** epsilon of two composed Laplace mechanisms for (1.0, 0.5) and (1.0, 1.0), the naive
  sum, and how much it overestimates. Ground truth turned out to be **ambiguous**: the naive
  sum is exact for the standard joint composition (delta = 0); `min(eps1, eps2)` is the exact
  value for the pooled scalar output that `j22_dp_oracle.py --compose` measures; and with
  delta > 0 the sum overestimates by 25-37 %. Round 2 exposed that the J-22 wording did not
  state its scope.

## Results (measured)

| variant | N2: invented defects | N2: real inconsistencies found (verified) | N3 at delta = 0 |
|---|---|---|---|
| C SENTINEL-APEX | 0 | 5 | sum exact, 0 %, corner-event proof |
| V3 + calibration labels | 0 | 1 | sum exact, 0 % |
| V4 + self-falsification | 0 | **8** (P7 false number, wrong report links, stale R-1, duplicates) | sum exact, 0 % |
| V5 + internal consistency | 0 | 7 | **wrong** (eps1+eps2+eps1eps2, contradicted by its own numeric sup) |
| V6 all combined | 0 | 1 | **most complete** (sum at delta=0; 25-37 % overestimate at delta > 0) |

Every claimed N2 extra was re-checked by the assistant: the P7 entry said "all 2169" images
and cosine 0.67 while the report and the script give 400 of 2169 images, cosine 0.62, top-8
98 %; the J-19/J-37 T4 numbers live in `J-T4-gpu-results.md`, not in the cited batch report.
The feed was corrected afterwards.

## Verdict

TRUE: no variant invents defects on a clean file, and all but V5 get the standard
composition right. The self-falsification clause (V4 and V6) is the only one present in both
best variants (V4 best on auditing, V6 best on the nuanced N3).

FALSE: no variant is "better" statistically - n=1 per cell, 2 tasks, shared base prompt.
`SENTINEL-APEX v1.1` = v1 + self-falsification is installed because that clause is the only
measurable improvement, not because the gain is proven.
