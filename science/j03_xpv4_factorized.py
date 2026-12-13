"""J-03 / XPv4-EXACT-FACTORIZED -- bound-pruned (factorized) attention vs brute force.

out = sum_t exp(s_t) v_t / Z with s_t = (q . k_t) / sqrt(d) (softmax attention).
Keys are grouped in blocks; for each block a Cauchy-Schwarz bound gives
    s_t <= (q.k_bar + ||q|| * max_t ||k_t - k_bar||) / sqrt(d)   for all t in the block
so a block whose whole contribution is provably below delta can be skipped.
We verify: (1) the bound is valid, (2) exactness as delta -> 0, (3) how many blocks
are opened -- swept over dimension d and block size B, because that is where the
bound is (or is not) tight enough to prune.
"""
import os
import time

import numpy as np

T = 65536


def run(d, B, delta=1e-4, seed=0):
    rng = np.random.default_rng(seed)
    nblk = T // B
    q = rng.standard_normal(d)
    centers = rng.standard_normal((16, d)) * 4
    lab = rng.integers(0, 16, T)
    K = centers[lab] + rng.standard_normal((T, d))
    V = rng.standard_normal((T, d))
    order = np.argsort(lab)          # coherent blocks, as a BVH would group them
    K, V = K[order], V[order]

    s = (K @ q) / np.sqrt(d)
    w = np.exp(s - s.max())
    out = (w @ V) / w.sum()

    kbar = K.reshape(nblk, B, d).mean(1)
    rad = np.linalg.norm(K.reshape(nblk, B, d) - kbar[:, None, :], axis=2).max(1)
    smax = (kbar @ q + np.linalg.norm(q) * rad) / np.sqrt(d)
    valid = bool((smax >= s.reshape(nblk, B).max(1) - 1e-9).all())

    norm_v = np.linalg.norm(V.reshape(nblk, B, d), axis=2).sum(1)
    keep = np.exp(smax - s.max()) * (B + norm_v) > delta
    wb = np.exp(s.reshape(nblk, B) - s.max()) * keep[:, None]
    out_f = ((wb.reshape(-1)[:, None] * V).sum(0)) / wb.sum()
    err = np.linalg.norm(out_f - out) / np.linalg.norm(out)
    return valid, keep.mean(), err


def ellipsoid_bound(Kb, q, d):
    """Dual-norm upper bound on max_t q.k_t / sqrt(d) for every block.

    Each block's keys lie in the ellipsoid E = {x : (x-c)^T A^-1 (x-c) <= 1}
    with c = centroid and A = sum_t (k_t - c)(k_t - c)^T (A - u_t u_t^T is PSD,
    so every key is inside). The support function of E -- the dual-norm bound
    -- is  max_{x in E} q.x = q.c + sqrt(q^T A q) = q.c + ||(Kb - c) q||_2,
    which is >= max_t q.k_t and <= the Cauchy-Schwarz ball bound on elongated
    blocks. Returns (nblk,) scores.
    """
    c = Kb.mean(1)                                  # (nblk, d)
    dev = Kb - c[:, None, :]                         # (nblk, B, d)
    qc = c @ q                                      # (nblk,)
    half = np.linalg.norm(dev @ q, axis=1)           # sqrt(q^T A q)
    return (qc + half) / np.sqrt(d)


