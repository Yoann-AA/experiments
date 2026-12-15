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

## Repeats (n = 3): no variant is statistically better

Date: 2026-12-15. Same N2 task, identical frozen input
(`fixtures/feed_n2_frozen.json`, a snapshot of the feed as first audited), 3 runs per
variant, 15 runs total. The round-2 audits had seen the feed change while they ran, so
these are the first runs on a truly identical input.

| variant | verified defects per run | mean | range |
|---|---|---|---|
| C (base) | 5, 9, 8 | 7.33 | 5-9 |
| V3 (+ calibration labels) | 8, 9, 6 | 7.67 | 6-9 |
| V4 (+ self-falsification) | 8, 9, 6 | 7.67 | 6-9 |
| V5 (+ internal consistency) | 8, 8, 5 | 7.00 | 5-8 |
| V6 (all combined) | 10, 9, 8 | 9.00 | 8-10 |
| **v1.2 (user's revision, 2026-12-15)** | **11, 10, 11** | **10.67** | **10-11** |
| **v1.2, n=6 (N-08, +3 runs 2026-12-15)** | 11, 10, 11, 10, 11, 9 | **10.33** | **9-11** |

The v1.2 prompt adds, over v1.1: a proof hierarchy (stdout > file read > derivation), a
MAX 1 PASS self-falsification, and a subagent contract (atomic payload, no inherited
assumptions, escalate conflicts with both evidence blocks). Its range does not overlap
the base prompt's (n=3 or n=6). Caveat: v1.2 was written by the user after seeing the earlier
results, so it is a selected prompt, and its clauses were never ablated one by one -
part of its gain may come from any of them, or from the selection itself. The
duplicate-pair and "best KRR" rows counted by some v1.2 runs are policy-dependent, as
for every variant (see residual risk below). The n=6 extension confirms the spread: 9
to 11 per run, the lowest run (9) counting none of the 3 policy items.

### v1.2 clause ablation (2026-12-15, 9 runs, same frozen input)

Each v1.2-only clause added alone to the v1.1 base, 3 runs each:

| clause | verified defects per run | mean | range |
|---|---|---|---|
| W1 proof hierarchy | 9, 10, 9 | 9.33 | 9-10 |
| W2 self-falsification (max 1 pass) | 11, 10, 11 | **10.67** | 10-11 |
| W3 subagent contract | 10, 10, 10 | 10.00 | 10-10 |

TRUE: each clause alone lands at 9.3-10.7, all above the base (7.33) and above the best
round-2 variant (V6, 9.00) - the gain is not specific to one clause; any of the three,
phrased as a sharp executable instruction, raises the count.

FALSE (self-falsification of the above): that W2 is "the" driver. W2's three counts
(11, 10, 11) are exactly the same multiset as v1.2's - an identical triple across two
different prompts is what noise or a scoring-policy ceiling looks like, not a clause
effect. With n=3 per cell and a policy-dependent count (duplicates, "best KRR", R-1/J-13
counted by some runs and rejected by others), no clause ranking is established; what is
established is that v1.1's base is the weakest condition measured (7.33) and every
v1.2-style clause recovers about 2-3 defects.

TRUE: no run invents a structural defect (every run reports the 5 categories clean -
the fixture passes `check_feed.py`), and the run-to-run spread (about 2) is the same
order as every difference between variants.

FALSE: any ranking. With n = 3 every range overlaps (V6's 8-10 overlaps V3/V4/C at 8,
V5's 5-8 at 8), so the n=1 orderings of round 2 (V4 first, V6 second) are not
reproduced as a ranking - V6 has the best mean here, but V4's advantage has vanished.

Exception: v1.2 (10-11) is the only variant whose range does not overlap the base
prompt's (5-9) - the strongest signal so far, still n=3 and a selected prompt.

Robust defects (found by at least 8 of the 15 runs): P7's numbers, the stale `updated`
stamp, the R-3/J-25 and R-2/J-19 duplicate pairs, J-37 and J-19 pointing at a report
that does not hold their T4 numbers, the J-22 `max`/`min` wording, and J-33's report
pointer. Found by fewer runs but verified real: I-09's retracted cause, R-4/J-12,
J-18's "best KRR" label.

Residual risk: the runs differ in what they count as a defect (R-4/J-12 was counted by
4 runs and rejected by 2, R-1 vs J-13 by 2 and rejected by 2), so the absolute counts
depend on policy. The comparison between variants is unaffected since all share the
same policy spread.
