# J-33 scale-up: exact 40-qubit spin-glass solver

Date: 2026-12-13 · Machine: 2 cores, 16 GB RAM · Script: `experiments/science/j33_spinglass.py`

The paper instance is 40 qubits with D_cut=8; this script is the D_cut=4 version
(two n-qubit halves coupled only across 4 boundary spins). The dense reference
matrix is (2^n × 2^n), so the memory ceiling here is set by that square.

## Results (all measured on this machine, final script version)

| qubits | Emin match | pruning % | runtime | peak MB |
|-------:|:----------:|----------:|--------:|--------:|
| 24 | ✅ True | 99.96 | 12.1 s | 533 |
| 26 | ✅ True | 99.997 | 25.6 s | 2088 |
| 28 | ✅ True | 99.99 | 229.0 s | 6058 |

Emin match = the pruned branch-and-bound ground state equals the brute-force
minimum over the full energy matrix (`abs(best - Emin) < 1e-9`). Pruning % =
1 − opened pairs / all chunk pairs:

| qubits | chunk pairs opened / total | Emin (exact) |
|-------:|---------------------------:|-------------:|
| 24 | 28 / 65 536 | −56.839049 |
| 26 | 8 / 262 144 | −61.823571 |
| 28 | 68 / 1 048 576 | −70.199056 |

## Exact commands

```powershell
# 24 qubits (default, unchanged)
python experiments/science/j33_spinglass.py

# 26 / 28 qubits (qubits per half = 13 / 14)
python experiments/science/j33_spinglass.py 13
python experiments/science/j33_spinglass.py 14

# with wall time + peak RSS measurement (psutil poller, 50 ms)
python C:\Users\Yuri\AppData\Local\Temp\opencode\run_peak.py experiments\science\j33_spinglass.py 14
```

The script prints its own verification lines, e.g. at 28 qubits:

```
exact (brute): Emin = -70.199056   lnZ(4.0) = 281.928844   over 268435456 states
bounds valid: UB >= max True, LB <= min True
ground state: Emin=-70.199056 (exact -70.199056, match=True)  chunk pairs evaluated 68/1048576
Gibbs: pairs opened 100.00%   lnZ err = 0.00e+00   pruned-mass bound 0.00e+00
```

## Edits to the script (default behaviour unchanged)

1. **Size parameter** (the script had no option): `nA = nB = int(sys.argv[1]) if len(sys.argv) > 1 else 12`,
   plus `D_cut = 4`, and the hard-coded boundary slices `8:12` / `0:4` were rewritten as
   `nA-D_cut:nA` / `:D_cut` so they follow the size. Default 12 per half = 24 qubits, exactly as before.
2. **`del cross`** after `LB` is computed: `cross` is dead there and the logZ line holds several
   full-size temporaries at once. This frees one (NA×NB) array. Output is bit-identical at 24 qubits
   (verified by rerun); peak at 24q dropped 661 → 533 MB.

## Verification (step 4)

The script already contains the independent check: it computes `Emin = E.min()` over the full dense
matrix (brute force, 16.7M / 67M / 268M states) and separately the pruned branch-and-bound `best`,
then asserts `match=abs(best-Emin)<1e-9` → True at every size. The upper/lower bound validity checks
(`UB >= max`, `LB <= min` over every chunk pair) also print True at every size.

Caveat: both sides share the same energy-matrix construction, so this verifies the *pruning* is exact,
not the physics model. Peak MB is the process RSS sampled every 50 ms by an external poller (psutil),
so a spike shorter than the sampling interval could be missed; 6058 MB at 28q matches the
array-count estimate (±10%), so the measurement is consistent.

## How far it goes

**28 qubits (14 per half) is the ceiling on a 16 GB machine.** At 30 qubits (15 per half) the dense
matrix is 32768² float64 = 8.6 GB, and the construction/logZ expressions hold three of them at once
→ ≈ 26 GB (arithmetic estimate, not run: it does not fit). 28q used 6.1 GB and 3.8 min, inside the
8 GB / 10 min budget.

## Verdict

Exactness holds at all three measured sizes: the pruned search reproduces the brute-force ground
state with 99.96 % / 99.997 % / 99.99 % of chunk pairs pruned, and the bound-validity and
pruned-mass guarantees are satisfied. Scaling 24 → 28 qubits is 16× more states with no loss of
exactness. The Gibbs/logZ pruning is still ineffective at β=4 (100 % of pairs opened at every size),
matching the registry note `logZ non`; that part did not benefit from the scale-up.
