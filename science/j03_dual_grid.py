"""J-03 grid driver: ellipsoid (dual-norm) vs ball bound over d x B x seed.

No logic lives here: the bounds and the pruning rule are j03_xpv4_factorized's own
run_ext(). One CSV line per cell, then aggregates per criterion.

usage: python science/j03_dual_grid.py [delta]
"""
import sys

from j03_xpv4_factorized import T, run_ext

delta = float(sys.argv[1]) if len(sys.argv) > 1 else 1e-4
rows = []
print(f"# delta = {delta:g}")
print("d,B,seed,crit,false_neg,nblk,pruned_blocks,opened_pct,rel_err,time_s")
for d in (16, 32, 64):
    for B in (8, 16, 32):
        for seed in (0, 1, 2):
            for crit in ("ball", "ell"):
                fn, frac, err, dt = run_ext(d, B, delta=delta, seed=seed, bound=crit)
                nblk = T // B
                rows.append((crit, fn, frac, err))
                print(f"{d},{B},{seed},{crit},{fn},{nblk},{round((1 - frac) * nblk)},{100*frac:.2f},{err:.2e},{dt:.2f}")
print("# aggregate over the 27 cells of each criterion")
for crit in ("ball", "ell"):
    r = [x for x in rows if x[0] == crit]
    print(f"# {crit}: false_neg total {sum(x[1] for x in r)}, "
          f"opened mean {100*sum(x[2] for x in r)/len(r):.1f}% "
          f"(min {100*min(x[2] for x in r):.1f}%, max {100*max(x[2] for x in r):.1f}%), "
          f"max rel_err {max(x[3] for x in r):.2e}")
