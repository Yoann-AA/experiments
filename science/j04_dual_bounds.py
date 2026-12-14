"""J-04 / DUAL_BOUNDS_PAPER -- dual (AABB ∩ ball) lower bounds for exact NN pruning.

For a chunk of keys and a query, a valid lower bound on the true nearest distance must
NEVER exceed it (else a true neighbor could be pruned = false negative). We check:
  - AABB lower bound  = distance from q to the axis-aligned box
  - ball lower bound  = ||q - centroid|| - radius
  - dual              = max(AABB, ball)
over many random queries/chunks, count false negatives (bound > true min dist).
Plus: the ball bound is rotation-invariant, the AABB bound is not. All measured.
"""
import os
import time

import numpy as np

rng = np.random.default_rng(0)
D, CH, TRIALS = 64, 256, 400

def aabb_lb(q, keys):
    lo, hi = keys.min(0), keys.max(0)
    gap = np.maximum(np.maximum(lo - q, q - hi), 0.0)
    return float(np.linalg.norm(gap))

def ball_lb(q, keys):
    c = keys.mean(0); r = np.linalg.norm(keys - c, axis=1).max()
    return float(np.linalg.norm(q - c) - r)

viol_aabb = viol_ball = viol_dual = 0
slack_dual = []
for _ in range(TRIALS):
    keys = rng.standard_normal((CH, D))
    q = rng.standard_normal(D)
    true = float(np.linalg.norm(keys - q, axis=1).min())
    la, lb = aabb_lb(q, keys), ball_lb(q, keys)
    ld = max(la, lb)
    viol_aabb += la > true + 1e-9
    viol_ball += lb > true + 1e-9
    viol_dual += ld > true + 1e-9
    slack_dual.append(true - ld)

print(f"D={D} chunk={CH} trials={TRIALS}")
print(f"false negatives  AABB: {viol_aabb}   ball: {viol_ball}   dual: {viol_dual}  (must be 0)")
print(f"dual bound mean slack (true - bound): {np.mean(slack_dual):.4f}  (>=0 = valid)")
print(f"dual bound tightness: mean bound/true = {np.mean([1 - s/max(1e-9, s+1) for s in slack_dual]):.3f}")

# rotation invariance of the ball bound vs AABB
A = rng.standard_normal((D, D)); R, _ = np.linalg.qr(A)
keys = rng.standard_normal((CH, D)); q = rng.standard_normal(D)
lb0, la0 = ball_lb(q, keys), aabb_lb(q, keys)
lb1, la1 = ball_lb(R @ q, keys @ R.T), aabb_lb(R @ q, keys @ R.T)
print(f"\nunder rotation R:")
print(f"  ball bound shift: {abs(lb0-lb1):.2e}  (expect ~0 = invariant)")
print(f"  AABB bound shift: {abs(la0-la1):.4f}  (expect NON-zero)")

print("\nVERDICT:", "TRUE (dual bound valid, ball rotation-invariant)" if (viol_dual == 0 and abs(lb0-lb1) < 1e-6) else "CHECK")


# --- J04_EXT: adversarial families (default run untouched) ----------------------
# Each family builds keys/query designed to stress a bound, then a false negative is
# counted per bound as bound > true_min_dist (true_min = brute force over all keys).
# Two tolerances: the original absolute 1e-9, and a scale-aware relative 1e-12*max(1,true).

def g_base(rng, D, CH):
    return rng.standard_normal((CH, D)), rng.standard_normal(D)

def g_far(rng, D, CH):
    keys = rng.standard_normal((CH, D))
    u = rng.standard_normal(D); u /= np.linalg.norm(u)
    return keys, 1e6 * u

def g_huge(rng, D, CH):
    off = 1e9
    return off + rng.standard_normal((CH, D)), off + rng.standard_normal(D)

def g_aniso(rng, D, CH):
    s = np.logspace(-6, 6, D)
    return rng.standard_normal((CH, D)) * s, rng.standard_normal(D) * s

def g_highdim(rng, D, CH):
    return rng.standard_normal((CH, D)), rng.standard_normal(D)

def g_flat(rng, D, CH):
    c = rng.standard_normal(D)
    u = rng.standard_normal(D); u /= np.linalg.norm(u)
    v = rng.standard_normal(D); v -= (v @ u) * u; v /= np.linalg.norm(v)
    s, t = rng.standard_normal(CH), rng.standard_normal(CH)
    keys = c + s[:, None] * u + t[:, None] * v + 1e-9 * rng.standard_normal((CH, D))
    return keys, rng.standard_normal(D)

def g_degenerate(rng, D, CH):
    c = rng.standard_normal(D)
    return c + 1e-12 * rng.standard_normal((CH, D)), rng.standard_normal(D)

def _g_tight(mag):
    # bound is tight by construction: keys on a segment of radius r, near pole facing q,
    # so ball_lb == aabb_lb == true distance up to rounding.
    def make(rng, D, CH):
        c = rng.standard_normal(D)
        u = rng.standard_normal(D); u /= np.linalg.norm(u)
        q = c + mag * u
        s = np.linspace(-1.0, 1.0, CH)
        perp = 1e-12 * rng.standard_normal((CH, D))
        perp -= (perp @ u)[:, None] * u
        return c + s[:, None] * u + perp, q
    return make

def adversarial():
    cases = [
        ("base",        64,   256, 300, g_base),
        ("far_query",   64,   256, 300, g_far),
        ("huge_coords", 64,   256, 300, g_huge),
        ("anisotropic", 64,   256, 300, g_aniso),
        ("high_dim",    2048, 256, 50,  g_highdim),
        ("flat_chunk",  64,   256, 300, g_flat),
        ("degenerate",  64,   256, 300, g_degenerate),
        ("tight_far6",  64,   256, 300, _g_tight(1e6)),
        ("tight_far9",  64,   256, 300, _g_tight(1e9)),
    ]
    print("\nADVERSARIAL (J04_EXT=1)  false negatives, abs-tol 1e-9 / rel-tol 1e-12")
    print(f"{'family':<12}{'D':>5}{'trials':>7}{'AABB':>10}{'ball':>10}{'dual':>10}{'time_s':>8}{'worst dual-true':>16}")
    for name, D, CH, trials, make in cases:
        rng_f = np.random.default_rng(0)
        a = b = d = ar = br = dr = 0
        worst = 0.0
        t0 = time.perf_counter()
        for _ in range(trials):
            keys, q = make(rng_f, D, CH)
            true = float(np.linalg.norm(keys - q, axis=1).min())
            la, lb = aabb_lb(q, keys), ball_lb(q, keys)
            ld = max(la, lb)
            ta, tr = 1e-9, 1e-12 * max(1.0, true)
            a += la > true + ta; b += lb > true + ta; d += ld > true + ta
            ar += la > true + tr; br += lb > true + tr; dr += ld > true + tr
            worst = max(worst, ld - true)
        dt = time.perf_counter() - t0
        print(f"{name:<12}{D:>5}{trials:>7}{a:>4}/{ar:<5}{b:>4}/{br:<5}{d:>4}/{dr:<5}{dt:>8.2f}{worst:>16.2e}")

if os.environ.get("J04_EXT"):
    adversarial()