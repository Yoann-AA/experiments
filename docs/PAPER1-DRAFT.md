# XENO: Exact BF16 Bucket-Factored Arithmetic with a GPR-Only tANS Codec for Lossless Weight Compression

**Draft for submission — Paper 1.** Target venue: ICML 2027 or TMLR (roadmap/submission-roadmap.md §2).
**Author:** Romain Abdel-Aal. **Draft date:** December 2026.

> Every number below is followed by the file it comes from. Where a number does not exist in
> the sources, the text says "to be measured" instead of guessing.

---

## Abstract

Large language models ship as hundreds of megabytes of BF16 weights, and a lossless codec has to be exact: any bit flipped changes the model. We present XENO, a lossless BF16 codec built on three ideas. Bucket-factored arithmetic regroups the dot product by exponent class, so every partial sum is an integer and the result is exact by the distributive law; 1T == 8T associativity was verified, the Kulisch-style accumulator is immune to cancellation, and a Freivalds check in F_{2^61-1} certifies the result. A tANS decoder uses only general-purpose registers, with an 8 KiB L1 table, and a 3-bit AVX2 unpacker uses vpshufb and vpmullw without vpsrlvd. On Qwen2.5-0.5B (169 BF16 tensors, 987.9 MB) XENO reaches ratio 0.6664 with a bit-exact roundtrip, against 0.7714 for zstd-19 and 0.7078 for lzma-9; the measured compression throughput ranges from 53.3 to 244 MB/s across two runs on different machines (the ratio is the reproducible claim, the speed is machine-dependent). ZipNN ties the ratio (0.6661) at 296.6 MB/s. On a 4 MiB-L3 laptop CPU the compressed paths are ALU-bound, so the memory-traffic benefit is not observed (1.05x-1.27x not confirmed).

---

## 1. Introduction

### 1.1 Problem

A BF16 weight is `w = 2^{E-134} m` with `m = (-1)^S (128+M)` and `|m| in [128,255]`
(TOP10-DEEP-ANALYSIS.md §17). A dot product over such weights mixes exponent scales, so a
naive float accumulator loses low bits to rounding, and the loss is worst exactly where the
summands cancel. Lossless compression of a checkpoint must therefore be paired with an
arithmetic path that is *exact*, not merely accurate: a codec whose roundtrip changes a bit
changes the model.

The practical question of this paper is narrow and measurable: on a real `.safetensors`
checkpoint, how much does XENO compress, how fast, and is the roundtrip bit-exact?

### 1.2 Contribution

1. **Bucket-factored BF16 arithmetic.** Grouping products by exponent class makes every
   partial sum an integer, so the result is exact by the distributive law and independent of
   summation order. The roadmap records `1T == 8T` associativity as verified, Kulisch
   immunity to cancellation, and an exact Freivalds verification in `F_{2^61-1}`
   (roadmap/submission-roadmap.md §2).
2. **A GPR-only tANS decoder** using `_bzhi_u64` and an 8 KiB table that fits in L1, plus a
   **3-bit AVX2 unpacker** built from `vpshufb` and `vpmullw`, with no `vpsrlvd`
   (roadmap/submission-roadmap.md §2).
3. **An honest measurement on a real checkpoint**: XENO beats zstd-19 and lzma-9 on ratio
   *and* speed, ties ZipNN on ratio, and loses to ZipNN on speed
   (roadmap/I-04-zipnn-result.md).

---

## 2. Method

### 2.1 Bucket-factored arithmetic (`1T == 8T`)

For BF16 vectors, write each weight as `w_i = 2^{E_i-134} m_i` and each input as
`x_i = 2^{F_i-134} n_i`. Then

```
<W,x> = sum_{a,b} 2^{E_a+F_b-268} B_ab ,   B_ab = sum_{i in (a,b)} m_Wi m_Xi
```

