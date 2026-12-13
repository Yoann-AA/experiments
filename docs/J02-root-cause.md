# J02 - Root cause of XPv4 hits=4/16 at B=16 on real QKV

Date: 2026-12-13
Source under test: `top10/xpv4_real/xp_d128_gqa.c` (read-only copy used for builds)
Data: `top10/i08_qkv_D128_T4096_real.bin` (6,291,456 bytes = 3 x 4096 x 128 x float32 LE; T=4096, D=128)

## Environment

- CPU: Intel(R) Core(TM) i7-7660U CPU @ 2.50GHz (no AVX-512 -> the AVX2 path runs; `xp512.o` is linked but the runtime dispatch never selects it).
- gcc 15.2.0 (MinGW-w64).
- `N_TOK=4096` -> `N_PAGES=16`, `N_CHUNKS=256`, `PAGE_SZ=256`, `CHUNK_SZ=16`.

## Commands

All builds in `C:\Users\Yuri\AppData\Local\Temp\opencode\j02`:

```powershell
Copy-Item C:\Users\Yuri\Documents\papersclean\top10\xpv4_real\xp_d128_gqa.c      .
Copy-Item C:\Users\Yuri\Documents\papersclean\top10\xpv4_real\xp512_d128.c      .
Copy-Item C:\Users\Yuri\Documents\papersclean\top10\xpv4_real\xp512_d128.h      .

gcc -O3 -mavx512f -mavx512bw -mavx512vnni -c xp512_d128.c -o xp512.o

gcc -O3 -march=native -fopenmp -DN_TOK=4096 xp_d128_gqa.c xp512.o -lm -o xp_i8.exe
gcc -O3 -march=native -fopenmp -DN_TOK=4096 -DXP_FP32_RERANK xp_d128_gqa.c xp512.o -lm -o xp_rr.exe

# instrumented copy (J02 diagnostics only, no logic changed)
gcc -O3 -march=native -fopenmp -DN_TOK=4096 -DJ02 xp_d128_gqa.c xp512.o -lm -o xp_i8_j02.exe
gcc -O3 -march=native -fopenmp -DN_TOK=4096 -DJ02 -DXP_FP32_RERANK xp_d128_gqa.c xp512.o -lm -o xp_rr_j02.exe

# counter-experiment: exact FP32 page probe
gcc -O3 -march=native -fopenmp -DN_TOK=4096 -DPROBE_FP32 xp_d128_gqa.c xp512.o -lm -o xp_i8_pf32.exe
gcc -O3 -march=native -fopenmp -DN_TOK=4096 -DXP_FP32_RERANK -DPROBE_FP32 xp_d128_gqa.c xp512.o -lm -o xp_rr_pf32.exe
```

## Reproduction of the known facts

`.\xp_i8.exe` (default int8):

```
[D=128 B= 1] ... hits=1/1 | min_cos=0.998636 | max_dlogZ=0.99817 | ck=178
[D=128 B= 8] ... hits=2/8 | min_cos=0.998409 | max_dlogZ=1.35229 | ck=1447
[D=128 B=16] ... hits=4/16 | min_cos=0.994773 | max_dlogZ=1.70679 | ck=2907
```

`.\xp_rr.exe` (`-DXP_FP32_RERANK`):

```
[D=128 B= 1] ... hits=1/1 | min_cos=1.000000 | max_dlogZ=0.00000 | ck=178
[D=128 B= 8] ... hits=2/8 | min_cos=1.000000 | max_dlogZ=0.00006 | ck=1447
[D=128 B=16] ... hits=4/16 | min_cos=1.000000 | max_dlogZ=0.00006 | ck=2907
```

Both reproduce: 1/1, 2/8, 4/16. The value/logZ are exact under rerank (min_cos 1.0, dlogZ 6e-5), so the softmax weights are right; only the argmax is wrong.

## Instrumentation (J02)

Inserted into the temp copy only, guarded by `#ifdef J02`:

