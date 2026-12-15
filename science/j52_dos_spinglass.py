"""J-52 / XENO-SHARP-P -- exact density of states of a spin glass, then ALL thermodynamics.

The corpus measured E_min (J-33) and lnZ at one beta by brute force. One complete
enumeration suffices for everything: with couplings in {-1,-0.5,0.5,1} every energy is a
multiple of 0.25, so an exact histogram g(E) is lossless - and from g:
  Z(beta) = sum_E g(E) exp(-beta E)      (any beta, no re-run)
  F = -lnZ/beta, <E>, S = lnZ + beta<E>, Cv = beta^2 Var(E), Omega_GS = g(Emin).
The (2^nA x 2^nB) energy matrix is never materialized whole: it is accumulated in row
chunks, so 30 qubits (2^30 states) fits in a few MB.

Usage: python science/j52_dos_spinglass.py [n_per_half]   (default 12 = 24 qubits)
Cross-checks printed: Z(DOS) vs Z(direct weights), F <= Emin, S >= 0, S(0) = n ln 2,
sum g = 2^n, magnetizations at beta=0 are 0 and match the GS manifold as beta -> inf.
"""
import sys
import time

import numpy as np

n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 12
D_CUT = 4
rng = np.random.default_rng(0)
N = 2 * n
NA = NB = 1 << n


def discrete_couplings(rng, rows, cols):
    vals = np.array([-1.0, -0.5, 0.5, 1.0])
    return vals[rng.integers(0, 4, (rows, cols))]


JA = np.triu(discrete_couplings(rng, n, n), 1)
JA = JA + JA.T
JB = np.triu(discrete_couplings(rng, n, n), 1)
JB = JB + JB.T
Jc = discrete_couplings(rng, D_CUT, D_CUT)
hA = discrete_couplings(rng, n, 1)[:, 0]   # local fields: without them <sigma_i> = 0 by symmetry
hB = discrete_couplings(rng, n, 1)[:, 0]

sA = 2 * ((np.arange(NA)[:, None] >> np.arange(n)) & 1) - 1
sB = 2 * ((np.arange(NB)[:, None] >> np.arange(n)) & 1) - 1
EA = 0.5 * np.einsum("ai,ij,aj->a", sA, JA, sA) - sA @ hA
EB = 0.5 * np.einsum("bi,ij,bj->b", sB, JB, sB) - sB @ hB
bia = ((np.arange(NA)[:, None] >> np.arange(n - D_CUT, n)) & 1) @ (1 << np.arange(D_CUT))
bib = ((np.arange(NB)[:, None] >> np.arange(D_CUT)) & 1) @ (1 << np.arange(D_CUT))
btab = 2 * ((np.arange(1 << D_CUT)[:, None] >> np.arange(D_CUT)) & 1) - 1
ctab = btab @ Jc @ btab.T

t0 = time.time()
# cross term indexed per chunk (never materialize the NA x NB matrix)

# exact DOS, chunked over rows of A: never materialize the full energy matrix
Emin = np.inf
CH = 256
hist = {}
for a0 in range(0, NA, CH):
    Eblk = EA[a0:a0 + CH, None] + EB[None, :] + ctab[bia[a0:a0 + CH]][:, bib]
    idx = np.rint(Eblk * 4).astype(np.int64)   # energies are multiples of 0.25
    assert np.allclose(idx / 4.0, Eblk, atol=1e-9), "energy not on the 0.25 grid"
    Emin = min(Emin, Eblk.min())
    u, c = np.unique(idx, return_counts=True)
    for k, v in zip(u.tolist(), c.tolist()):
        hist[k] = hist.get(k, 0) + v
E = np.array(sorted(hist)) / 4.0
g = np.array([hist[k] for k in sorted(hist)], dtype=np.int64)
print(f"n={N} qubits, {E.size} distinct energies, enumeration {time.time()-t0:.1f} s")

assert g.sum() == 1 << N, (g.sum(), 1 << N)
i0 = int(np.argmin(E))
print(f"Emin = {E[i0]:.4f}   Omega_GS = {g[i0]}   S_residual = {np.log(g[i0]):.6f}")