(TOP10-DEEP-ANALYSIS.md §17). Each `B_ab` is an integer sum, so it is exact in a fixed-width
accumulator and independent of order. This is the property behind the `1T == 8T` claim
(roadmap/submission-roadmap.md §2): the same bucket result is reached whatever the thread
count, because integer addition is associative and commutative.

The exactness envelope is a derivation, not a measurement: `|B_ab| <= N * 255^2 < 2^63`
iff `N < 1.4e14` (TOP10-DEEP-ANALYSIS.md §17). At `N = 2^20` products, `max |B_ab| = 2^23.5`
was measured against the `15.99 + log2(N) = 2^36` bound, i.e. 12 bits of margin at N=1M
(TOP10-DEEP-ANALYSIS.md, Experiment E13).

Cancellation is the stress test. On `[+1e18, pi, -1e18]` cast to BF16, the float32 sum is 0,
the float64 sum is 0, and the bucket result equals `bf16(pi) = 3.140625` exactly
(TOP10-DEEP-ANALYSIS.md, E13). On `N = 2^20` random products the bucket reconstruction is
bit-identical to a Kulisch long accumulator (TOP10-DEEP-ANALYSIS.md, E13).

Top-7 exponent coverage was measured at 97.89% on `N(0,0.02^2)` against 97.87% claimed
(TOP10-DEEP-ANALYSIS.md, E13) — an independent reproduction, not a new claim.

The same regrouping generalizes to integers: with `w`-bit digits the bucket is a position
`b = j+k`, the required width is `2w + log2(N)`, and exactness was checked against a
schoolbook reference with carry after every product for widths 64..2048 bits and N up to 8000
(TOP10-REPORT.md, E12). Speed at N=2000 (best of 30 runs): the AVX2 kernel is 1.3-1.5x faster
than schoolbook at 1024-2048 bits, and no faster at small widths (TOP10-REPORT.md, E12).

### 2.2 Verification: Freivalds in `F_{2^61-1}`

The bucket result is certified by an exact Freivalds check over the prime field
`F_{2^61-1}` (roadmap/submission-roadmap.md §2). The deep analysis notes that this is
standard Freivalds applied to the factorized product, so we present it as a verification
mechanism, not as a new identity (TOP10-DEEP-ANALYSIS.md §17).

### 2.3 Entropy coding: tANS decoder, 100% GPR

The decoder uses only general-purpose registers, `_bzhi_u64` for bit extraction, and a table
of 8 KiB that stays resident in L1 (roadmap/submission-roadmap.md §2). The table size is set
by the zero-gap invariant `7 + 5*11 = 62 < 64`, which proves that 5 lanes is the exact maximum
at `TLOG=11` (TOP10-DEEP-ANALYSIS.md §17). The permutation `phi_32` was verified
exhaustively over all `2^32` patterns (TOP10-DEEP-ANALYSIS.md §17).

### 2.4 3-bit unpacker in AVX2

The unpacker uses `vpshufb` and `vpmullw` and avoids `vpsrlvd`
(roadmap/submission-roadmap.md §2). Avoiding the variable shift is a systems choice: the
prototype is 1.375 B/weight for Top7-3Bit (experiments/docs/I-06-l3-vs-dram-result.md).

### 2.5 Codec format and degenerate cases

The v7 format spends a 4-bit code on the exponent, i.e. 50% of a 16-bit value, which gives a
compression floor of 0.5031 on degenerate input. Per block, the encoder arbitrates between
`{v7, v7e, raw}` (`xeno_cross.h` L155) and falls back to raw for incompressible data, so no
expansion occurs (experiments/docs/I-03-e0-edge-cases.md). The range coder never divides by
zero because `xeno_v7e_norm` guarantees `f[s] >= 1` for every symbol present (L201)
(experiments/docs/I-03-e0-edge-cases.md).

---

## 3. Measured results

**Setup.** Qwen2.5-0.5B, 169 BF16 tensors with at least 4096 elements, 987.9 MB raw. Machine:
Intel i7-7660U (Kaby Lake, 2 cores / 4 threads, 4 MiB L3), 16 GB RAM. Single runs unless
stated (docs/paper1-benchmark-report.md). Tensors below 4096 elements are excluded, which
makes the global ratio slightly optimistic (experiments/docs/I-02-safetensors-result.md).

