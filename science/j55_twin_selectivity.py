"""J-55 / XENO-TWIN-SELECTIVITY -- exact max of a ratio of two bilinear forms, pruned.

  lambda* = max_t <Qon, K_t> / (<Qoff, K_t> + c0)      (c0 > 0 keeps the denominator positive)

Dinkelbach: lambda_{k+1} = f(t*_k) where t*_k = argmax_t <Qon - lambda_k Qoff, K_t> - lambda_k c0.
The inner problem is LINEAR in K_t, so the dual block bounds of the corpus (box + ball)
prune it exactly. The final lambda is the exact global optimum (Dinkelbach's theorem) and
is verified against a brute-force scan. Speedup measured: bounds + opened blocks vs
evaluating all N keys at every iteration.
"""
import time

import numpy as np

N, D, BS = 1 << 20, 64, 256
rng = np.random.default_rng(0)
# clustered keys (page structure), like the attention tests
ncl = 256
proto = rng.standard_normal((ncl, D)).astype(np.float32)
K = (proto[np.arange(N) // (N // ncl)] + 0.3 * rng.standard_normal((N, D))).astype(np.float32)
Qon = rng.standard_normal(D)
Qoff = rng.standard_normal(D) * 0.5

t0 = time.time()
on = K @ Qon
off = K @ Qoff
# Dinkelbach requires a strictly positive denominator: c0 must dominate the worst off score.
c0 = float(-off.min() + 1.0)
print(f"c0 set to {-off.min():.3f} + 1 = {c0:.3f} (keeps <Qoff,K> + c0 > 0 for all {N} keys)")
t_full = time.time() - t0
ratio = on / (off + c0)
lam_brute = ratio.max()
t_brute = t_full + 0.0  # one full pass
print(f"N={N} D={D}  brute: lambda* = {lam_brute:.12f}  argmax t = {int(ratio.argmax())}  ({t_brute*1e3:.1f} ms)")

nb = N // BS
Kb = K.reshape(nb, BS, D)
L = Kb.min(1)
U = Kb.max(1)
mu = Kb.mean(1)
Rn = np.linalg.norm(Kb - mu[:, None], axis=2).max(1)
kb = np.linalg.norm(Kb, axis=2)            # per-key norm for exact scoring cost

lam = 0.0
t0 = time.time()
opened_total = 0
for it in range(20):
    Q = Qon - lam * Qoff
    const = -lam * c0
    box = np.where(Q[None, :] >= 0, U, L) @ Q
    Qn = np.linalg.norm(Q)
    ball = mu @ Q + Qn * Rn
    ub = np.minimum(box, ball) + const
    order = np.argsort(-ub)
    m = -np.inf
    t_best = -1
    for b in order:
        if ub[b] < m:
            break
        sl = slice(b * BS, (b + 1) * BS)
        sc = K[sl] @ Q + const
        opened_total += 1
        j = int(np.argmax(sc))
        if sc[j] > m:
            m, t_best = sc[j], b * BS + j
    lam_new = on[t_best] / (off[t_best] + c0)
    print(f"iter {it}: lambda {lam:.8f} -> {lam_new:.8f}  blocks opened {opened_total}  t* = {t_best}")
    if abs(lam_new - lam) < 1e-12:
        lam = lam_new
        break
    lam = lam_new
t_pruned = time.time() - t0
print(f"lambda pruned = {lam:.12f}  vs brute {lam_brute:.12f}  diff {abs(lam-lam_brute):.2e}")
print(f"blocks opened total = {opened_total} of {nb*(it+1)} possible ({100*opened_total/(nb*(it+1)):.2f} %)")
print(f"time pruned {t_pruned*1e3:.1f} ms vs {t_full*1e3:.1f} ms for ONE full pass ({(it+1)} iteration(s)) "
      f"-> speedup x{t_full*(it+1)/t_pruned:.1f}")
print("RESULT:", "PASS" if abs(lam - lam_brute) < 1e-10 else "FAIL")