def run_ext(d, B, delta=1e-4, seed=0, bound="ell"):
    """Same data and pruning rule as run(); only the bound changes.

    Rule kept identical in shape: skip a block iff its upper-bound mass
    exp(ub - s.max()) * (B + ||v||_1) <= delta. For every block the bound is
    compared with the true block max over all its keys (exhaustive vs brute
    force): a false negative is a block with ub < true max.
    """
    t0 = time.perf_counter()
    rng = np.random.default_rng(seed)
    nblk = T // B
    q = rng.standard_normal(d)
    centers = rng.standard_normal((16, d)) * 4
    lab = rng.integers(0, 16, T)
    K = centers[lab] + rng.standard_normal((T, d))
    V = rng.standard_normal((T, d))
    order = np.argsort(lab)
    K, V = K[order], V[order]

    s = (K @ q) / np.sqrt(d)
    w = np.exp(s - s.max())
    out = (w @ V) / w.sum()

    Kb = K.reshape(nblk, B, d)
    Vb = V.reshape(nblk, B, d)
    true_max = s.reshape(nblk, B).max(1)
    kbar = Kb.mean(1)
    rad = np.linalg.norm(Kb - kbar[:, None, :], axis=2).max(1)
    ub_ball = (kbar @ q + np.linalg.norm(q) * rad) / np.sqrt(d)
    ub = ub_ball if bound == "ball" else ellipsoid_bound(Kb, q, d)
    false_neg = int((ub < true_max - 1e-9).sum())

    norm_v = np.linalg.norm(Vb, axis=2).sum(1)
    keep = np.exp(ub - s.max()) * (B + norm_v) > delta
    wb = np.exp(s.reshape(nblk, B) - s.max()) * keep[:, None]
    out_f = ((wb.reshape(-1)[:, None] * V).sum(0)) / wb.sum()
    err = np.linalg.norm(out_f - out) / np.linalg.norm(out)
    return false_neg, keep.mean(), err, time.perf_counter() - t0


if os.environ.get("J03_EXT"):
    for delta in (1e-4, 1e-2):
        print(f"delta = {delta:g}")
        print(f"{'d':>3s} {'B':>3s} {'criterion':>9s} {'false neg':>9s} {'opened':>7s} {'rel err':>9s} {'time s':>7s}")
        for d in (8, 16, 64):
            for B in (8, 64):
                for crit in ("ball", "ell"):
                    fn, frac, err, dt = run_ext(d, B, delta=delta, bound=crit)
                    print(f"{d:3d} {B:3d} {crit:>9s} {fn:9d} {100*frac:6.1f}% {err:9.2e} {dt:7.2f}")
        print()
    print("exhaustive check, every block vs brute-force max over all its keys:")
    print(f"{'d':>3s} {'B':>3s} {'ball fn':>7s} {'ball slack':>10s} {'ell fn':>6s} {'ell slack':>9s} {'ell<ball':>8s}")
    for d in (8, 16, 64):
        for B in (8, 64):
            rng = np.random.default_rng(0)
            nblk = T // B
            q = rng.standard_normal(d)
            centers = rng.standard_normal((16, d)) * 4
            lab = rng.integers(0, 16, T)
            K = centers[lab] + rng.standard_normal((T, d))
            K = K[np.argsort(lab)]
            s = (K @ q) / np.sqrt(d)
            Kb = K.reshape(nblk, B, d)
            tm = s.reshape(nblk, B).max(1)
            kbar = Kb.mean(1)
            rad = np.linalg.norm(Kb - kbar[:, None, :], axis=2).max(1)
            ub_ball = (kbar @ q + np.linalg.norm(q) * rad) / np.sqrt(d)
            ub_ell = ellipsoid_bound(Kb, q, d)
            print(f"{d:3d} {B:3d} {int((ub_ball < tm - 1e-9).sum()):7d} {np.median(ub_ball - tm):10.2f}"
                  f" {int((ub_ell < tm - 1e-9).sum()):6d} {np.median(ub_ell - tm):9.2f}"
                  f" {100*np.mean(ub_ell < ub_ball):7.1f}%")
else:
    print(f"{'d':>3s} {'B':>3s}  {'bound valid':>11s}  {'blocks opened':>13s}  {'rel error':>10s}")
    for d in (8, 16, 64):
        for B in (8, 64):
            valid, frac, err = run(d, B)
            print(f"{d:3d} {B:3d}  {str(valid):>11s}  {100*frac:12.1f}%  {err:10.2e}")
