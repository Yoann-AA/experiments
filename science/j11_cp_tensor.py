"""J-11 / Greedy Rank-1 Dictionary Pursuit for 3D tensor CP factorization.

Approximate a 3D tensor by a sum of R rank-1 terms (CP), chosen GREEDILY: at each step
find the best rank-1 approximation of the residual (power iteration) and subtract it.
Measure reconstruction error vs R, and compare to HOSVD (Tucker) truncation at matched
rank to show greedy is simple but suboptimal. Every number measured.
"""
import argparse
import time

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--inits", type=int, default=1, help="random inits per rank-1 term (work is split, not added)")
ap.add_argument("--seed", type=int, default=0)
args = ap.parse_args()

t0 = time.perf_counter()
rng = np.random.default_rng(args.seed)
n = 8
T = rng.standard_normal((n, n, n))
normT = np.linalg.norm(T)


def best_rank1(X, iters=200, n_inits=1):
    # same total work as n_inits=1: each init gets iters // n_inits power iterations
    per = max(1, iters // n_inits)
    best = None
    for _ in range(n_inits):
        a = rng.standard_normal(X.shape[0]); b = rng.standard_normal(X.shape[1]); c = rng.standard_normal(X.shape[2])
        for _ in range(per):
            a = np.einsum("ijk,j,k->i", X, b, c); a /= np.linalg.norm(a) + 1e-12
            b = np.einsum("ijk,i,k->j", X, a, c); b /= np.linalg.norm(b) + 1e-12
            c = np.einsum("ijk,i,j->k", X, a, b); c /= np.linalg.norm(c) + 1e-12
        lam = np.einsum("ijk,i,j,k->", X, a, b, c)
        if best is None or abs(lam) > abs(best[0]):  # largest captured energy
            best = (lam, a, b, c)
    return best


# greedy CP
resid = T.copy()
greedy_err = []
factors = []
for R in range(1, 11):
    lam, a, b, c = best_rank1(resid, n_inits=args.inits)
    factors.append((lam, a, b, c))
    resid = resid - lam * np.multiply.outer(a, np.multiply.outer(b, c))
    greedy_err.append(np.linalg.norm(resid) / normT)

# verify the residual-tracked error against a direct dense reconstruction
approx = sum(lam * np.multiply.outer(a, np.multiply.outer(b, c)) for lam, a, b, c in factors)
dense_err = np.linalg.norm(T - approx) / normT
assert abs(dense_err - greedy_err[-1]) < 1e-10, (dense_err, greedy_err[-1])

# HOSVD (Tucker) truncation at rank R (multilinear rank), reconstruct
U1 = np.linalg.svd(np.moveaxis(T, 0, 0).reshape(n, -1), full_matrices=False)[0]
U2 = np.linalg.svd(np.moveaxis(T, 1, 0).reshape(n, -1), full_matrices=False)[0]
U3 = np.linalg.svd(np.moveaxis(T, 2, 0).reshape(n, -1), full_matrices=False)[0]
G = np.einsum("ijk,ia,jb,kc->abc", T, U1, U2, U3)
hosvd_err = []
for R in range(1, 11):
    Gr = G[:R, :R, :R]
    Tr = np.einsum("abc,ia,jb,kc->ijk", Gr, U1[:, :R], U2[:, :R], U3[:, :R])
    hosvd_err.append(np.linalg.norm(T - Tr) / normT)

print(f"3D tensor {T.shape}, ||T||={normT:.3f}, inits={args.inits}, seed={args.seed}")
print(f"{'R':>3s} {'greedy CP':>11s} {'HOSVD(Tucker)':>14s}")
for R in range(1, 11):
    print(f"{R:3d} {greedy_err[R-1]:11.4f} {hosvd_err[R-1]:14.4f}")
print(f"\ngreedy CP at R=10: {greedy_err[-1]:.4f}   HOSVD at R=10: {hosvd_err[-1]:.4f}")
# HOSVD is exact from R=n on, so the ratio is only meaningful at the last R where it is not
Rm = max(R for R in range(1, 11) if hosvd_err[R-1] > 1e-6)
print(f"greedy is {greedy_err[Rm-1]/hosvd_err[Rm-1]:.1f}x the HOSVD error at R={Rm} (greedy is suboptimal, as expected)")
print("VERDICT:", "TRUE (greedy CP error decreases monotonically)" if all(greedy_err[i] >= greedy_err[i+1] for i in range(9)) else "non-monotone")
print(f"RESULT inits={args.inits} seed={args.seed} err_R10={greedy_err[-1]:.6f} dense={dense_err:.6f} time={time.perf_counter()-t0:.3f}s")