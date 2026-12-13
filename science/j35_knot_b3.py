"""J-35 / XENO-KNOT-B3 -- Fibonacci anyon B3 braiding, power-trace invariants, T-gate approx.

Three Fibonacci anyons -> 2D fusion space (SU(2)-like). F and R matrices from the golden
ratio phi. Braid generators sigma1 = R, sigma2 = F R F^-1.
Verify:
  (a) power traces Tr(U^m) are conjugacy invariants (basis-change invariant);
  (b) different braids generally have different spectra;
  (c) long braid words approximate the T-gate (fidelity rises with braid length, random search).
All measured -- this is the measurable core, not the full paper compiler.
"""
import sys

import numpy as np

phi = (1 + np.sqrt(5)) / 2
F = np.array([[1 / phi, 1 / np.sqrt(phi)], [1 / np.sqrt(phi), -1 / phi]], dtype=complex)
R = np.diag([np.exp(-4j * np.pi / 5), np.exp(3j * np.pi / 5)])
s1 = R
s2 = F @ R @ F.conj().T
gens = [s1, s2, s1.conj().T, s2.conj().T]

def braid(n, rng):
    U = np.eye(2, dtype=complex)
    for _ in range(n):
        U = U @ gens[rng.integers(4)]
    return U

def ptraces(U, mmax=3):
    return np.array([np.trace(np.linalg.matrix_power(U, m)) for m in range(1, mmax + 1)])

# ---- scale-up (opt-in via --extend): named braid words, exactness checked per word ----
# "knots" here are braid words; the invariant is the power-trace spectrum Tr(U^m).
_GEN = {1: 0, 2: 1, -1: 2, -2: 3}          # sigma1, sigma2, sigma1^-1, sigma2^-1 -> gens

def word_matrix(word):
    U = np.eye(2, dtype=complex)
    for g in word:
        U = U @ gens[_GEN[g]]
    return U

def exact_det(word):
    # det(R) = exp(-i*pi/5), det(R^-1) = exp(+i*pi/5), det(F R F^dag) = det(R)
    return np.exp(-1j * np.pi * sum(1 if g > 0 else -1 for g in word) / 5)

def knot_list():
    knots = [("unknot  s1 s1^-1", [1, -1]),
             ("trefoil  s1^3", [1, 1, 1]),
             ("figure-8  s1 s2^-1 s1 s2^-1", [1, -2, 1, -2]),
             ("s2^5 (= I)", [2, 2, 2, 2, 2])]
    for k in range(1, 9):
        knots.append((f"s1^{k}", [1] * k))
    for k in range(1, 7):
        knots.append((f"(s1 s2)^{k}", [1, 2] * k))
    r = np.random.default_rng(2026)
    for n in (10, 20, 40, 80, 160):
        for j in range(8):
            knots.append((f"rand n={n} #{j}", list(r.choice([1, 2, -1, -2], n))))
    return knots

def known_ptraces(word, mmax):
    # exact values only where the spectrum is known analytically
    z = np.exp(1j * np.pi / 5)              # R eigenvalues are z^-4 and z^3
    k = len(word)
    if all(g == 1 for g in word) or all(g == 2 for g in word):
        return np.array([z ** (-4 * m * k) + z ** (3 * m * k) for m in range(1, mmax + 1)])
    if word in ([1, -1], [2, 2, 2, 2, 2]):
        return np.full(mmax, 2.0 + 0j)       # U = I
    return None

def check_word(word, mmax):
    U = word_matrix(word)
    p = ptraces(U, mmax)                            # invariant: repeated multiplication
    lam = np.linalg.eigvals(U)                      # independent: eigen-decomposition
    p_eig = np.array([np.sum(lam ** m) for m in range(1, mmax + 1)])
    d = exact_det(word)                            # exact from the word alone
    p_new = [p[0]]
    if mmax > 1:
        p_new.append(p[0] ** 2 - 2 * d)             # Newton: p_m = p1 p_{m-1} - d p_{m-2}
    for m in range(2, mmax):
        p_new.append(p[0] * p_new[m - 1] - d * p_new[m - 2])
    p_new = np.array(p_new)
    pk = known_ptraces(word, mmax)
    return {"eig": np.abs(p - p_eig).max(),
            "newton": np.abs(p - p_new).max(),
            "det": abs(np.linalg.det(U) - d),
            "unit": np.abs(U @ U.conj().T - np.eye(2)).max(),
            "known": np.abs(p - pk).max() if pk is not None else None}

