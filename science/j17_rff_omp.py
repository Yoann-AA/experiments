"""J-17 / Compact Random-Fourier Neural Network via greedy OMP grafting.

Random kitchen sinks approximate a shift-invariant kernel with random cosine features
phi_j(x)=cos(w_j.x+b_j). Instead of hundreds of random features, greedily SELECT a few
neurons from a large candidate pool by Orthogonal Matching Pursuit, then exact ridge.
Baseline: same number of RANDOM neurons. Every number measured.
"""
import sys
import time
import numpy as np

SWEEP = "--sweep" in sys.argv   # opt-in; the default run below is unchanged

rng = np.random.default_rng(0)
D, Dact = 8, 4
Ntr, Nte, C, STEPS = 600, 256, 20000, 12

def f(X):
    return np.sin(X[:, 0]) + X[:, 1] ** 2 - 0.5 * X[:, 2] * X[:, 3] + 0.3 * np.cos(3 * X[:, 0])

Xtr = rng.standard_normal((Ntr, D)); ytr = f(Xtr)
Xte = rng.standard_normal((Nte, D)); yte = f(Xte)

# candidate cosine neurons
W = rng.standard_normal((C, D)); b = rng.uniform(0, 2 * np.pi, C)

def features(X):
    return np.cos(X @ W.T + b)          # [n, C]

Ptr, Pte = features(Xtr), features(Xte)

def ridge(P, y, lam=1e-3):
    A = P.T @ P + lam * np.eye(P.shape[1])
    return np.linalg.solve(A, P.T @ y)

# greedy OMP
selected = []
resid = ytr.copy()
for step in range(STEPS):
    corr = Ptr.T @ resid
    corr[selected] = 0
    j = int(np.argmax(np.abs(corr)))
    selected.append(j)
    w = ridge(Ptr[:, selected], ytr)
    resid = ytr - Ptr[:, selected] @ w

w_omp = ridge(Ptr[:, selected], ytr)
tr_omp = float(((Ptr[:, selected] @ w_omp - ytr) ** 2).mean())
te_omp = float(((Pte[:, selected] @ w_omp - yte) ** 2).mean())

# baseline: same count, random neurons
rnd = rng.choice(C, STEPS, replace=False)
w_rnd = ridge(Ptr[:, rnd], ytr)
tr_rnd = float(((Ptr[:, rnd] @ w_rnd - ytr) ** 2).mean())
te_rnd = float(((Pte[:, rnd] @ w_rnd - yte) ** 2).mean())

print(f"candidates {C}, selected {STEPS} neurons, D={D} (4 active)")
print(f"OMP-grafted : Train MSE {tr_omp:.5f}  Test MSE {te_omp:.5f}")
print(f"random-{STEPS}  : Train MSE {tr_rnd:.5f}  Test MSE {te_rnd:.5f}")
print(f"\ngeneralization gain: {te_rnd/te_omp:.2f}x lower test error from selection vs random")

# ----------------------------------------------------------------------------------
# --sweep : kernel-approximation error vs number of features, OMP selection vs random.
# The exact kernel is the one these features target: for w ~ N(0, I) and b ~ U(0, 2pi),
# E[cos(w.d + b)] = exp(-||d||^2 / 2), i.e. a Gaussian kernel of length scale 1.
# Approximate kernel K_hat = (2/m) P P^T : the factor 2 undoes E[cos^2] = 1/2.
# The error is relative Frobenius, computed on ALL pairs of the 256 test points.
# ----------------------------------------------------------------------------------
def exact_kernel(X):
    d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1)
    return np.exp(-0.5 * d2)

def kernel_err(P, Kex):
    Kh = (2.0 / P.shape[1]) * (P @ P.T)
    return float(np.linalg.norm(Kh - Kex) / np.linalg.norm(Kex))

def omp_select(P, y, m, lam=1e-3):
    sel, resid = [], y.copy()
    for _ in range(m):
        corr = P.T @ resid
        corr[sel] = 0
        sel.append(int(np.argmax(np.abs(corr))))
        Ps = P[:, sel]
        w = np.linalg.solve(Ps.T @ Ps + lam * np.eye(len(sel)), Ps.T @ y)
        resid = y - Ps @ w
    return sel

if SWEEP:
    Kex_te = exact_kernel(Xte)
    SIZES, TRIALS = (3, 6, 12, 24), 5
    print("\nn feats | erreur OMP | erreur aléa | ratio | temps (s)")
    for m in SIZES:
        e_omp = e_rnd = 0.0
        t0 = time.perf_counter()
        for s in range(TRIALS):
            r = np.random.default_rng(100 + s)
            Ws = r.standard_normal((C, D)); bs = r.uniform(0, 2 * np.pi, C)
            Pte_s = np.cos(Xte @ Ws.T + bs)
            Ptr_s = np.cos(Xtr @ Ws.T + bs)
            sel = omp_select(Ptr_s, ytr, m)
            e_omp += kernel_err(Pte_s[:, sel], Kex_te)
            e_rnd += kernel_err(Pte_s[:, r.choice(C, m, replace=False)], Kex_te)
        dt = time.perf_counter() - t0
        e_omp /= TRIALS; e_rnd /= TRIALS
        print(f"{m:7d} | {e_omp:10.4f} | {e_rnd:11.4f} | {e_rnd/e_omp:5.2f}x | {dt:8.2f}")

    # calibration: the error metric must shrink for a plain random pool of many features
    r = np.random.default_rng(7)
    Pcal = np.cos(Xte @ r.standard_normal((5000, D)).T + r.uniform(0, 2 * np.pi, 5000))
    print(f"calibration: 5000 random features -> erreur {kernel_err(Pcal, Kex_te):.4f} "
          f"(doit être nettement plus petite que les valeurs ci-dessus)")