- `j02_opened[b*N_TOK+tok]` set whenever a token is exactly scored in the chunk pass (both the rerank per-token path and the `s_arr` path).
- `j02_pactive[b*N_PAGES+p]` set whenever a page passes the page bound and enters the chunk loop for query b.
- Once per batch size (first call), for every b it brute-forces the true FP32 max over all 4096 tokens (`bfmax`, `bfarg`), then reports:
  - `page=bfarg/PAGE_SZ`, `top8rank` = position of that page in the probe's `global_top8` (or -1),
  - `pactive`, `opened` for the true token,
  - `ubp` = `page_ub_128` of the true page, `m_best`, `page_thr = m_best - CUT*rel`,
  - `probe_targ` (score the probe gave the true token: int8 unless `PROBE_FP32`), `s_i8_targ`, `s_f32_targ`,
  - `chunk` = `bfarg/CHUNK_SZ`, `ubc` = chunk bound, `mean_c` = chunk mean score, `chunk_thr = m_best - DELTA_CUT*rel`,
  - `l0max`, `l0arg` = max over threads of `t_l0max/t_l0arg`, `in_l0arg` = whether `bfarg` appears as any thread's `t_l0arg`,
  - `arg_best` = probe winner that seeds the final election.

## Measurements at B=16

### Default int8 build (`xp_i8_j02.exe`)

