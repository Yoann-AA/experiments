"""J-03 / N-05 -- kernel that actually skips closed blocks (bound pruning).

j03_xpv4_factorized prunes by zeroing closed blocks *after* computing every
score; this driver materializes the pruning: per-block upper bound -> keep
mask -> gather opened keys -> softmax over opened keys only. The bound and the
gather are the price paid to skip the closed dot products.

The kernel cannot know the global max score without evaluating every key, so
it starts from s_max = max(ub) >= true s_max, evaluates the blocks that pass,
lowers s_max to the true max of the opened scores and repeats. At convergence
every closed block has ub < s_max (proof: closed => exp(ub - s_max)(B + ||v||)
<= delta < B, so ub < s_max), hence s_max is the global max and the final mask
is exactly the published rule's mask. The *evaluated* set is the union over
passes, a superset of the final mask: refinement can only open more blocks.

usage: python science/j03_pruned_kernel.py [reps] [inner]
"""
import io
import sys
import time
from contextlib import redirect_stdout

import numpy as np

with redirect_stdout(io.StringIO()):     # the import runs the script's default table
    from j03_xpv4_factorized import T, ellipsoid_bound

DELTA = 1e-2


def make_data(d, seed=0):
    """Same generator as j03_xpv4_factorized.run_ext (identical RNG calls)."""
    rng = np.random.default_rng(seed)
    q = rng.standard_normal(d)
    centers = rng.standard_normal((16, d)) * 4
    lab = rng.integers(0, 16, T)
    K = centers[lab] + rng.standard_normal((T, d))
    V = rng.standard_normal((T, d))
    order = np.argsort(lab)
    return q, K[order], V[order]


def block_ub(Kb, q, d, bound):
    """The original script's bounds, unchanged (j03_xpv4_factorized)."""
    if bound == "ball":
        kbar = Kb.mean(1)
        rad = np.linalg.norm(Kb - kbar[:, None, :], axis=2).max(1)
        return (kbar @ q + np.linalg.norm(q) * rad) / np.sqrt(d)
    return ellipsoid_bound(Kb, q, d)


def bruteforce(q, K, V, d):
    s = (K @ q) / np.sqrt(d)
    w = np.exp(s - s.max())
    return (w @ V) / w.sum()


def pruned(q, K, V, d, B, delta, bound):
    nblk = len(K) // B
    Kb = K.reshape(nblk, B, d)
    Vb = V.reshape(nblk, B, d)
    ub = block_ub(Kb, q, d, bound)
    mass = B + np.linalg.norm(Vb, axis=2).sum(1)
    keep = np.zeros(nblk, bool)
    sbuf = np.empty((nblk, B))
    m = ub.max()                                  # >= true s_max, see docstring
    evals = 0
    while True:
        new = ~keep & (np.exp(ub - m) * mass > delta)
        if not new.any():
            break
        j = np.flatnonzero(new)
        sbuf[j] = (Kb[j].reshape(-1, d) @ q).reshape(len(j), B) / np.sqrt(d)
        keep |= new
        evals += len(j)
        m = sbuf[keep].max()                       # true max of opened scores
    final = np.exp(ub - m) * mass > delta          # exact rule, m = global max now
    s = sbuf[final].reshape(-1)
    w = np.exp(s - s.max())
    return (w @ Vb[final].reshape(-1, d)) / w.sum(), final, evals / nblk


def checks():
    ok = True
    for d, B in ((16, 8), (64, 16)):
        q, K, V = make_data(d)
        out = bruteforce(q, K, V, d)
        for bound in ("ball", "ell"):
            o, _, _ = pruned(q, K, V, d, B, 0.0, bound)    # delta=0 opens every block
            ok &= np.linalg.norm(o - out) / np.linalg.norm(out) < 1e-10
            o2, keep, _ = pruned(q, K, V, d, B, DELTA, bound)
            s = K @ q / np.sqrt(d)
            ub = block_ub(K.reshape(-1, B, d), q, d, bound)
            pub = np.exp(ub - s.max()) * (B + np.linalg.norm(V.reshape(-1, B, d), axis=2).sum(1)) > DELTA
            ok &= (keep == pub).all()              # converges to the published mask
            wb = np.exp(s.reshape(-1, B) - s.max()) * keep[:, None]
            ref = ((wb.reshape(-1)[:, None] * V).sum(0)) / wb.sum()
            ok &= np.linalg.norm(o2 - ref) / np.linalg.norm(ref) < 1e-12
    print(f"# self-check (delta=0 == bruteforce, mask == published, "
          f"gather == masked reference): {'OK' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(1)


def main(reps=3, inner=20):
    checks()
    print(f"# N-05 pruned kernel -- T={T} delta={DELTA:g} seed=0, {reps} repeats x {inner} calls")
    print("# d,B,crit,falseneg,evaluated_pct,opened_kernel_pct,opened_published_pct,rel_err,median_ms,min_ms,max_ms")
    for d in (16, 32, 64):
        for B in (8, 16):
            q, K, V = make_data(d)
            nblk = T // B
            Kb = K.reshape(nblk, B, d)
            Vb = V.reshape(nblk, B, d)
            s = K @ q / np.sqrt(d)
            out = bruteforce(q, K, V, d)
            info = {}
            for bound in ("ball", "ell"):
                ub = block_ub(Kb, q, d, bound)
                fn = int((ub < s.reshape(nblk, B).max(1) - 1e-9).sum())
                nv = np.linalg.norm(Vb, axis=2).sum(1)
                kp = np.exp(ub - s.max()) * (B + nv) > DELTA
                op, kk, ev = pruned(q, K, V, d, B, DELTA, bound)
                assert (kk == kp).all(), "kernel mask != published mask"
                info[bound] = (fn, 100 * ev, 100 * kk.mean(), 100 * kp.mean(),
                               np.linalg.norm(op - out) / np.linalg.norm(out))
            variants = ("brute", "ball", "ell", "bound_ball", "bound_ell")
            times = {v: [] for v in variants}
            for _ in range(reps):
                for v in variants:                    # interleaved
                    t0 = time.perf_counter()
                    for _ in range(inner):
                        if v == "brute":
                            bruteforce(q, K, V, d)
                        elif v == "bound_ball":
                            block_ub(Kb, q, d, "ball")
                        elif v == "bound_ell":
                            block_ub(Kb, q, d, "ell")
                        else:
                            pruned(q, K, V, d, B, DELTA, v)
                    times[v].append((time.perf_counter() - t0) / inner * 1e3)
            for v in variants:
                t = np.array(times[v])
                med, lo, hi = np.median(t), t.min(), t.max()
                if v in info:
                    fn, ev, op, opp, err = info[v]
                    print(f"{d},{B},{v},{fn},{ev:.1f},{op:.1f},{opp:.1f},{err:.2e},{med:.2f},{lo:.2f},{hi:.2f}")
                else:
                    print(f"{d},{B},{v},-,-,-,-,-,{med:.2f},{lo:.2f},{hi:.2f}")


if __name__ == "__main__":
    main(*(int(a) for a in sys.argv[1:3]))