### 3.1 Table 1 — Codec comparison on the same checkpoint (multi-thread)

| Codec | Size | Ratio | Throughput | Roundtrip bit-exact |
|---|---|---|---|---|
| raw | 987.9 MB | 1.0000 | — | — |
| **XENO** | **658.4 MB** | **0.6664** | **53.3 MB/s** | **yes** |
| ZipNN 0.5.4 | 658.0 MB | 0.6661 | 296.6 MB/s | **not verified** |
| zstd -19 | 762.1 MB | 0.7714 | 0.7 MB/s | yes |
| zstd -3 | 766.3 MB | 0.7756 | ~109 MB/s | yes |
| lzma -9 | 699.2 MB | 0.7078 | 0.5 MB/s | yes |

Sources: XENO / zstd / lzma rows from experiments/docs/I-02-safetensors-result.md and
docs/paper1-benchmark-report.md §1; ZipNN row from roadmap/I-04-zipnn-result.md; zstd -3 row
from docs/paper1-benchmark-report.md §1. Ratios are deterministic and cross-checked (stdout =
sum of the per-tensor JSONL, 169 lines: experiments/docs/I-02-safetensors-result.md).

Reading: XENO is 33.4% smaller than raw, against 29.2% for lzma -9 and 22.9% for zstd -19,
and is about 76x faster than zstd -19 and 107x faster than lzma -9 in multi-thread
(experiments/docs/I-02-safetensors-result.md). Against ZipNN the ratio difference is 0.0003
(about 0.04%) in XENO's disfavor and ZipNN is about 5.6x faster
(roadmap/I-04-zipnn-result.md).

### 3.2 Table 2 — Equal-thread throughput (1 thread each, 3 runs, median)

| Codec | Ratio | Median MB/s | Std MB/s |
|---|---|---|---|
| XENO | 0.6664 | 46.1 | 19.2 |
| ZipNN | 0.6661 | 102.7 | 52.7 |
| zstd -3 | 0.7756 | 109.2 | 63.3 |
| zstd -19 | 0.7693 | 1.0 | 0.37 |

Source: experiments/docs/G2-G4-fair-thread-stats.md. At equal threads XENO is about 2.2x
slower than ZipNN at equal ratio (same source). The run-to-run variance is large: run 2 was
about 2x faster for *all* codecs, which points to turbo boost or throttling rather than to a
property of the codecs (experiments/docs/G2-G4-fair-thread-stats.md). zstd-19 is 0.7693 here
and 0.7714 in Table 1; the difference is likely compressor state or tensor order, so zstd-19
should be quoted as approximately 0.769-0.771, not to the fourth digit
(experiments/docs/G2-G4-fair-thread-stats.md).

### 3.3 Table 3 — Degenerate / E=0 cases

| Case | raw (B) | compressed (B) | Ratio | bit-exact |
|---|---|---|---|---|
| all_zeros (E=1 symbol) | 65536 | 32972 | 0.5031 | yes |
| all_0x3F80 (const 1.0) | 65536 | 32972 | 0.5031 | yes |
| two_symbols (E=2) | 65536 | 37068 | 0.5656 | yes |
| single_symbol_block (E=1 block) | 32768 | 16486 | 0.5031 | yes |
| near_uniform (E=16 flat) | 65536 | 32972 | 0.5031 | yes |
| random_control (dense) | 65536 | 65568 | 1.0005 | yes |

Source: experiments/docs/I-03-e0-edge-cases.md. The random control stays at 1.0005, so the
block arbitration chooses raw and never expands. "E=0" is interpreted there as
degenerate/sparse histograms; if the intended meaning is different, it must be specified
(experiments/docs/I-03-e0-edge-cases.md).

### 3.4 L3 vs DRAM: the honest range is 1.05x-1.27x, and it was not reproduced