```
[j02] B=16 b=0  bfmax=762.351562 bfarg=7   page=0 top8rank=0 pactive=1 opened=1 ubp=821.248169 m_best=763.791687 page_thr=742.791687 | probe_targ=763.791687 s_i8_targ=763.791687 s_f32_targ=762.351562 | chunk=0 ubc=807.246948 mean_c=759.884216 chunk_thr=758.791687 | l0max=763.791687 l0arg=7   in_l0arg=1 arg_best=7
[j02] B=16 b=1  bfmax=760.954285 bfarg=8   page=0 top8rank=0 pactive=1 opened=1 ubp=820.229553 m_best=762.158630 page_thr=741.158630 | probe_targ=761.770874 s_i8_targ=761.770874 s_f32_targ=760.954285 | chunk=0 ubc=806.152039 mean_c=758.411255 chunk_thr=757.158630 | l0max=762.158630 l0arg=121 in_l0arg=0 arg_best=121
[j02] B=16 b=2  bfmax=726.838684 bfarg=9   page=0 top8rank=0 pactive=1 opened=1 ubp=785.998962 m_best=728.355469 page_thr=707.355469 | probe_targ=727.730530 s_i8_targ=727.730530 s_f32_targ=726.838684 | chunk=0 ubc=771.966980 mean_c=723.890869 chunk_thr=723.355469 | l0max=728.355469 l0arg=122 in_l0arg=0 arg_best=122
[j02] B=16 b=3  bfmax=743.710083 bfarg=5   page=0 top8rank=0 pactive=1 opened=1 ubp=802.837219 m_best=745.013184 page_thr=724.013184 | probe_targ=745.013184 s_i8_targ=745.013184 s_f32_targ=743.710083 | chunk=0 ubc=788.748169 mean_c=740.081299 chunk_thr=740.013184 | l0max=745.013184 l0arg=5   in_l0arg=1 arg_best=5
[j02] B=16 b=4  bfmax=747.717651 bfarg=124 page=0 top8rank=0 pactive=1 opened=1 ubp=806.466492 m_best=748.737671 page_thr=727.737671 | probe_targ=748.198975 s_i8_targ=748.198975 s_f32_targ=747.717651 | chunk=7 ubc=788.544128 mean_c=742.617493 chunk_thr=743.737671 | l0max=748.737671 l0arg=7   in_l0arg=0 arg_best=7
[j02] B=16 b=5  bfmax=734.860718 bfarg=7   page=0 top8rank=0 pactive=1 opened=1 ubp=793.750854 m_best=736.652222 page_thr=715.652222 | probe_targ=736.060242 s_i8_targ=736.060242 s_f32_targ=734.860718 | chunk=0 ubc=778.560364 mean_c=729.679260 chunk_thr=731.652222 | l0max=736.652222 l0arg=12  in_l0arg=0 arg_best=12
[j02] B=16 b=6  bfmax=750.266846 bfarg=8   page=0 top8rank=0 pactive=1 opened=1 ubp=809.196106 m_best=751.713196 page_thr=730.713196 | probe_targ=750.738586 s_i8_targ=750.738586 s_f32_targ=750.266846 | chunk=0 ubc=793.554199 mean_c=744.327515 chunk_thr=746.713196 | l0max=751.713196 l0arg=12  in_l0arg=0 arg_best=12
[j02] B=16 b=7  bfmax=771.285400 bfarg=14  page=0 top8rank=0 pactive=1 opened=1 ubp=831.127625 m_best=772.711792 page_thr=751.711792 | probe_targ=772.099976 s_i8_targ=772.099976 s_f32_targ=771.285400 | chunk=0 ubc=814.769714 mean_c=764.686707 chunk_thr=767.711792 | l0max=772.711792 l0arg=127 in_l0arg=0 arg_best=127
[j02] B=16 b=8  bfmax=776.589233 bfarg=15  page=0 top8rank=0 pactive=1 opened=1 ubp=838.018372 m_best=778.013123 page_thr=757.013123 | probe_targ=777.441956 s_i8_targ=777.441956 s_f32_targ=776.589233 | chunk=0 ubc=821.059570 mean_c=769.150452 chunk_thr=773.013123 | l0max=778.013123 l0arg=128 in_l0arg=0 arg_best=128
[j02] B=16 b=9  bfmax=757.119202 bfarg=16  page=0 top8rank=0 pactive=1 opened=1 ubp=817.719543 m_best=758.637329 page_thr=737.637329 | probe_targ=758.439453 s_i8_targ=758.439453 s_f32_targ=757.119202 | chunk=1 ubc=801.083008 mean_c=752.415894 chunk_thr=753.637329 | l0max=758.637329 l0arg=12  in_l0arg=0 arg_best=12
[j02] B=16 b=10 bfmax=758.413635 bfarg=130 page=0 top8rank=0 pactive=1 opened=1 ubp=819.351013 m_best=760.373718 page_thr=739.373718 | probe_targ=760.208679 s_i8_targ=760.208679 s_f32_targ=758.413635 | chunk=8 ubc=801.173401 mean_c=752.632019 chunk_thr=755.373718 | l0max=760.373718 l0arg=131 in_l0arg=0 arg_best=131
[j02] B=16 b=11 bfmax=727.875610 bfarg=18  page=0 top8rank=0 pactive=1 opened=1 ubp=787.150940 m_best=730.823669 page_thr=709.823669 | probe_targ=728.541870 s_i8_targ=728.541870 s_f32_targ=727.875610 | chunk=1 ubc=772.053833 mean_c=723.587158 chunk_thr=725.823669 | l0max=730.823669 l0arg=131 in_l0arg=0 arg_best=131
[j02] B=16 b=12 bfmax=782.566345 bfarg=14  page=0 top8rank=0 pactive=1 opened=1 ubp=841.152344 m_best=784.546692 page_thr=763.546692 | probe_targ=783.357544 s_i8_targ=783.357544 s_f32_targ=782.566345 | chunk=0 ubc=821.528748 mean_c=771.725586 chunk_thr=779.546692 | l0max=784.546692 l0arg=132 in_l0arg=0 arg_best=132
[j02] B=16 b=13 bfmax=756.540344 bfarg=20  page=0 top8rank=0 pactive=1 opened=1 ubp=816.593445 m_best=757.820435 page_thr=736.820435 | probe_targ=757.691895 s_i8_targ=757.691895 s_f32_targ=756.540344 | chunk=1 ubc=802.477539 mean_c=752.528137 chunk_thr=752.820435 | l0max=757.820435 l0arg=134 in_l0arg=0 arg_best=134
[j02] B=16 b=14 bfmax=740.524658 bfarg=134 page=0 top8rank=0 pactive=1 opened=1 ubp=800.351440 m_best=742.519226 page_thr=721.519226 | probe_targ=742.519226 s_i8_targ=742.519226 s_f32_targ=740.524658 | chunk=8 ubc=782.539124 mean_c=736.952881 chunk_thr=737.519226 | l0max=742.519226 l0arg=134 in_l0arg=1 arg_best=134
[j02] B=16 b=15 bfmax=760.613647 bfarg=135 page=0 top8rank=0 pactive=1 opened=1 ubp=820.491089 m_best=762.179382 page_thr=741.179382 | probe_targ=762.179382 s_i8_targ=762.179382 s_f32_targ=760.613647 | chunk=8 ubc=802.535950 mean_c=757.044739 chunk_thr=757.179382 | l0max=762.179382 l0arg=135 in_l0arg=1 arg_best=135
```