def scaleup(mmax=10, n_stress=8000):
    import time
    t0 = time.perf_counter()
    rows, worst = [], {k: 0.0 for k in ("eig", "newton", "det", "unit", "known")}
    for name, word in knot_list():
        e = check_word(word, mmax)
        for key in worst:
            worst[key] = max(worst[key], e[key] or 0.0)
        rows.append((name, len(word), e))
    dt = time.perf_counter() - t0
    print(f"knots: {len(rows)}   power-trace order m <= {mmax}   runtime {dt:.2f} s")
    print(f"{'knot':30s} {'L':>4s} {'err eig':>9s} {'err Newton':>10s} {'err det':>9s} {'err unit':>9s} {'err known':>9s}")
    for name, L, e in rows:
        known = f"{e['known']:9.2e}" if e["known"] is not None else "        n/a"
        print(f"{name:30s} {L:4d} {e['eig']:9.2e} {e['newton']:10.2e} {e['det']:9.2e} {e['unit']:9.2e} {known}")
    print("max over knots: " + "  ".join(f"{k}={v:.2e}" for k, v in worst.items()))

    # stress: many random words, each checked, aggregate only (a 20k-row table is no deliverable)
    r = np.random.default_rng(7)
    ws = {k: 0.0 for k in ("eig", "newton", "det", "unit")}
    lens = 0
    for _ in range(n_stress):
        word = list(r.choice([1, 2, -1, -2], r.integers(10, 1001)))
        lens += len(word)
        e = check_word(word, mmax)
        for key in ws:
            ws[key] = max(ws[key], e[key])
    ts = time.perf_counter() - t0 - dt
    print(f"stress: {n_stress} random words, lengths 10..1000 (mean {lens / n_stress:.0f}), "
          f"runtime {ts:.2f} s")
    print("max over stress: " + "  ".join(f"{k}={v:.2e}" for k, v in ws.items()))
    print(f"total runtime {time.perf_counter() - t0:.2f} s")

if __name__ == "__main__" and "--extend" in sys.argv:
    scaleup()
    sys.exit(0)

rng = np.random.default_rng(0)
# (a) conjugacy invariance
U = braid(10, rng)
A = rng.standard_normal((2, 2)) + 1j * rng.standard_normal((2, 2))
G, _ = np.linalg.qr(A)                     # random unitary
V = G @ U @ G.conj().T
d = np.abs(ptraces(U) - ptraces(V)).max()
print(f"(a) power-trace conjugacy invariance: max|Tr(U^m)-Tr(V^m)| = {d:.2e}  (expect ~0)")

# (b) distinct braids -> distinct spectra
specs = {}
for _ in range(2000):
    Ub = braid(8, rng)
    key = tuple(np.round(ptraces(Ub), 3))
    specs[key] = specs.get(key, 0) + 1
print(f"(b) 2000 random length-8 braids -> {len(specs)} distinct power-trace spectra")

# (c) T-gate approximation: fidelity vs braid length (random search)
T = np.diag([np.exp(-1j * np.pi / 8), np.exp(1j * np.pi / 8)])   # T in SU(2)
def fid(U):
    Us = U / np.sqrt(np.linalg.det(U))          # normalise to SU(2)
    return float(abs(np.trace(T.conj().T @ Us)) ** 2 / 4)
print(f"(c) best T-gate fidelity by braid length (random search):")
for L in [4, 8, 12, 16, 20, 24]:
    best = max(fid(braid(L, rng)) for _ in range(40000))
    print(f"    L={L:2d}: best fidelity = {best:.6f}")
print("\nNote: exact 0.998986 at L=24 (paper) needs its compiler; random search shows the trend only.")