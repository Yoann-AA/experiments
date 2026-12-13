"""J-33 / XENO-TRILLION-40Q -- exact bounded-cut spin-glass ground state + logZ, pruned.

24 qubits split into two 12-qubit halves coupled only across D_cut=4 boundary spins.
E(a,b) = EA(a) + EB(b) + <u(a), v(b)>, u = Jc @ ba, v = bb.
Chunk pairs (16 x 16) are bounded by min of:
  box  bound: EA_max + EB_max + max cross over the boundary configs in the pair
  ball bound: EA_max + EB_max + <muA,muB> + |muA| RB + |muB| RA + RA RB
Exact ground state = descend by UB; logZ(beta) with the pruned-mass error bound.
The full 4096 x 4096 energy matrix is the brute-force reference.
Scope: n qubits per half via argv (default 12 = 24 qubits) / D_cut=4 here (the paper does 40 qubits / D_cut=8).
"""
import sys
import time
import os
import numpy as np

try:
    import resource                                   # peak child RSS, KB on Linux
except ImportError:
    resource = None

rng = np.random.default_rng(0)
SWEEP = sys.argv[1:2] == ["--sweep"] or os.environ.get("J33_SWEEP") == "1"   # grow 12, 13, ... until a run fails
nA = nB = 12 if SWEEP else (int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 12)   # qubits per half (default 12 = 24 total)
D_cut = 4

if SWEEP:
    import subprocess
    # stop before the runner's ~16 GB: E plus several (NA, NB) temporaries at n=15 already OOM there
    n = int(os.environ.get("J33_SWEEP_FROM", "12"))
    n_max = int(os.environ.get("J33_SWEEP_TO", "14"))
    while n <= n_max:
        t0 = time.time()
        r = subprocess.run([sys.executable, __file__, str(n)])
        rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20 if resource else float("nan")
        print(f"SWEEP n={n} ({2*n} qubits): {'OK' if r.returncode == 0 else 'FAILED rc=' + str(r.returncode)}"
              f" in {time.time()-t0:.1f}s, peak child RSS {rss:.2f} GB", flush=True)
        if r.returncode != 0:
            break
        n += 1
    sys.exit(0)
NA, NB = 1 << nA, 1 << nB
C = 16
nch = NA // C

sA = 2 * ((np.arange(NA)[:, None] >> np.arange(nA)) & 1) - 1
sB = 2 * ((np.arange(NB)[:, None] >> np.arange(nB)) & 1) - 1

def couplings(n):
    J = np.triu(rng.standard_normal((n, n)), 1)
    return J + J.T

JA, JB = couplings(nA), couplings(nB)
Jc = rng.standard_normal((D_cut, D_cut))
EA = 0.5 * np.einsum("ai,ij,aj->a", sA, JA, sA)
EB = 0.5 * np.einsum("bi,ij,bj->b", sB, JB, sB)
ba, bb = sA[:, nA-D_cut:], sB[:, :D_cut]
bia = ((np.arange(NA)[:, None] >> np.arange(nA-D_cut, nA)) & 1) @ (1 << np.arange(D_cut))
bib = ((np.arange(NB)[:, None] >> np.arange(D_cut)) & 1) @ (1 << np.arange(D_cut))
btab = 2 * ((np.arange(1 << D_cut)[:, None] >> np.arange(D_cut)) & 1) - 1
ctab = btab @ Jc @ btab.T

E = EA[:, None] + EB[None, :] + ctab[bia[:, None], bib[None, :]]     # (4096, 4096)
Emin = E.min()
beta = 4.0
logZ = np.log(np.exp(-beta * (E - Emin)).sum()) - beta * Emin
print(f"exact (brute): Emin = {Emin:.6f}   lnZ({beta}) = {logZ:.6f}   over {E.size} states")

EA_max = EA.reshape(nch, C).max(1)
EB_max = EB.reshape(nch, C).max(1)
U = ba                                                          # u(a): (NA, 4)
V = bb @ Jc                                                     # v(b) = Jc^T bb, so <u,v> = cross
muA = U.reshape(nch, C, 4).mean(1); RA = np.linalg.norm(U.reshape(nch, C, 4) - muA[:, None], axis=2).max(1)
muB = V.reshape(nch, C, 4).mean(1); RB = np.linalg.norm(V.reshape(nch, C, 4) - muB[:, None], axis=2).max(1)

cross = ctab[bia[:, None], bib[None, :]].reshape(nch, C, nch, C)
EA_min = EA.reshape(nch, C).min(1)
EB_min = EB.reshape(nch, C).min(1)
ub_box = EA_max[:, None] + EB_max[None, :] + cross.max((1, 3))
ub_ball = (EA_max[:, None] + EB_max[None, :] + muA @ muB.T
           + np.linalg.norm(muA, axis=1)[:, None] * RB[None, :]
           + np.linalg.norm(muB, axis=1)[None, :] * RA[:, None] + RA[:, None] * RB[None, :])
UB = np.minimum(ub_box, ub_ball)
lb_box = EA_min[:, None] + EB_min[None, :] + cross.min((1, 3))
lb_ball = (EA_min[:, None] + EB_min[None, :] + muA @ muB.T
           - np.linalg.norm(muA, axis=1)[:, None] * RB[None, :]
           - np.linalg.norm(muB, axis=1)[None, :] * RA[:, None] - RA[:, None] * RB[None, :])
LB = np.maximum(lb_box, lb_ball)
del cross   # dead after UB/LB; frees an (NA, NB) copy before the logZ temporaries
tblock = E.reshape(nch, C, nch, C)
print(f"bounds valid: UB >= max {bool((UB >= tblock.max((1, 3)) - 1e-9).all())}, "
      f"LB <= min {bool((LB <= tblock.min((1, 3)) + 1e-9).all())}")
print(f"mean slack: UB-box {(ub_box - tblock.max((1, 3))).mean():.2f}  "
      f"LB-box {(tblock.min((1, 3)) - lb_box).mean():.2f}")

# exact ground state by descending the LOWER bound
order = np.argsort(LB, axis=None)
best, opened = np.inf, 0
for flat in order:
    ia, ib = divmod(flat, nch)
    if LB[ia, ib] >= best:
        break
    opened += 1
    best = min(best, E[ia*C:(ia+1)*C, ib*C:(ib+1)*C].min())
print(f"ground state: Emin={best:.6f} (exact {Emin:.6f}, match={abs(best-Emin)<1e-9})  "
      f"chunk pairs evaluated {opened}/{nch*nch} ({100*opened/(nch*nch):.2f}% kept, "
      f"{100*(1-opened/(nch*nch)):.2f}% pruned)")

# logZ with an explicit pruned-mass guarantee
eps = 1e-9
cut = Emin + (np.log(nch * nch * C * C / eps)) / beta
keep = UB >= cut
Ek = (E.reshape(nch, C, nch, C) * keep[:, None, :, None])
lz_kept = np.log(np.exp(-beta * (Ek[Ek != 0] - Emin)).sum()) - beta * Emin
bound = np.exp(-beta * (UB[~keep] - Emin)).sum() * C * C
print(f"Gibbs: pairs opened {100*keep.mean():.2f}%   lnZ err = {logZ - lz_kept:.2e}   "
      f"pruned-mass bound {bound:.2e}")