### Rerank build (`xp_rr_j02.exe`, `-DXP_FP32_RERANK`)

Same fields. The differences from the int8 table are in `l0max/l0arg/in_l0arg` (the chunk pass is FP32) while `m_best`/`arg_best` are still the int8 probe:

```
[j02] B=16 b=0  bfarg=7   ubp=821.248169 m_best=763.791687 | s_f32_targ=762.351562 | l0max=762.351562 l0arg=7   in_l0arg=1 arg_best=7
[j02] B=16 b=1  bfarg=8   ubp=820.229553 m_best=762.158630 | s_f32_targ=760.954285 | l0max=760.954285 l0arg=8   in_l0arg=1 arg_best=121
[j02] B=16 b=2  bfarg=9   ubp=785.998962 m_best=728.355469 | s_f32_targ=726.838684 | l0max=726.838684 l0arg=9   in_l0arg=1 arg_best=122
[j02] B=16 b=3  bfarg=5   ubp=802.837219 m_best=745.013184 | s_f32_targ=743.710083 | l0max=743.710083 l0arg=5   in_l0arg=1 arg_best=5
[j02] B=16 b=4  bfarg=124 ubp=806.466492 m_best=748.737671 | s_f32_targ=747.717651 | l0max=747.717651 l0arg=124 in_l0arg=1 arg_best=7
[j02] B=16 b=5  bfarg=7   ubp=793.750854 m_best=736.652222 | s_f32_targ=734.860718 | l0max=734.860718 l0arg=7   in_l0arg=1 arg_best=12
[j02] B=16 b=6  bfarg=8   ubp=809.196106 m_best=751.713196 | s_f32_targ=750.266846 | l0max=750.266846 l0arg=8   in_l0arg=1 arg_best=12
[j02] B=16 b=7  bfarg=14  ubp=831.127625 m_best=772.711792 | s_f32_targ=771.285400 | l0max=771.285400 l0arg=14  in_l0arg=1 arg_best=127
[j02] B=16 b=8  bfarg=15  ubp=838.018372 m_best=778.013123 | s_f32_targ=776.589233 | l0max=776.589233 l0arg=15  in_l0arg=1 arg_best=128
[j02] B=16 b=9  bfarg=16  ubp=817.719543 m_best=758.637329 | s_f32_targ=757.119202 | l0max=757.119202 l0arg=16  in_l0arg=1 arg_best=12
[j02] B=16 b=10 bfarg=130 ubp=819.351013 m_best=760.373718 | s_f32_targ=758.413635 | l0max=758.413635 l0arg=130 in_l0arg=1 arg_best=131
[j02] B=16 b=11 bfarg=18  ubp=787.150940 m_best=730.823669 | s_f32_targ=727.875610 | l0max=727.875610 l0arg=18  in_l0arg=1 arg_best=131
[j02] B=16 b=12 bfarg=14  ubp=841.152344 m_best=784.546692 | s_f32_targ=782.566345 | l0max=782.566345 l0arg=14  in_l0arg=1 arg_best=132
[j02] B=16 b=13 bfarg=20  ubp=816.593445 m_best=757.820435 | s_f32_targ=756.540344 | l0max=756.540344 l0arg=20  in_l0arg=1 arg_best=134
[j02] B=16 b=14 bfarg=134 ubp=800.351440 m_best=742.519226 | s_f32_targ=740.524658 | l0max=740.524658 l0arg=134 in_l0arg=1 arg_best=134
[j02] B=16 b=15 bfarg=135 ubp=820.491089 m_best=762.179382 | s_f32_targ=760.613647 | l0max=760.613647 l0arg=135 in_l0arg=1 arg_best=135
```