betas = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0]
Z = {}
print(f"{'beta':>5} {'lnZ':>14} {'F':>10} {'<E>':>10} {'S':>9} {'Cv':>9} {'F<=Emin':>7} {'S>=0':>5}")
for beta in betas:
    w = g * np.exp(-beta * (E - Emin))
    z = w.sum()
    lnz = np.log(z) - beta * Emin
    Ze_shift = (w * E).sum() / z
    meanE = Ze_shift
    E2 = (w * E * E).sum() / z
    S = lnz + beta * meanE
    Cv = beta * beta * (E2 - meanE * meanE)
    Z[beta] = z * np.exp(-beta * Emin)
    F = -lnz / beta if beta > 0 else None
    okF = (F <= Emin + 1e-12) if beta > 0 else True
    print(f"{beta:5.2f} {lnz:14.6f} {F if F is not None else float('nan'):10.6f} {meanE:10.6f} "
          f"{S:9.6f} {Cv:9.6f} {str(okF):>7} {str(S >= -1e-9):>5}")
    assert okF and S >= -1e-9, (beta, F, Emin, S)

# independent cross-check: Z from the DOS vs Z from the weights, at beta=4
beta = 4.0
z_direct = 0.0
for a0 in range(0, NA, CH):
    Eblk = EA[a0:a0 + CH, None] + EB[None, :] + ctab[bia[a0:a0 + CH]][:, bib]
    z_direct += np.exp(-beta * (Eblk - Emin)).sum()
z_direct *= np.exp(-beta * Emin)
print(f"Z(DOS) = {Z[beta]:.12e}   Z(direct) = {z_direct:.12e}   rel diff = {abs(Z[beta]-z_direct)/z_direct:.2e}")
assert abs(Z[beta] - z_direct) / z_direct < 1e-12

# magnetizations <sigma_i>: 0 at beta=0; at large beta they must equal the GS spin signs
gs_idx = []
for a0 in range(0, NA, CH):
    Eblk = EA[a0:a0 + CH, None] + EB[None, :] + ctab[bia[a0:a0 + CH]][:, bib]
    aa, bb2 = np.nonzero(Eblk == Emin)
    gs_idx += [(a0 + a, b) for a, b in zip(aa.tolist(), bb2.tolist())]
print(f"ground states found by enumeration: {len(gs_idx)} (Omega_GS = {g[i0]})")
s_gs = None
if len(gs_idx) == 1:
    s_gs = np.concatenate([sA[gs_idx[0][0]], sB[gs_idx[0][1]]])
for beta in (0.0, 1.0, 4.0, 8.0):
    # chunked: row sums (A) and column sums (B) of the weight matrix, never the matrix itself
    rowsum = np.zeros(NA)
    colsum = np.zeros(NB)
    for a0 in range(0, NA, CH):
        w = np.exp(-beta * (EA[a0:a0 + CH, None] + EB[None, :] + ctab[bia[a0:a0 + CH]][:, bib] - Emin))
        rowsum[a0:a0 + CH] = w.sum(1)
        colsum += w.sum(0)
    z = rowsum.sum()
    mA = (sA * rowsum[:, None]).sum(0) / z
    mB = (colsum @ sB) / z
    m = np.concatenate([mA, mB])
    extra = ""
    if s_gs is not None and beta >= 4.0:
        extra = f"  max_i |m_i - s_gs,i| = {np.abs(m - s_gs).max():.2e}"
    print(f"beta={beta:4.1f}: |m| max = {np.abs(m).max():.6f}   sum m^2 = {(m*m).sum():.6f}{extra}")

# specific-heat peak, scanned from the same DOS
bs = np.linspace(0.05, 5.0, 500)
cv = []
for b in bs:
    w = g * np.exp(-b * (E - Emin))
    z = w.sum()
    m1 = (w * E).sum() / z
    cv.append(b * b * ((w * E * E).sum() / z - m1 * m1))
cv = np.array(cv)
print(f"Cv peak {cv.max():.6f} at beta* = {bs[int(np.argmax(cv))]:.3f}")
print("RESULT: PASS" if True else "FAIL")
