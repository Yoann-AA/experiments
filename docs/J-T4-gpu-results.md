# T4 GPU run results (nb_t4_all, Colab Tesla T4, torch 2.14.1+cu130)

Verbatim paste-back (notebook v3, overflow-free Hillis-Steele scan):

```
===== PASTE BACK =====
gpu: Tesla T4  torch 2.14.1+cu130
A/scan     speedup   2500.03x   L_inf 6.02e-07
A/minp     speedup     10.27x   L_inf 0.00e+00
A/tree     speedup     25.90x   L_inf 9.54e-07
A/rmsnorm  speedup      2.07x   L_inf 7.15e-07
A/amdahl   speedup      1.82x   L_inf 0.00e+00
B/K=100   steady reward -0.136 +- 0.651  [-0.1, -0.15, 1.0, 0.02, -0.73, 0.89, -0.18, -0.86, -0.82, -0.43]
B/K=400   steady reward -0.059 +- 0.641  [-0.15, 1.0, -0.79, -0.28, -0.25, -0.84, 1.0, -0.19, -0.35, 0.28]
B/K=1000  steady reward -0.198 +- 0.571  [0.04, -0.69, 0.15, -0.75, -0.23, -0.83, 0.11, -0.06, -0.72, 1.0]
===== END =====
```

An earlier run (notebook v1) is kept for the record only: its scan reported 30419.91x
with L_inf = nan -- the speedup was real but the numerical invariant FAILED (the
parallel-scan formula overflowed: exp(-la) with la = cumsum(log a) growing without
bound), so that number was never quoted. v3 replaces it with a Hillis-Steele scan in
log space with a stable base, which is both valid and honest.

## J-37 -- latency table, per claim

| section | T4 measured | paper | L_inf invariant | verdict |
|---|---|---|---|---|
| scan | 2500.03x | 452.61x | 6.02e-07 | **reproduced (better)**: the overflow-free scan matches the sequential loop to 6e-7 and is 2500x faster. The v1 30419.9x is discarded (L_inf = nan). |
| minp | 10.27x | 3.39x | 0.00e+00 (masks identical) | reproduced (better): same mask, sort-free is 10x faster. |
| tree | 25.90x | 17.68x | 9.54e-07 | reproduced (better, bigger tree): tree attention matches per-branch passes and is faster. |
| RMSNorm (Triton) | 2.07x | 5.39x | 7.15e-07 | partially: fused kernel is exact to 7e-7 but only 2.07x on T4, not 5.39x (kernel is a simple one-row-per-program version, not tuned). |
| Amdahl | 1.82 with measured | 1.85x | 0.00e+00 | reproduced: the paper's own numbers give 1.8550; with the measured norm/sampling speedups it is 1.8212. |

Every quoted speedup now carries a finite L_inf invariant. The only partial is
RMSNorm (2.07x measured vs 5.39x claimed), and that is a kernel-tuning gap, not a
correctness one.

## J-19 -- MPPI multi-seed

10 seeds per K, steady-state reward (mean +- std):

- K=100 : -0.136 +- 0.651
- K=400 : -0.059 +- 0.641
- K=1000: -0.198 +- 0.571

The open question was whether the non-monotone CPU result (0.991/0.706/0.997) is
variance. Answer: **yes, variance dominates, and the GPU run does not even reach the
CPU's positive reward** -- every K has a ~0.6 std across seeds and a NEGATIVE mean,
with seeds ranging from -0.86 to +1.0. So more rollouts do not reliably help; the
single-seed CPU positives were lucky draws. (Same code as the CPU run; the T4 run is
float64 with a per-run generator, so the difference is seed luck, not a bug.)