(Full rerank lines are identical to the int8 table in every other field; only `l0max`, `l0arg`, `in_l0arg` change.)

## Analysis

1. **The bounds are valid and nothing is pruned (rules out A).** For all 16 queries in both builds: `bfarg < 256`, i.e. the true max is in page 0; `top8rank=0`, `pactive=1`, `opened=1`. `ubp` (821.25, 820.23, ...) is above `bfmax` (762.35, 760.95, ...) in every row, and above `page_thr`. The true token is exactly scored in the chunk pass for every query. So it is never the case that the true page or token is skipped.

2. **Rerank: the exact winner is found but not elected (B).** The chunk pass records the true max in `t_l0arg` for all 16 queries (`in_l0arg=1` in every row), yet `arg_best` is the int8 probe winner for 12 of them. The final election (lines 827-839) starts with `final_max = m_best[b]`, `final_arg = arg_best[b]` and replaces them only if `t_l0max[t][b] > final_max`. `m_best` comes from the int8 page probe, `t_l0max` from the FP32 chunk pass. The int8 score of the true token exceeds its FP32 score in all 16 rows (e.g. b=1: 761.770874 vs 760.954285; b=14: 742.519226 vs 740.524658; range of the difference 0.47 to 1.99), so the FP32 maximum is always below the int8 probe maximum and is discarded. The 4 hits are exactly the queries where the int8 probe already happened to pick the true token (b=0,3,14,15).

3. **Default int8: same election, int8 ranking.** Both `m_best` and `t_l0max` are int8 there, so the election is self-consistent; the argmax is simply the int8 argmax. The true token is opened and scored, but another token has a higher int8 score (e.g. b=1: `s_i8_targ=761.770874` vs `m_best=762.158630`), so the argmax differs from the FP32 reference. This is int8 score inflation, not a pruning failure; it is the same score-domain defect in a milder form.

4. **Confirming counter-experiment.** Making the probe exact (`-DPROBE_FP32`):
   - with rerank: `hits=16/16 | min_cos=1.000000 | max_dlogZ=0.00006 | ck=3036`
   - with default int8 chunk scoring: `hits=4/16 | min_cos=0.994773 | max_dlogZ=1.70679 | ck=3036`

   With both stages in the same (FP32) domain the argmax is perfect. With the probe exact but the chunk pass still int8, the result stays 4/16, which shows the remaining misses come from int8 ranking in the chunk pass, not from the election.

## Verdict

**B - the true-max token is opened and exactly scored but not elected.**

- A is false: the true page and token are opened for all 16 queries (`pactive=1`, `opened=1`), and the page bound is above the true max in every row.
- Under `-DXP_FP32_RERANK` the true-max token appears in `t_l0arg` for **16/16** queries, but only 4 are elected, because `t_l0max` (FP32) is compared against `m_best` (int8 probe) with a strict `>` in the final election.
- In the default int8 build the same election returns the int8 argmax; the true token is still opened and scored, but its int8 score is lower than another token's.

The strict `>` itself is not the trigger: in the 16 B=16 rows every compared score differs (no ties).

## Residual notes / risk

- The true max landed in page 0 for all 16 queries in this data. That is measured, not assumed; it means this dataset does not exercise the case where the true page is outside the probe's top-8. The bounds were never the failure here, but a different dataset could still expose a bound issue that this one cannot.
- The J02 arrays (`j02_opened`, `j02_pactive`) are diagnostic-only allocations inside the copied file; the read-only source was not modified.
- Timing figures were not part of this investigation and are not reported.
