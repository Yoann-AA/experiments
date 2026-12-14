# Colab notebooks (T4)

Open any notebook in [Colab](https://colab.research.google.com/) (`File -> Upload notebook`)
or from GitHub (`Open in Colab` on the raw URL). Each one clones this repo and installs its
own dependencies, so nothing is needed besides a Colab runtime.

| notebook | runs | typical time |
|---|---|---|
| `01_science_heavy.ipynb` | J-09 (8M), J-10 (2^22), J-33 sweep to n=13 | ~10-20 min |
| `02_plato_qwen.ipynb` | Plato rotation/scale on Qwen, D sweep, XPv4 atlas | ~10-20 min (GPU) |
| `03_xpv4_cpp.ipynb` | the XPv4 C harness on real Q/K/V | ~2 min |
| `04_xeno_codec.ipynb` | baseline codecs (zstd, lzma, ZipNN) on a 2nd model; XENO needs the private codec | ~5 min |

Sizes are set from measured peaks (standard Colab has ~12.7 GB of RAM): J-09 at 16M peaked
at 15.6 GB, J-10 at 2^23 at 12.76 GB, and J-33 at n=14 was OOM-killed on a 16 GB runner.
High-RAM runtimes can go further, but that has not been measured.