The roadmap quotes an observed range of **1.05x-1.27x** against Raw 4-acc FMA
(roadmap/submission-roadmap.md §2). On this machine it did not reproduce:

- **Compressed GEMV (Top7-3Bit) vs Raw 4-acc FMA**, ms per GEMV, best of:

  | N (weights) | raw | fused | avx2 | avx2/raw |
  |---|---|---|---|---|
  | 65 K (128 KiB, cache) | 0.080 | 0.422 | 0.218 | 2.71x |
  | 1 M (2 MiB, L3) | 1.366 | 7.121 | 4.038 | 2.96x |
  | 16 M (32 MiB, DRAM) | 24.31 | 123.1 | 71.58 | 2.94x |

  The compressed GEMV is about 2.9x *slower* than raw across the whole range, i.e. the 3-bit
  unpacking is ALU-bound even in DRAM. Accuracy vs f64: err <= 1.4e-4
  (roadmap/I-06-l3-vs-dram-result.md).

- **XENO decompression vs raw bandwidth**, BF16 synthetic Gaussian, best of:

  | size | raw BW GB/s | XENO decomp GB/s | ratio | comp ratio | regime |
  |---|---|---|---|---|---|
  | 1 MB | 5.81 | 0.44 | 0.077 | 0.6618 | L3 |
  | 4 MB | 4.28 | 0.47 | 0.109 | 0.6620 | L3 |
  | 16 MB | 3.83 | 0.48 | 0.125 | 0.6621 | NT threshold |
  | 64 MB | 3.38 | 0.40 | 0.119 | 0.6621 | DRAM |
  | 256 MB | 2.99 | 0.41 | 0.139 | 0.6621 | DRAM |

  The memory hierarchy is visible in the raw bandwidth (5.81 to 2.99 GB/s), but XENO
  decompression stays flat at about 0.4 GB/s: it is compute-bound on range decoding, not
  memory-bound (roadmap/I-06-l3-vs-dram-result.md).

Conclusion: the memory-traffic reduction does not translate into a speed gain on this CPU.
The 1.05x-1.27x figure probably comes from other hardware or another kernel and must be
re-measured on the target machine before it can be claimed
(roadmap/I-06-l3-vs-dram-result.md).

### 3.5 Secondary result: KV-cache compression

During decoding, on a 512-token Qwen prefix with 128 continuation tokens, XENO on the BF16
payload gives 8.09 KB/token at +0.04% PPL (9.604 vs 9.600 for fp32), against 12.00 KB/token
for fp16, 6.00 for int8 per-tensor (+1.07%) and 3.00 for int4 per-tensor (+44.7%). XENO
compresses the fp32 cache 2.97x (TOP10-REPORT.md, E3).

---

## 4. Limitations

- **Single runs, no confidence intervals** except Table 2. Throughputs are a snapshot of one
  modest machine (docs/paper1-benchmark-report.md; experiments/docs/I-02-safetensors-result.md).
- **The hardware is unfavorable.** The i7-7660U has 4 MiB L3 and no AVX-512; server-class
  numbers are to be measured (docs/paper1-benchmark-report.md; experiments/docs/G2-G4-fair-thread-stats.md).
- **ZipNN roundtrip is not verified here.** On the mingw build (0.5.4) 75% of bytes differed
  after decompression, so ZipNN is used as a ratio/size baseline only. The official wheel
  0.1.1 was later found bit-exact for float32, float16, uint8, int16 and a weight-like matrix
  (docs/paper1-benchmark-report.md §4; experiments/docs/NEGATIVE-RESULTS.md, G1).
- **The L3/DRAM measurement of decompression uses synthetic BF16**, not real weights; only
  the size matters for the memory regime, and the compression ratio 0.662 matches the real
  0.6664 (roadmap/I-06-l3-vs-dram-result.md).
- **The GEMV measurement uses the Top7-3Bit prototype (e19), not the final v7 codec**
  (roadmap/I-06-l3-vs-dram-result.md).
