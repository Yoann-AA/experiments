# Compendium - bahira/experiments

> Genere le 2026-12-15 11:45 UTC par `tools/build_compendium.py` depuis `docs/feed.json`
> (source de verite). Chaque entree du catalogue renvoie a son rapport de
> preuve dans `docs/`. Le detail du roadmap est dans `docs/MUST-HAVES.md`.

## 1. Ce que c'est

Un corpus d'experiences scientifiques et d'ingenierie - attention XPv4, compression
XENO, transfert latent Plato, retrieval, ML - reproduites et mesurees, plus un codec
de poids XENO et son banc contre zstd/lzma/ZipNN. Rien n'est affirme : chaque chiffre
vient d'un run, d'un fichier lu ou d'une derivation exacte, et pointe vers son rapport.

## 2. Methode et regles

- Un item n'est « fait » que **mesure** : un chiffre, une commande, une preuve.
- Un speedup n'est cite qu'avec son invariant ; une optimisation n'est adoptee
  qu'apres mesure avant/apres repetee.
- Les resultats negatifs sont conserves.
- Les runs lourds tournent sur GitHub Actions ; le bot re-committe les sorties.

## 3. Ou on en est

- **87 experiences** dans le feed, 10 domaines, check_feed vert.
- Roadmap MUST-HAVES **TOP 10 / TOP 25 / TOP 50 : tous clos** (2026-12-15).
- Issues GitHub : **aucune ouverte** (#1 et #16 fermees).
- Le seul item de suivi local restant est `I-01` (compte OpenReview) : action humaine.

| domaine | experiences |
|---|---:|
| compression | 10 |
| attention | 13 |
| plato | 7 |
| lid | 3 |
| control | 2 |
| finance | 2 |
| vision | 3 |
| generative | 3 |
| retrieval | 10 |
| ml | 34 |

## 4. Catalogue des experiences (par domaine)

### compression (10)

- **I-02** - XENO BF16 vs zstd/lzma on Qwen2.5-0.5B. *ratio 0.6664 (bit-exact)*. 
  169 tensors, 987.9 MB. zstd-19 0.7714, lzma-9 0.7078. XENO ~76-107x faster. opt-125m (M-50, M50-opt125m.md): bf16 payload XENO 0.6673 vs zstd 0.7736 vs lzma 0.7109 (the bf16 ratios generalize across models); raw fp16 payload XENO 1.0007 vs zstd 0.9189 -- the codec is bf16-specific.
  Preuve : `docs/I-02-safetensors-result.md` (2026-12-10).
- **I-03** - E=0 / degenerate buckets. *bit-exact, floor 0.5031*. 
  All-zero, constant, two-symbol, uniform blocks: no crash, exact roundtrip.
  Preuve : `docs/I-03-e0-edge-cases.md` (2026-12-10).
- **I-04** - ZipNN baseline (same checkpoint). *ratio 0.6661 @ 296 MB/s*. 
  Ties XENO on ratio and is ~5.6x faster. XENO does not dominate ZipNN.
  Preuve : `docs/I-04-zipnn-result.md` (2026-12-10).
- **M-23** - XENO vs ZipNN on LFM3-1.7B (Llama-3 substituted). *XENO 0.6651 vs lzma 0.7043, ZipNN 0.7125, zstd-19 0.7720 (raw 3457.2 MB)*. 
  Same checkpoint, same tensor selection. XENO roundtrip bit-exact, 566.7 MB/s vs 274.2 MB/s for ZipNN (official wheel 0.1.1, zstd+bg4, no delta). XENO ratio stable across models: 0.6664 (Qwen2.5-0.5B), 0.6673 (opt-125m bf16), 0.6651 (LFM3-1.7B). Llama-3 substituted: HF access denied without the Meta license.
  Preuve : `docs/LFM3-xeno-vs-zipnn.md` (2026-12-15).
- **E8** - Is the XENO bf16 ratio ~2/3 a property of the format or of LLM weights?. *bf16 payloads dense 0.629-0.686 (LLM range 0.6651-0.6673); raw fp16 dense 0.964-1.0005; structured 0.5031-0.5103; small high-entropy 1.2991; resnet18 all 21 weights 0.6725*. 
  Same codec rules as e07 on non-LLM sources. bf16 (f32-rounded) and fp16->bf16 agree to 0.0009 on all 8 shared sources: gaussian 0.6622, lowrank 0.6670, tiny noise 0.6624-0.6625, resnet18 activations 0.658-0.686, and all 21 resnet18 weight tensors aggregated 0.6725 (23.36 MB, zstd 0.7660) - the 1.2991 conv1 inflation is a small-tensor header effect. The ~2/3 invariance is a property of the bf16 payload (shared-exponent redundancy), not of trained weights. Raw fp16 (out-of-design format, bits through the uint16 codec): XENO 1.0005 on dense synthetic sources vs zstd 0.54-0.92 - XENO does not compress fp16, consistent with M50 opt-125m 1.0007. NOT universal: structured data hits the 0.5031 floor (zstd 0.0138 on one-hot). 28 rows, 3 dtypes, 0.02-23.36 MB. N-09 analytic model (xeno_cross.h read): ratio = P*(0.5 + H/16 + 0.0031 + 1.5*P_exc), H = exponent-code entropy; predicts all 11 original sources within 0.0011 (H 2.54 gaussian, 2.01 uniform, 0 constant; padding P=1.741 explains 1.2991; format bound 0.751) - the 2/3 is now derived, not only observed.
  Preuve : `docs/E8-ratio-invariance.md` (2026-12-15).
- **I-06** - L3 vs DRAM honest measurement. *compressed paths ALU-bound*. 
  XENO decompress flat ~0.4 GB/s while raw falls 5.81->2.99 GB/s (L3->DRAM). '1.05-1.27x' NOT confirmed on this CPU.
  Preuve : `docs/I-06-l3-vs-dram-result.md` (2026-12-10).
- **G1** - ZipNN roundtrip bit-exact?. *bit-exact on official wheel 0.1.1 (4 dtypes + weight matrix)*. 
  On the mingw build (0.5.4) the roundtrip was NOT bit-exact: 75% of bytes differed and u16 reads were inconsistent -> unsafe decompress buffer. With the official wheel (zipnn 0.1.1, pip --only-binary) the roundtrip is bit-exact for float32, float16, uint8, int16 and a weight-like matrix (ratios 1.17-3.06). The old verdict was a build problem, not ZipNN.
  Preuve : `docs/G1-zipnn-roundtrip.md` (2026-12-10).
- **G2-G4** - Fair 1-thread throughput + N-run stats. *xeno 46 < zipnn 103 ~ zstd3 109 MB/s*. 
  Ratios deterministic & cross-checked. Huge run variance (turbo/throttle).
  Preuve : `docs/G2-G4-fair-thread-stats.md` (2026-12-10).
- **J-05** - XENO-SHANNON-RD (RD frontier). *0 points below Shannon, gap +0.845 bits*. 
  Gaussian source, Lloyd-Max 1-8 bits: every empirical (rate,distortion) point respects R(D)=0.5log2(s2/D); scalar quantizer is 0.845 bits suboptimal on average.
  Preuve : `docs/J-batch3-bounds-shannon.md` (2026-12-11).
- **J-05-scaleup** - Shannon rate-distortion frontier at larger N. *0 points below Shannon; mean gap +0.947 bits at N=800k*. 
  N=800,000, b=1..8: 8 points, 0 below R(D), mean gap +0.9470 bits (default N=400,000 +0.8446); N=2,000,000: 0 below, +0.8472. Memory <= 104.6 MB; the gap measures the scalar quantizer's suboptimality, not the bound.
  Preuve : `docs/J05-scaleup.md` (2026-12-13).

### attention (13)

- **I-08** - Extract real (Q,K,V) heads. *D=128 (2-head concat), T=4096*. 
  Qwen2.5-0.5B-Instruct, real forward+weights+RoPE. Native head_dim 64.
  Preuve : `docs/I-08-qkv-extraction.md` (2026-12-10).
- **I-09** - XPv4 argmax on real Q,K,V. *4/16 int8, 0/16 int4, 16/16 FP32*. 
  The 16/16 needs the FP32 rerank: the cause is the final election on exact scores, not the argmax probe (corrected 2026-12-13 in the report; the earlier 'tier-0 quantization' cause was retracted). Pruning itself is sound (speedup kept).
  Preuve : `docs/I-09-xpv4-real-data.md` (2026-12-10).
- **G-2** - XPv4 real at longer context (T=8960). *int8 4/16, FP32 16/16, speedup 30x*. 
  Failure count independent of context length; pruning speedup grows with context.
  Preuve : `docs/G-2-xpv4-longer-context.md` (2026-12-11).
- **J-02-int4** - XPv4 argmax vs key precision (int8 vs int4, with/without rerank). *rerank 16/16 at D=32/64/128; no rerank D=128: int8 4/16, int4 0/16*. 
  Full 4096-token scan reproduces XPv4 hits 6/6: the argmax loss comes from key quantization, not page pruning. With XP_FP32_RERANK int4 equals int8 (16/16, min_cos 1.0, max_dlogZ <= 6e-5); without rerank int4 is worse on values (min_cos 0.962 vs 0.995 at D=128).
  Preuve : `docs/J02-int4-vs-int8.md` (2026-12-13).
- **J-02-root** - Root cause of XPv4 4/16 hits at B=16. *true token opened 16/16, elected 4/16; FP32 probe + rerank 16/16*. 
  Verdict B: the true-max token is opened and exactly scored but not elected -- the final election compares the int8 probe m_best with the FP32 chunk max using a strict >. With an exact FP32 probe and rerank, hits = 16/16; exact probe with int8 chunk pass stays 4/16.
  Preuve : `docs/J02-root-cause.md` (2026-12-13).
- **M-02** - XPv4 exact argmax at int8 cost without FP32 rerank. *best int8-only 4/16; rerank 16/16*. 
  Negative: no int8-only variant reaches 16/16 (baseline 4/16, min-first margins 4/16, KTD 1/16). The int8 key error is a positive selection bias (winner's curse), not a constant offset; KTD cuts the key-error std 1.548 -> ~0.42 but opens more chunks (3196 vs 2907). Rerank FP32 gives 16/16.
  Preuve : `docs/M02-int8-exact.md` (2026-12-13).
- **M-02-topk** - XPv4 exact argmax via int8 top-K shortlist + exact rescore. *16/16 hits at B=16 (FP32 parity) with K=16; cost never below int8 (+0-12%, noisy machine)*. 
  The int8 score error (std 1.548) exceeds the exact top-1/top-2 gaps (0.005-0.24) and is always positive at the winner (winner's curse), so no constant bias correction works. Fix: per-thread top-K=16 int8 shortlist during the probe and chunk pass, then exact FP32 rescoring of <=64 candidates per query (~3% extra MACs). Hits B=1/8/16: 1/1, 8/8, 16/16 (int8 baseline 1/1, 2/8, 4/16); cos/dlogZ/ck unchanged. K sweep: K=8 13/16, K=10 15/16, K=12+ 16/16. Not a worst-case proof: a valid per-token bound (tau~22-26) covers ~1800 tokens, so exactness is empirical (worst int8 rank 10-11).
  Preuve : `docs/M02-int8-probe.md` (2026-12-15).
- **M-07** - XPv4 quality vs context length T. *hits 1/1, 2/8, 4/16 at every T; speedup non-monotone 6.2-25.2x*. 
  T=2048/4096/8192/8960: hits, min_cos 0.994773 and max_dlogZ 1.70679 are identical at all T; ck 1695 at T=2048 and 2907 from 4096. XPv4 median time 6.62 -> 9.90 ms, RSS 6.7 -> 16.9 MB; the speedup median is not monotone and varies by more than a factor 2.
  Preuve : `docs/M07-long-context.md` (2026-12-13).
- **M-08** - Ellipsoid dual bound for XPv4 block pruning. *0 false negatives; pruned 6.1% -> 31.7% at delta=1e-2 (d=64, B=8)*. 
  Exhaustive check over every block: the ellipsoid support-function bound is never violated (12 configs x 2 tolerances). At delta=1e-4 pruning stays near zero; at delta=1e-2 it rises (d=64,B=8: 6.1% -> 31.7%; d=16,B=8: 7.0% -> 23.9%) with rel error ~6e-4. At B=64 the ball is tighter than the ellipsoid.
  Preuve : `docs/M08-j03-dual-bound.md` (2026-12-13).
- **M-14** - XPv4 int8 probe atlas over layers and heads (Qwen2.5-0.5B). *mean hits 92.97%, min 1.66% (L0 H8); L0 32.9%, L1 73.4%*. 
  24 layers x 14 heads x 2048 queries against the FP32 argmax: layer 0 is worst (32.9%), layers 1-2 degraded (73.4%, 86.9%), a second dip at L8 (78.9%); deeper layers 94-99.5%. The error depends on the head (L0 H8 1.7% vs L0 H7 89%).
  Preuve : `docs/M14-xpv4-atlas.md` (2026-12-14).
- **M-17** - AVX-512 vs AVX2 integer kernel invariant. *4096 cases x 2 functions, 0 diffs (SDE emulation)*. 
  dot_i16_i8_128 and ub_box_dot_128 compiled for AVX-512 and run under Intel SDE (Cascade Lake): 4096 cases each, 0 mismatch against the scalar reference; native AVX2 matches too. AVX-512 native silicon untested (the CPU has none).
  Preuve : `docs/M17-avx512.md` (2026-12-13).
- **J-03-dual** - J-03 dual (ellipsoid) vs ball bound: false negatives and pruning. *0 false negatives in 108 runs; opened 82.6% ell vs 93.7% ball at delta=1e-2*. 
  T=65536, 16 clusters, 27 cells x 2 bounds x 2 tolerances: no false negative, max rel error 2.99e-06 (delta=1e-4) and 7.72e-04 (delta=1e-2). The ellipsoid prunes more on average (17.4% vs 6.3% at 1e-2) but is not always tighter (1/27 cell worse); at 1e-4 it still opens 97.3% on average. No speed gain measured.
  Preuve : `docs/J03-dual-bound.md` (2026-12-15).
- **M-07-actions** - XPv4 long context on CI: hits/speedup vs T (Actions). *hits invariant 1/1, 2/8, 4/16; speedup 1.0x -> 3.0x (T=2048 -> 8960)*. 
  Run 49515648218 on ubuntu-latest, 4 T in one pass: hits and min_cos 0.994773 identical at all T; ck 1695 at T=2048 then 2907. FP32 speedup at B=16 grows 1.0x/1.4x/2.7x/3.0x for T=2048/4096/8192/8960 because ck is capped while brute force grows linearly; XPv4 memory 0.58-2.56 MiB vs FP32 2.0-8.8 MiB.
  Preuve : `docs/M07-long-context-actions.md` (2026-12-15).

### plato (7)

- **P1-P4** - Plato's Key on real hidden states (same family). *cosine 0.9968, top-8 99.8%*. 
  Qwen base<->instruct, Procrustes fit on train, evaluated held-out. Neuron adjustment +0.0116.
  Preuve : `docs/P1-P4-plato-real.md` (2026-12-10).
- **P5** - Plato's Key cross-family (Qwen<->distilgpt2). *cosine -0.003 -> 0.854*. 
  Different tokenizers & dims: char-alignment + PCA D=64 + Procrustes. Top-8 retrieval 65%.
  Preuve : `docs/P1-P4-plato-real.md` (2026-12-10).
- **P6** - Per-layer transfer. *best L1 (0.9997)*. 
  Transfer is highest in the earliest layers, decays mid-depth.
  Preuve : `docs/P6-perlayer.md` (2026-12-10).
- **J-51** - Spherical rotation consistency of Plato's Key. *aligned cos 0.97/0.79/0.73/0.75 vs raw 0.34/0.06/0.01/0.01 (yaw 5.6-90 deg)*. 
  Synthetic band-limited spherical field (l<=6) on a 64x32 ERP panorama, two independent random-projection embedding families at D=128, Procrustes key on 384 train panoramas (held-out cos 0.928). Exact yaw = ERP column shift; the shift operator is estimated per family by least squares. Raw operators of the two families are nearly orthogonal (cos <= 0.34), but transported through the key they agree at 0.73-0.97: the key is rotation-consistent on spherical data. The drift grows with the yaw angle (rank-128 projection limit), not from a geometry break. At D=256 (J51_D env): aligned cos 0.8747-0.9887 (vs 0.7536-0.9692), held-out 0.9647 - consistent with the rank-limit explanation (one seed, projections differ between runs).
  Preuve : `docs/J51-sphere-rot.md` (2026-12-15).
- **M-06** - Plato's Key on real hidden states at D != 128. *held-out cos 0.9973-0.9976 at D=64/128/256*. 
  Qwen2.5-0.5B layer 12, 2048 real tokens, 3 split seeds, PCA fit on train: cos > 0.99 at every D (median 0.9975 at 64/128, 0.9974 at 256; 0.9968 at 896 reference), s median 0.9442. Criterion met.
  Preuve : `docs/M06-plato-real-D.md` (2026-12-14).
- **M-16** - Plato at D=1024 (local run + Actions workflow). *PASS, s=1.85001 vs 1.85, orth_err 2.6e-10, 811.7 s*. 
  Local D=1024, N=262144: Procrustes s=1.85001 (true 1.85000), alignment cos 0.999992, top-1 agree=1, 0 bound violations; wall 811.71 s dominated by the DxD inversion. The plato.yml workflow was written but never run on a runner (runner time unknown).
  Preuve : `docs/M16-plato-ci.md` (2026-12-13).
- **M-06-dims** - Plato on real Qwen K/V/Q at D=64/128/256 (C kernel). *s 1.84983-1.85009 vs 1.85; adjoint cos 0.999991-0.999993*. 
  Real Qwen2.5-0.5B layer-0 K/V/Q (T=4096, 1/2/4 heads, simulated receiver transform): Procrustes s within 2e-4 of 1.85, orth_err 3.7e-13..9.6e-12, 0 bound violations, PASS at all three D; control without adjoint cos -0.204..-0.030. Synthetic default mode still PASS.
  Preuve : `docs/M06-plato-real-dims.md` (2026-12-15).

### lid (3)

- **R-1** - Local intrinsic dimension of embeddings. *median LID ~2 (mean unstable)*. 
  Levina-Bickel per layer. Median ~1.7-2.3 (low intrinsic dim vs 896). Mean unreliable: repeated text -> near-duplicate points break the MLE.
  Preuve : `docs/R1-lid.md` (2026-12-11).
- **J-13** - XENO-RICCI-DIMENSION (LID per layer). *LID 809 (L3) -> 2.46 (L24), median 5.88*. 
  Levina-Bickel MLE on 1921 Qwen2.5-0.5B tokens (embed dim 896): early layers are essentially full-dimensional (809 at L3), then the representation compresses with depth to ~2.5; stable across k=5/10/20.
  Preuve : `docs/J-batch10-partial-completion.md` (2026-12-11).
- **M-19** - LID on a second model (Qwen2-0.5B-Instruct). *same shape; peak 809.33 (M1) vs 121.49 (M2) at L3; median 5.88 vs 4.56*. 
  Same Levina-Bickel procedure (T=4096, k=10, 1921 tokens): LID vs k has the same shape (diff <= 0.29 for k>=4), early spike then compression to ~2.5. The exact peak is model-specific (~6.7x lower on M2), so 809 is neither an artifact nor universal.
  Preuve : `docs/M19-lid-2models.md` (2026-12-14).

### control (2)

- **R-2** - MPPI control on CartPole swing-up. *steady reward 0.706 vs random 0.017*. 
  Energy-shaped MPPI (K=400,H=100) swings the pole up to ~45deg from upright. -cos cost failed (worse than random); energy shaping is the lever. Not fully stabilized upright. Same measurement as J-19 (kept as a separate reproduction entry).
  Preuve : `docs/R2-mppi.md` (2026-12-11).
- **J-19** - XENO-MPPI (CartPole swing-up). *CPU steady 0.706 (K=400); T4 10-seed sweep all NEGATIVE (-0.14/-0.06/-0.20)*. 
  MPPI swings the pole up vs random (0.017), 45 deg residual at K=400; but the K=100/400/800 steady rewards are non-monotone -- single-seed variance dominates, more rollouts do not reliably help. Colab T4 (torch 2.14.1+cu130), 10 seeds x (K=100/400/1000) in J-T4-gpu-results.md: means -0.136+-0.651, -0.059+-0.641, -0.198+-0.571 -- the spread (~0.6) is larger than any K effect and the means are negative, so neither more compute nor the CPU's positive reward is reproduced; K does not reliably help. 5-seed CPU sweep on Actions (docs/bench/actions/r2_mppi_cartpole.txt): K=100 +0.592+-0.664, K=400 -0.096+-0.726, K=800 +0.585+-0.343 -- the seed spread dwarfs any K effect, some seeds fail (-0.8) and others reach ~1.0. (T4 numbers measured in J-T4-gpu-results.md.)
  Preuve : `docs/J-batch10-partial-completion.md` (2026-12-11).

### finance (2)

- **R-3** - Heston pricing vs closed form. *8.6378 vs MC 8.6698+/-0.018 (1.77 SE)*. 
  Closed form validated against Black-Scholes in the xi->0 limit (diff 7e-6). Stochastic vol changes price -0.278 vs flat-vol BS. Same measurement as J-25 (kept as a separate reproduction entry); the 1.77 SE was later shown to be one-seed noise (M20-heston-bias.md).
  Preuve : `docs/R3-heston.md` (2026-12-11).
- **J-25** - XENO-HESTON-COV (stochastic-vol pricing). *closed 8.6378 vs MC 8.6698+-0.018 (1.77 SE)*. 
  Gil-Pelaez closed form vs full-truncation Euler MC, BS limit matched to 7e-6; discretization audit at 4 step counts shows no bias above MC noise. Stochastic vol moves the price -0.278 vs flat BS.
  Preuve : `docs/J-batch9-xpv4-heston.md` (2026-12-11).

### vision (3)

- **P7** - Plato's Key on brain MRI images. *cosine 0.23 -> 0.62, top-8 98% (400 imgs of 2169)*. 
  resnet18 <-> mobilenet_v2 on real brain MRI (achuash/brain_mri_slices, the 400-image subset the script loads of 2169 available). Modality-agnostic.
  Preuve : `docs/P7-brain-mri.md` (2026-12-11).
- **J-16** - RADIANCE (certified caustic tail pruning). *RGB err 2.2e-16; certification gap -47 (rule needs -28)*. 
  N=4096 surfels in 3D (paper 2^20, 32-D keys), 64 Morton blocks. The pruned gather equals exhaustive to machine precision, runs are bit-identical, ring lnZ 2.815 > background 0.000. But 48.4% of blocks open on the ring query vs the paper's 6.3% -- the contraction is not reproduced at this scale.
  Preuve : `docs/J-batch12-goal-ideas.md` (2026-12-11).
- **M-33** - Radiance pruning at larger scale. *48.4% -> 24.2% opened as blocks grow; exact at all sizes*. 
  Ring query: RGB/lnZ error <= 2.22e-16 at every size; % opened falls with block size (48.4% at 64x64, 32.8% at 128x128, 24.2% at 256x256) and rises with N at fixed block 64 (48.4 -> 50.0 -> 57.8%). The <25% PASS criterion is reached only at N=65536 with 256 blocks.
  Preuve : `docs/M33-j16-scale.md` (2026-12-13).

### generative (3)

- **R-4** - Flow matching 2D (Schrodinger-Flow seed). *energy dist 0.0063 vs 0.2360 (97.3% closer)*. 
  Velocity field transports N(0,I) to two-moons; generated moments match target. 2D toy, 2000 steps. Same experiment as J-12 (0.0058 here-range, 97.5%): the two runs differ only by noise (kept as a separate reproduction entry).
  Preuve : `docs/R4-flow-matching.md` (2026-12-11).
- **J-14** - Repulsive Partition-Function Ascent (void discovery). *NN 1.76x, log-density -11.7*. 
  Anti-Hopfield probe flees cluster to a void: NN dist 0.61->1.08, log-density +16.4->+4.7 over 18 steps. N=65k (paper 1M), same behaviour smaller magnitude. Beta sweep (J14-scaleup.md): NN ratio 1.55-1.82x and logZ -2.13 to -33.65 for beta 10-80, saturating at 50-80.
  Preuve : `docs/J-batch-blind-krr-repulsive.md` (2026-12-11).
- **J-12** - XENO-SCHRODINGER-FLOW (flow matching). *energy dist 0.0058 vs noise 0.236 (97.5%)*. 
  Conditional flow matching on two-moons: energy distance 97.5% closer than untransported noise, mean/std match the target; converged by ~50 Euler steps (0.0069), plateau after. Flow-matching seed, not the full Schrodinger bridge.
  Preuve : `docs/J-batch10-partial-completion.md` (2026-12-11).

### retrieval (10)

- **J-15** - XENO-BLIND-ISOMETRY (isometry-preserving search). *argmax invariant; R recoverable cos=1.0*. 
  Secret rotation on real Qwen 64D embeddings: argmax identical, ball bound invariant to 2.9e-8 rel (fp64), AABB NOT invariant (12.32 shift), R recovered by Procrustes (5e-14). Obfuscation, not encryption.
  Preuve : `docs/J-batch-blind-krr-repulsive.md` (2026-12-11).
- **J-04** - DUAL_BOUNDS (AABB ∩ ball pruning). *0 false negatives; ball invariant, AABB not*. 
  Dual lower bound valid over 400 trials (0 FN), ball bound rotation-invariant (1.8e-15) vs AABB (0.337). Tightness 0.10 = loose on isotropic data (as the paper admits).
  Preuve : `docs/J-batch3-bounds-shannon.md` (2026-12-11).
- **J-09** - Exact Continuous-Query Retrieval (bitmask + Hamming bounds). *argmax exact; 21.7% blocks opened (4M)*. 
  At N=4M (paper: 100M): exact argmax recovered, 21.7% of blocks opened clustered / 27.6% uniform, Gibbs 32% / 62%, logZ error 0. Sorting into coherent chunks is essential -- unsorted, nothing prunes.
  Preuve : `docs/J-batch11-retrieval-spinglass.md` (2026-12-11).
- **J-10** - Sub-11ms Retrieval / Histogram Softmax over RQ vectors. *exact m_best 0, lnZ 3.55e-15; 0.46x brute time; 906k terms*. 
  N=2^21, 4096 buckets, 256 codes (paper 2^30, 65536), 200 random queries. Stage-1 per-bucket max exact, stage-2 256-bin histogram softmax exact to 3.55e-15 (paper 1.63e-13), top-1 100%. Terms 906k vs N=2.1M (2.3x; it is 256 per surviving bucket = the paper's 64x per bucket, but a random query keeps ~43% of pairs). Faster than brute force (0.46x) yet far from the absolute ms claim.
  Preuve : `docs/J-batch12-goal-ideas.md` (2026-12-11).
- **J-27** - CRISPR-Cas9 off-target partition function + Dinkelbach. *Z max rel err 5.3e-16; 26/4096 leaves; 4 Dinkelbach iters*. 
  M=4096/65536, D=64, beta=18: BVH Z matches brute force (max rel err 5.3e-16 over 5 guides, 2.2e-14 at M=65536), 0.63%/0.05% of leaves evaluated. Dinkelbach converges in 4 iterations, argmax and ratio match brute force. BVH is slower than vectorized brute here (47.6 vs 0.8 ms/query).
  Preuve : `docs/J-27-result.md` (2026-12-11).
- **J-32** - Protein loop kernel posterior (synthetic manifold, reduced). *kernel 0.1442 A vs R1 0.1151; 99.86% chunks open*. 
  N=2^14 (16,000 library / 384 queries), 32 C-alpha: the kernel beats the unconditional mean R0 (0.1442 vs 0.2045 A) but loses to nearest neighbour R1 (0.1151 A); the AABB lower bound never exceeds the true minimum (0 violation), 99.86% of chunks open, 58.2 ms/query.
  Preuve : `docs/J-32-result.md` (2026-12-11).
- **J-27-real** - CRISPR BVH on real TP53 guides. *21/2497 leaves (0.84%), Z rel err 0.0; BVH 0.04x brute*. 
  2497 real 16-nt windows of TP53: pruning and exactness generalize (0.84% leaves, Z identical to brute force), but the BVH is ~25x slower than vectorized brute numpy (17.87 vs 0.63 ms/query). Negative result confirmed on real data.
  Preuve : `docs/J27-real-guides.md` (2026-12-15).
- **J-32-pdb** - Protein loop kernel on real PDB conformations (1D3Z). *kernel 0.077 A beats R1 0.089; 66.08% chunks open*. 
  495 real ubiquitin NMR conformations (11 models x 45 windows, 372/123 split): kernel RMSD 0.077 A beats R0 6.312 and R1 0.089 (14%); AABB pruning is weaker on real data (66.08% chunks open vs 99.9% synthetic). Single protein, correlated windows.
  Preuve : `docs/J32-real-pdb.md` (2026-12-15).
- **M-32** - Blind isometry under increasing noise (J-15). *cos 0.999997 at sigma<=1e-3; 0.966 at 1e-1; 0.375 at sigma=1*. 
  N=1024, D=64 real Qwen embeddings, 20 seeds: Procrustes recovery error grows linearly with sigma (slope ~20.8), near-exact (cos >= 0.999997) up to 1e-3, 0.21 error at 1e-2, 2.10 at 1e-1, collapse at 1 (8.94, cos 0.375). Obfuscation, not encryption.
  Preuve : `docs/M32-j15-noise.md` (2026-12-13).
- **M-48** - Dual bounds under adversarial cases. *0 false negatives in 8/9 families; tight_far9: dual 60/300 at abs tol 1e-9*. 
  Ball is rotation-invariant (1.78e-15) and AABB is not (0.3367). At a 1e-9 absolute tolerance, a tight bound at 1e9 distance exceeds the true distance in 35/300 (AABB), 45/300 (ball) and 60/300 (dual), max excess 2.38e-07 (relative ~2.4e-16 = floating-point rounding); with a relative 1e-12 tolerance all nine families give 0.
  Preuve : `docs/M48-j04-adversarial.md` (2026-12-14).

### ml (34)

- **J-18** - Zero-Epoch Local Kernel Ridge Regression. *best KRR 0.091 (gamma=0.1) vs MLP 0.0093*. 
  Swept k, lambda, gamma: the calibrated gamma was the failure mode (0.091 at gamma=0.1 vs 2.27 at the median-NN gamma). Even at its best, local KRR is ~10x worse than a trained MLP on this smooth 4D target -- the zero-epoch claim is not supported.
  Preuve : `docs/J-batch10-partial-completion.md` (2026-12-11).
- **J-17** - Compact Random-Fourier NN (greedy OMP grafting). *OMP test MSE 1.206 vs random 3.649 (3.03x)*. 
  12 neurons selected by OMP from 20000 cosine features + exact ridge, beats 12 random neurons 3x on unseen test. Absolute higher than paper (coreset not tuned). Sweep (J17-scaleup.md): at equal feature count OMP approximates the kernel WORSE than random (ratio 0.80-0.89x at 3/6/12/24 features) - OMP fits f, not the kernel.
  Preuve : `docs/J-batch2-rff-synapse.md` (2026-12-11).
- **J-39** - SYNAPSE-LORA (isometric retrieval vs SGD). *9.7x on 8D manifold; 1.2x full-rank*. 
  Isometric beta=40 expectation over 2^16 adapters (5 seeds): 9.7x lower test MSE than 80-step SGD when the adapter family lies on an 8D manifold, only 1.2x (within noise) for a full-rank family. The paper's 19.6x needs the manifold prior; ridge == SGD.
  Preuve : `docs/J-batch8-synapse-lora.md` (2026-12-11).
- **J-35** - XENO-KNOT-B3 (Fibonacci braiding). *power-trace invariant 4.6e-16; T-fid 0.997@L16*. 
  Power traces are exact conjugacy invariants (57 distinct spectra/2000 braids); T-gate fidelity rises with braid length then plateaus (random search, not the paper compiler). Scale-up (J35-scaleup.md): 58 named knots + 8000 stress words to length 1000, max error 9.5e-13 against 4 independent paths (spectral, Newton recurrence, exact determinant, unitarity).
  Preuve : `docs/J-batch3-bounds-shannon.md` (2026-12-11).
- **J-07** - Tensor-Train contraction (bound-pruned). *exact 3.2e-13; low-rank 51x smaller*. 
  TT inner product exact vs dense; random tensor full-rank (no win), low-rank(2) tensor 80 vs 4096 elements (51x) at 1e-14. Rank sweep (J07-scaleup.md): exactness holds at every rank (<=2.4e-13 to r=16), but TT contraction is faster than dense only at r=1 (1.48x); the real win is storage (7-1024x smaller).
  Preuve : `docs/J-batch4-tt-cp-marginal.md` (2026-12-11).
- **J-11** - Greedy Rank-1 CP tensor pursuit. *monotone 0.95->0.61; HOSVD exact@R8*. 
  Greedy CP error decreases monotonically but is far worse than HOSVD at matched rank (HOSVD exact at R=8, greedy 0.61 at R=10). Simple but suboptimal. Multi-init does not help (J11-scaleup.md): best mean gain -0.38% vs ~10x larger seed spread; the weakness is the missing joint ALS refinement.
  Preuve : `docs/J-batch4-tt-cp-marginal.md` (2026-12-11).
- **J-08** - Arbitrary-subset marginalization over 1M. *exact; 45-3257x faster than brute*. 
  2^20 joint: vectorized marginal matches brute force exactly for every subset; 45x-3257x faster. Full marginal = 1.0.
  Preuve : `docs/J-batch4-tt-cp-marginal.md` (2026-12-11).
- **J-22** - XENO-DP-ORACLE (Laplace mechanism). *ratio <= e^eps exact; std=sqrt2/eps*. 
  DP guarantee verified: density ratio between neighbours never exceeds e^eps; noise std exactly sqrt2/eps; MAE ~ 1/eps tradeoff. Composition (J22-scaleup.md): the exact composed eps of two Laplace mechanisms = min(eps1, eps2) (+-4e-5), while the naive sum is 50-83% loose for that pooled output (round-2 check: for the standard joint composition the sum is exact at delta=0, and at delta>0 it overestimates by 25-37%).
  Preuve : `docs/J-batch5-dp-kessler.md` (2026-12-11).
- **J-23** - XENO-KESSLER-ORBIT (Kepler 2-body). *closure 2e-13, dE/dL ~1e-13*. 
  RK4 one period a=1 e=0.3: orbit closes to 2e-13 (4th-order convergence), energy & angular momentum conserved ~1e-13, analytic E=-0.5 matched.
  Preuve : `docs/J-batch5-dp-kessler.md` (2026-12-11).
- **J-24** - XENO-3BODY-CHAOS (Lyapunov). *energy drift 6e-13, Lyapunov 0.113>0*. 
  Three-body RK4: energy & momentum conserved to ~1e-13; nearby trajectories diverge exponentially (lambda~0.113) = chaos confirmed.
  Preuve : `docs/J-batch5-dp-kessler.md` (2026-12-11).
- **J-20** - Program-Synth (enumerate & prune). *54 unique candidates, exact fit*. 
  Semantic dedup by value-signature: synthesized (b + a*a) from 25 I/O examples in 54 unique candidates, matches all examples.
  Preuve : `docs/J-batch6-fmm-synth.md` (2026-12-11).
- **J-21** - XENO-CAUSAL-RUNG3 (do & counterfactual). *Rung-2 err 2e-3; Rung-3 = Rung-2*. 
  SCM X->Z->Y: Rung-2 do(Z) matches analytic 3z (max err 0.0022); Rung-3 abduction-action-prediction matches the interventional mean (max diff 0.0011).
  Preuve : `docs/J-batch6-fmm-synth.md` (2026-12-11).
- **J-06** - XENO-FMM-64D (multipole kernel sum). *5.6x @D=2, 1.0x @D=8/64*. 
  Multipole speedup collapses with dimension: 5.6x fewer interactions at D=2, none at D=8 or 64 (curse of dimensionality), error ~1e-2 throughout. Honest negative for high D.
  Preuve : `docs/J-batch6-fmm-synth.md` (2026-12-11).
- **J-38** - GROUNDED-SPEAR (E8, Cardano, W1). *E8 4-design exact; Cardano 1.5e-13; W1 exact*. 
  sum r r^T = 60 I8 exactly over 240 roots; E8 fast decoder = brute force; Cardano 3x3 vs LAPACK 1.5e-13; Wasserstein-1 closed form = exact coupling. Pendulum: proof law stabilizes, hybrid law parks at hanging (swing-up never engages).
  Preuve : `docs/J-batch7-spear-invariants.md` (2026-12-11).
- **J-37** - INVARIANTS-NUMERIQUES-VRAM. *L_inf<=7e-7 invariants on CPU; T4 speedups scan 2500x, minp 10.27x, tree 25.90x, rmsnorm 2.07x*. 
  MLA absorption 9e-16, chunked CE exactly equal (4x peak logits), INT4 KV bound S/2 holds (8x bandwidth), Blelloch scan 2e-12, Min-P mask identical, RoPE 4e-16, Amdahl 1.855 = claimed 1.85. T4 (torch 2.14.1+cu130) measured with finite L_inf on every claim: overflow-free scan 2500.03x vs 452.61 claimed (L_inf 6.0e-7), minp 10.27x vs 3.39 (masks identical), tree 25.90x vs 17.68 (L_inf 9.5e-7), fused RMSNorm Triton 2.07x vs 5.39 (L_inf 7.2e-7, kernel not tuned); Amdahl with the measured numbers 1.821 vs 1.855. An earlier v1 scan reported 30419.9x with L_inf = nan (formula overflow) and is discarded. (T4 speedups measured in J-T4-gpu-results.md.)
  Preuve : `docs/J-batch7-spear-invariants.md` (2026-12-11).
- **J-33** - Exact Bounded-Cut Spin-Glass (28 qubits). *Emin exact, 99.99% pairs pruned at 28 qubits*. 
  24/26/28 qubits (paper: 40 qubits / D_cut=8): ground state exact at every size (brute-force match), 99.96/99.997/99.99% chunk pairs pruned, 12.1/25.6/229.0 s, 0.5/2.1/6.1 GB peak. 30 qubits needs ~26 GB -> does not fit. logZ(beta=4) still 100% opened: not pruned with simple bounds. (26/28-qubit results in J33-scaleup.md.)
  Preuve : `docs/J-batch11-retrieval-spinglass.md` (2026-12-13).
- **J-34** - Spectral Heat-Kernel Forensics (graph anomaly). *ring-bg dist 22.44 vs 0.27; top-8 prec 0.52; N_eff ratio 98.7*. 
  M=4000 graphs, 8 injected rings, NetLSD signature (tau range inferred). Rings are far from the background (22.44 vs 0.27) but top-8 precision is 0.52, not the paper's 1.0, and the N_eff ratio peaks at 98.7 vs ~6e4 claimed. The paper's N_eff != e^{lnZ} inconsistency is confirmed. Real graphs (M-45, J34-real-graphs.md): top-8 precision drops to 0.00 (variable size) or 0.16 (fixed 30 nodes) vs 0.52 synthetic -- the detector does not generalize to real graphs, while the N_eff ratio stays high (367 / 19), which confirms it is a poor separation statistic.
  Preuve : `docs/J-batch12-goal-ideas.md` (2026-12-11).
- **J-28** - XENO-ACOUSTIC-SURGERY (certified Dinkelbach). *0/20 oracle mismatch; 3.6 iters; 51.8% chunks/iter*. 
  N=8192 unit-norm 64-D wavefronts, 512 chunks (paper 1M, 65536), c0=0.01. Argmax matches the exhaustive FP64 oracle on all 20 draws; Dinkelbach iterations 3.6 vs the paper's 3. Organ-intensity suppression is 4.9x median (paper 1e6x) -- with c0 flooring I_B, confirming the paper's 1e6x excludes c0. Target retention 0.647 vs 0.793. Harder medium (M-42, J28-hetero.md): noise is the driver -- 8 clusters at noise 0.02->0.10 opens 51.8%->26.1% of chunks and suppression rises 4.9x->9.5x; 64 clusters at noise 0.02 opens 53.7%; 64 clusters at noise 0.10 gives 23.8% and 14.9x. 0/20 oracle mismatch in every cell.
  Preuve : `docs/J-batch12-goal-ideas.md` (2026-12-11).
- **J-29** - Sub-Millisecond Bayesian Hypocenter Inversion. *posterior exact 6.4e-14 km; dropout trap 31.36 km vs 0.00*. 
  32^3 grid, 8 stations, 3 offline (paper 2^20, 16). Posterior mean/std match brute force to 6.4e-14/5.1e-13 km; the naive Q_offline=0 trap is 31.36 km off while the active-mask residual is 0.00. 25.78% blocks opened vs 0.708%. Demix lambda 3.60 vs true 3.5 but the mean stays 12.19 km off (restored is not located). Real Parkfield station geometry (M-43, J29-real-stations.md): inference stays exact (3.6e-14 km) and the active-mask residual is still 0.00, demix gap halves (6.28 km), but pruning degrades to 41.41% blocks opened (vs 25.78%) and the depth posterior std triples (9.8 vs 3.7 km) - a near-linear real network is the worst case for pruning.
  Preuve : `docs/J-batch12-goal-ideas.md` (2026-12-11).
- **J-26** - XENO-METABOLIC-FBA (Dinkelbach + box pruning, reduced scale). *Dinkelbach exact 20/20; 0 false prunes; lift +3.0%*. 
  N=100,000, 10 reactions, 20 draws, 3,125 boxes: exact lambda and argmax match brute force 20/20; continuous prune fraction 100%, sparse diagnostic mean 5.0%, 0 false prunes; polytope-vs-sample gap mean 0.1389. The certificate's selectivity is untested; runtime 54.6 s.
  Preuve : `docs/J-26-result.md` (2026-12-11).
- **J-30** - Reduced-scale exoplanet transmission retrieval (active mask). *zero-pad bias 1.521 dex / 586.6 K; active mask Teq 1.4 sigma*. 
  32 bands, 64x64 grid, 4/32 masked channels: the zero-pad query lands 1.521 dex / 586.6 K from the posterior mean and fails 1-sigma coverage; the active mask is within 1 sigma for logCH4 (0.701 dex) but Teq (on the 500 K edge) is ~1.4 sigma off. Active mask opens 3/64 tiles vs 1/64 (pruning proxy not reproduced). Grid posterior agrees with 1e5-step MCMC.
  Preuve : `docs/J-30-result.md` (2026-12-11).
- **J-31** - SGS LES closure by isometric kernel regression (2D, reduced). *kernel err 0.1787 vs Smagorinsky 1.0006; retained 2.099%*. 
  128x128 DNS, N=16,384 patches, 32-D features: mean relative L2 error 0.1787 (median 0.1251), 2.099% retained, 1.763 ms/query; error shrinks with N (0.5097 at 1k, 0.2765 at 4k). Pass criterion FAIL on retained <1% and <1 ms. Grid convergence n=64/128/256 is inconclusive.
  Preuve : `docs/J-31-result.md` (2026-12-11).
- **J-36** - XENO-HEAR-THE-DRUM gauge experiment (reduced). *E unc 1.3166 vs gauge 0.8939; 0/20 seeds pass*. 
  128 entries (8 shapes x 16 rotations), 10 eigenvalues, 5% noise: O(2) averaging cancels the coefficients (amplitude 0.00000 vs true 0.06488); the canonical gauge recovers a2 = 0.04696 but not a3/b3. Pass criterion E_unc > 2*E_g and E_g < 0.25 fails (0/20); rotation check 1.2387% (<2%).
  Preuve : `docs/J-36-result.md` (2026-12-11).
- **M-20** - Heston MC bias: real or single-seed noise?. *400 steps, 4 seeds: +0.06 SE (not 1.77); 100 steps: +4.0 SE discretization bias*. 
  Closed-form reference is stable to 9 decimals over 3 quadrature refinements (8.637773). At 400 steps the registry's +1.77 SE is one seed's fluctuation: 4 other seeds average +0.000168 +- 0.002883 (+0.06 SE, signs mixed). At 100 steps there IS a systematic bias +0.0077 +- 0.0019 (+4.0 SE, all seeds positive), consistent with O(dt) Euler discretization; it extrapolates to +0.0019 at 400 steps, compatible with the measured +0.0002. At 1600 steps (Actions) 4 seeds average -0.0168 +- 0.0077 (-2.2 SE, carried by 2 of 4 seeds): the positive bias is gone but a negative one is not established - seed dispersion (0.0077) is the same size as the bias.
  Preuve : `docs/M20-heston-bias.md` (2026-12-15).
- **M-21** - J-31 LES: 3 subgrids vs DNS reference per resolution. *err vs n=256: E 5.1/25.6/0.4 %, eps 9.2/17.4/2.3 % (n=32/64/128); no monotone convergence*. 
  2D pseudo-spectral NS, T=10, shared IC, nu=1e-4, alpha_fric=0.2 (k<=2). Errors measured against the finest run (n=256), itself not a converged DNS. Non-monotone: n=64 is worse than n=32 (energy err 25.6% vs 5.1%, seed 0); the Richardson order changes sign between seeds (energy -0.30/+5.84 seed 0, +4.19/-2.60 seed 1). The earlier 3-grid negative result is reproduced (p=-5.83 energy, -3.40 dissipation). One realization per grid: chaotic trajectory divergence dominates the comparison.
  Preuve : `docs/M21-les-subgrids.md` (2026-12-15).
- **M-22** - Exoplanet active-mask retrieval with a second species (H2O). *molecule ~1 sigma (0.93 CH4 / 0.99 H2O); Teq 1.49 / 1.53 sigma*. 
  Same toy model, grid and noise seed, mask moved to H2O: both posteriors agree with MCMC to < 0.1 sigma, the molecule is ~1 sigma from the MCMC mean and Teq ~1.5 sigma (argmin at the 500 K grid edge) for both species. The CH4 behaviour generalizes qualitatively; the molecule 1-sigma is only marginal.
  Preuve : `docs/M22-exoplanet-2nd.md` (2026-12-14).
- **M-25** - Repro check local vs CI output. *j05/j17/j22 IDENTICAL; j07 DIFFERE then IDENTICAL at atol 1e-12*. 
  repro_check.py normalizes headers/timings and compares line by line: j05, j17 and j22 are identical to the CI capture; j07 differs only in the last bits (2.33e-14 vs 2.40e-14) and passes with --atol 1e-12. A DIFFERE can also come from different default parameters or a stale CI capture.
  Preuve : `docs/M25-repro-check.md` (2026-12-13).
- **M-28** - Subset marginalization at 2^21. *exact at 2^21; 79x-3219x faster than brute; 78.4 s*. 
  J08_NV=21 (2,097,152 joint entries): vectorized marginals match brute force for every tested subset (atol 1e-15), 91x/3219x/79x speedups, full run 78.4 s. Speedups are machine- and run-dependent; only exactness is stable.
  Preuve : `docs/M28-j08-scaleup.md` (2026-12-13).
- **M-35** - Local KRR vs MLP across input dimension. *MLP/KRR* 3.2x-9.1x for d=4..64; 9.8x at d=4 (1200 steps)*. 
  1500 train / 400 test, 200 MLP steps: the '10x better' claim is false as a constant (3.3x/8.3x/9.1x/5.5x/3.2x at d=4/8/16/32/64) but the MLP beats KRR and NW at every d. The calibrated gamma is 25x worse than gamma=0.1 at d=4 and best at d>=32.
  Preuve : `docs/M35-j18-scaleup.md` (2026-12-14).
- **M-37** - Program synthesis: what the 54 candidates mean. *54 = 4 seeds + 18 + 32; 1151 exact at depth 3 on 9 examples*. 
  The 54 is reproducible and decomposes exactly as 4 + 18 + 32 with the pool saturated at depth 2 (1452 raw combinations -> 32 new signatures). Harder grammars give 3 exact with max/min; depth-3 exhaustive on only 9 examples explodes to 1151 exact / 391,203 explored in 87 s, so finite-example exactness discriminates little.
  Preuve : `docs/M37-j20-grammar.md` (2026-12-13).
- **M-38** - Causal rung 3: conditional counterfactual (R3c). *R3c-R2 = +0.394 +/- 0.017 vs analytic 0.4; R3-R2 = +0.00064*. 
  Extended SCM W=Z+Nw, Y=W^2+X+Ny, 8 seeds x 2,000,000: R1/R2/R3/R3c match analytics (gaps <= 0.005); R3 = R2 in the mean by the law of total expectation, while the conditional counterfactual R3c adds 0.4*z_obs. There is no 'rung 4' in Pearl's ladder.
  Preuve : `docs/M38-j21-rung4.md` (2026-12-14).
- **M-40** - Kepler orbit closure vs semimajor axis and eccentricity. *closure 2.29e-13 at a=1,e=0.3; 1.4e-1 at e=0.99*. 
  RK4, 10,000 steps: relative closure is scale-invariant in a (1/10/100) but degrades with e (2e-13 at 0.3, 2e-11 at 0.6, 1e-6 at 0.9, 1.4e-1 at 0.99, where dE = 5.3). It is a pericentre time-resolution defect, partially recovered at 100,000 steps (4.4e-3). Adaptive Fehlberg RK4(5) (--adaptive, default off): at e=0.99 closure 1.15e-07 with 1046 steps (~6300 force evals vs 40000, ~6x fewer); tolerance-dependent (rtol 1e-10 gives 1.16e-6). At e=0.3 the 10000-step fixed run is more accurate (2.3e-13 vs 4.0e-11) - adaptivity is not uniformly better.
  Preuve : `docs/M40-j23-orbits.md` (2026-12-14).
- **M-46** - J-36: three gauges compared. *E canon2 0.6947 vs canon 0.8545 vs orbit 1.3166 (spec)*. 
  The canonical gauge leaves a 3-fold sign ambiguity (spread 0.0971 = 2|(a3,b3)|); completing it (canon2) lowers the mean audio error in 3 families out of 4 (spec -18.7%, 3fold -19.9%, wide -23.5%) but not 2fold. O(2) averaging is the worst gauge (1.3166). canon2 is still incomplete when a2=b2=0.
  Preuve : `docs/M46-j36-gauges.md` (2026-12-14).
- **M-47** - Isometric retrieval frontier vs intrinsic dimension. *ratio 230.5x (m=2) -> 12.1x (m=8) -> 1.6x (m=32) -> 1.1x (m=64)*. 
  N=2^16, 20 seeds: the SGD/retrieval MSE ratio falls monotonically with the manifold dimension; the registry 9.7x at 8D becomes 12.1x with 20 seeds and 1.2x at full rank becomes 1.1x. The 19.6x paper value needs the manifold prior.
  Preuve : `docs/M47-j39-ranks.md` (2026-12-14).

## 5. Resultats negatifs majeurs (conserves)

- M-02 : la probe int8 corrigee atteint 16/16 mais n'est **jamais plus rapide** que l'int8.
- M-08 : la borne duale n'apporte **aucun gain de vitesse** mesure et n'est pas uniformement plus serree.
- M-21 / J-31 : **pas de convergence** LES observable, ordre Richardson negatif ou changeant de signe.
- MPPI (R-2 / J-19) : la dispersion entre graines **ecrase tout effet de K** ; certains seeds echouent (-0.8).
- J-18 : la KRR locale, meme calibree, est ~10x pire qu'un MLP entraine.
- M-20 : le +1.77 SE du registre Heston n'est **pas un biais** - c'est le bruit d'une graine.
- Liste complete : `docs/NEGATIVE-RESULTS.md`.

## 6. Derniere session (2026-12-15)

| item | sujet | resultat mesure | commit | preuve |
|---|---|---|---|---|
| M-06 | Plato sur vrais hidden states Qwen, D=64/128/256 | PASS : s=1.84983/1.85009/1.84997 (vrai 1.85), cos(adjoint) 0.999991-0.999993, 0 borne violee ; mode synthetique inchange | `2ecd803` | `docs/M06-plato-real-dims.md` |
| M-07 | XPv4 a contexte long sur la CI (T=2048/4096/8192/8960) | hits et cos invariants en T (1/1, 2/8, 4/16) ; speedup FP32 B=16 : 1.0x -> 1.4x -> 2.7x -> 3.0x (checks plafonnes a 2907) | `7ba3012` | `docs/M07-long-context-actions.md` |
| M-08 | J-03 borne duale (ellipsoide) vs balle | 0 faux negatif sur 108 runs ; a delta=1e-2, 82.6 % de blocs ouverts vs 93.7 % (balle) ; pas uniformement plus serree (1/27) ; pas de gain de vitesse | `f7d8e4d` | `docs/J03-dual-bound.md` |
| M-09 | Dashboard complet | 34 entrees ajoutees, 48 -> 86 experiences, check_feed vert, aucun rapport de mesure orphelin | `619331c` | `docs/M09-feed-completeness.md` |
| M-02 | Probe int8 exacte (shortlist top-K + rescore exact) | 16/16 hits a B=16 (contre 4/16) mais jamais plus rapide que l'int8 (+0-12 %) : critere de vitesse NON rempli ; exactitude empirique (rang pire 10-11), pas une preuve pire-cas | `5b889a8` | `docs/M02-int8-probe.md` |
| M-20 | Biais Heston : reel ou bruit de graine ? | 400 pas, 4 graines : +0.06 SE (le +1.77 SE du registre = bruit d'une graine) ; 100 pas : biais systematique +4.0 SE (+0.0077), coherent avec O(dt) | `ba68212` | `docs/M20-heston-bias.md` |
| M-21 | J-31 LES : 3 sous-grilles vs reference fine | pas de convergence monotone (n=64 pire que n=32, ordre Richardson change de signe entre graines) ; resultat negatif honnete, la reference n=256 n'est pas un DNS converge | `eb6fa88` | `docs/M21-les-subgrids.md` |
| M-23 / #16 | XENO vs ZipNN sur LFM3-1.7B (Llama-3 substitue, licence HF) | XENO 0.6651 vs lzma 0.7043, ZipNN 0.7125, zstd 0.7720 (3457.2 MB) ; bit-exact ; 566.7 vs 274.2 MB/s ; ratio stable sur 3 modeles (0.6664/0.6673/0.6651) | `b4b119b` | `docs/LFM3-xeno-vs-zipnn.md` |
| Prompt bench | Persona SENTINEL-APEX : v1.2 mesuree meilleure | v1.2 moyenne 10.67 defauts verifies (n=3) vs 9.00 meilleure variante v1.1 et 7.33 base ; chaque clause seule 9.3-10.7 -> gain de formulation, pas d'une clause ; v1.2 installee dans AGENTS.md | `3ff4136` | `docs/bench/prompt-bench/PROMPT-BENCH-REAL2.md` |
| E8 / N-09 | Ratio XENO bf16 ~2/3 : mesure puis derivation | dense/high-entropy 0.629-0.686 (3 LLM 0.6651-0.6673) ; fp16 brut non compresse (1.0005) ; modele analytique ratio = P*(0.5 + H/16 + 0.0031 + 1.5p), predit les 11 sources a 0.0011 pres, plancher 0.50311, inflation via padding P=1.741 | `5bd3cda` | `docs/E8-ratio-invariance.md` |
| N-06 | M-02 sur un second jeu de donnees | K=16 ECHOUE 0/16 (rang int8 du vrai max 750-896) ; K=2048+ redonne 16/16 : l'exactitude de M-02 etait propre au premier jeu, le mode d'echec est maintenant observe | `cf15ae6` | `docs/M02-int8-probe.md` |
| N-10 | RK4(5) adaptatif au pericentre (j23) | e=0.99 : fermeture 1.15e-07 vs 1.42e-01 fixe a ~6x moins d'evaluations ; depend de la tolerance ; pas uniformement meilleur (e=0.3 le fixe gagne) ; defaut inchange | `fbaac00` | `docs/M40-j23-orbits.md` |

## 7. Limites et risques residuels

- Machine de mesure : laptop 2 coeurs, 16 Go, sans GPU - les **timings** varient de 2-4x selon la charge ; seuls les invariants deterministes (hits, ratios, exactitude, hashes) sont reproductibles.
- Les runs lourds passent par GitHub Actions (bench.yml, compress.yml, zipnn.yml, xpv4.yml, plato.yml) ; les resultats sont re-committes par le bot dans docs/bench/actions/.
- Les references de convergence (LES, Heston, MPPI) ne sont pas des solutions exactes : elles sont nommees telles quelles dans chaque rapport.
- Les ratios ZipNN dependent de la version/config (0.5.4 source vs wheel officiel 0.1.1) : la config de chaque chiffre est donnee avec le chiffre.
- Les resultats negatifs sont conserves (voir NEGATIVE-RESULTS.md) : non-monotonie MPPI, pas de gain de vitesse M-02/M-08, pas de convergence M-21, biais Heston, etc.

## 8. Reproduction

```powershell
# Feed / dashboard
python docs/check_feed.py

# Un script scientifique sur la CI
gh workflow run bench.yml -f scripts="j36_hear_the_drum" -f repeats=3

# Compression XENO vs zstd/lzma sur un checkpoint HF
gh workflow run compress.yml -f model=LiquidAI/LFM3-1.7B

# Baseline ZipNN sur le meme checkpoint
gh workflow run zipnn.yml -f model=LiquidAI/LFM3-1.7B

# Courbe XPv4 vs T (donnees reelles Qwen)
gh workflow run xpv4.yml -f Ts="2048 4096 8192 8960"

# Plato a une dimension D
gh workflow run plato.yml -f D=256

# Recompiler ce compendium
python tools/build_compendium.py
```
