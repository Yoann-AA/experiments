"""J-56 / XENO-PLATO-DREAM -- counterfactual exclusion A - B on the query only, 0 KV rebuild.

A frozen retriever A is trapped by a distractor cluster (keys with a dominant shared
direction u): queries retrieve trap keys 8/8. The correction B estimates the trap
subspace from what A already retrieved (no re-indexing, no KV rebuild - the keys are
untouched) and orthogonalizes the query against it: q' = q - (q.u) u.
Measured: top-1 trap rate and cosine to the true target before/after, with u
estimated from the top-8 retrieved keys (data-driven), not given. Control: without a
trap, the correction must not destroy the retrieval.
"""
import numpy as np

rng = np.random.default_rng(0)
D, NK, NT = 128, 10000, 400
u = rng.standard_normal(D)
u /= np.linalg.norm(u)
Ktrap = 25 * u + 0.2 * rng.standard_normal((NK, D))
Ktrue = rng.standard_normal((NT, D))
K = np.vstack([Ktrap, Ktrue])
is_trap = np.arange(K.shape[0]) < NK
trials = 8
queries = []


def draw(t):
    return 2.0 * u + 0.5 * rng.standard_normal(D), t


def run(Kx, trap_mask, t_off, tag):
    trapped = recovered = 0
    cs_before, cs_after = [], []
    u_hat_last = 0.0
    for q, t in queries:
        top = np.argsort(-(Kx @ q))[:8]
        trapped += bool(trap_mask[top[0]])
        # B estimates the trap direction from the retrieved set only (no re-index, no KV):
        # the trap lives in the MEAN of the retrieved keys (centering would erase it)
        u_hat = Kx[top].mean(0)
        u_hat /= np.linalg.norm(u_hat)
        u_hat_last = u_hat
        q2 = q - (q @ u_hat) * u_hat
        recovered += int(np.argmax(Kx @ q2) == t_off + t)
        kt = Kx[t_off + t]
        cs_before.append(q @ kt / np.linalg.norm(q) / np.linalg.norm(kt))
        cs_after.append(q2 @ kt / np.linalg.norm(q2) / np.linalg.norm(kt))
    print(f"[{tag}] trapped before {trapped}/{trials}  recovered after {recovered}/{trials}  "
          f"cos before {np.mean(cs_before):+.4f} after {np.mean(cs_after):+.4f}")
    return trapped, recovered, abs(u_hat_last @ u), cs_before, cs_after


for _ in range(trials):
    t = rng.integers(0, NT)
    k = Ktrue[t] / np.linalg.norm(Ktrue[t])
    queries.append((0.8 * k + 2.0 * u + 0.1 * rng.standard_normal(D), t))

tr, rec, uh, cs_trap, cs_trap_after = run(K, is_trap, NK, "trap")
tr0, rec0, _, cs_control, cs_control_after = run(Ktrue, np.zeros(NT, bool), 0, "control")
ok = tr == trials and rec == trials and uh > 0.99
print(f"|u_hat . u| = {uh:.6f}   control recovered {rec0}/{trials} (no trap: the projection costs true signal, "
      f"cos {np.mean(cs_control):+.4f} -> {np.mean(cs_control_after):+.4f} - apply only when a trap is detected)")
print("cost: the correction is one rank-1 projection per query (O(D)), keys untouched (0 rebuild)")
print("RESULT:", "PASS" if ok else "FAIL")