- **Compression throughput is machine-dependent and is reported as a measured range**:
  53.3 MB/s (experiments/docs/I-02-safetensors-result.md) to 244 MB/s (TOP10-REPORT.md, E7),
  for the same checkpoint and the same ratio 0.6664. The ratio is deterministic and agreed
  by both runs; the speed is not, and the paper quotes the range rather than a single number
  until one clean re-measurement on a stated machine resolves it (to be measured).
- **No memory-traffic win is claimed**: the 1.05x-1.27x range is not reproduced
  (roadmap/I-06-l3-vs-dram-result.md).
- **Novelty is systems-level.** As pure mathematics the bucket regrouping is the distributive
  law, the Kulisch accumulator is known (ExBLAS/XBLAS) and the Freivalds check is standard;
  the new and non-trivial parts are the GPR-only tANS decoder, the `vpsrlvd`-free unpacker,
  the zero-gap invariant and the exhaustive `phi_32` verification
  (TOP10-DEEP-ANALYSIS.md §17).
- **Tensors below 4096 elements are excluded**, so the ratio is slightly optimistic
  (experiments/docs/I-02-safetensors-result.md).

---

## 5. Conclusion

On a real Qwen2.5-0.5B checkpoint, XENO compresses BF16 weights to ratio 0.6664 with a
bit-exact roundtrip, beating zstd-19 (0.7714) and lzma-9 (0.7078) on both ratio and speed, and
tying ZipNN (0.6661) on ratio while being about 5.6x slower
(roadmap/I-04-zipnn-result.md; experiments/docs/I-02-safetensors-result.md). The exactness
machinery is validated on cancellation and random inputs
(TOP10-DEEP-ANALYSIS.md, E13). The speed argument from compression, however, is not
supported on a laptop-class CPU: the compressed paths are ALU-bound and the 1.05x-1.27x
range was not reproduced (roadmap/I-06-l3-vs-dram-result.md). The claim we defend is
therefore "XENO beats zstd/lzma on ratio and speed, and matches ZipNN on ratio", not "XENO
beats all baselines".

---

## Sources cited

- roadmap/submission-roadmap.md (§2)
- roadmap/ISSUES.md (M7: I-02 to I-07)
- roadmap/I-04-zipnn-result.md
- roadmap/I-06-l3-vs-dram-result.md
- experiments/docs/I-02-safetensors-result.md
- experiments/docs/I-03-e0-edge-cases.md
- experiments/docs/paper1-benchmark-report.md
- experiments/docs/G2-G4-fair-thread-stats.md
- experiments/docs/NEGATIVE-RESULTS.md (G1, G2+G4)
- TOP10-REPORT.md (E3, E7, E12)
- TOP10-DEEP-ANALYSIS.md (§17, E13)

---

## Note finale (français) — ce qui reste « à mesurer »

- **Débit XENO en compression** : 53.3 MB/s (I-02) contre 244 MB/s (TOP10 E7) — écart non résolu ; le ratio 0.6664 est identique dans les deux runs, seule la vitesse dépend de la machine, donc une re-mesure propre sur une machine nommée tranchera.
- **Matériel cible** : débits sur serveur AVX-512 / plus de cœurs, et re-mesure de la plage L3 vs DRAM 1.05x-1.27x sur la machine de référence.
- **ZipNN** : roundtrip bit-exact sur le wheel officiel pour BF16 (le build mingw n'est pas fiable, G1).
- **L3/DRAM** : refaire la courbe de décompression sur des poids réels au lieu de BF16 synthétique.
- **Médianes** : N runs stables (Table 2 n'a qu'un outlier sur 3 runs).
- **Kernel final** : mesurer le codec v7 final plutôt que le prototype Top7-3Bit (e19).
- **Cas E=0** : confirmer la définition exacte de E attendue par la roadmap.
- **Tenseurs < 4096 éléments** : chiffrer leur impact sur le ratio global.
