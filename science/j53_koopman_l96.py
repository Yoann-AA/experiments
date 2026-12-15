"""J-53 / XENO-LORENZ96-KOOPMAN -- data-driven Koopman operator of a chaotic system.

Lorenz-96 (n sites, F=8) is integrated with RK4 to build a trajectory; EDMD fits a
linear operator K on a polynomial dictionary Psi(x) = [x, 1, x_i x_j (i<=j)] from
consecutive pairs:  Psi(x_{t+1}) ~= K Psi(x_t).  Closed-loop prediction then uses
ONLY matrix-vector products - zero PDE/RHS calls at inference - and is scored by
the cosine to the true trajectory over 20 steps, against a persistence baseline.
Honest expectation: a few steps ok, then chaotic divergence.
"""
import time

import numpy as np

N = 40
F = 8.0
DT = 0.01
SPIN = 2000
TRAIN = 3000
HORIZON = 20
rng = np.random.default_rng(0)


def rhs(x):
    return (np.roll(x, -1) - np.roll(x, 2)) * np.roll(x, 1) - x + F


def rk4(x):
    k1 = rhs(x)
    k2 = rhs(x + DT / 2 * k1)
    k3 = rhs(x + DT / 2 * k2)
    k4 = rhs(x + DT * k3)
    return x + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


iu = np.triu_indices(N)
M = N + 1 + iu[0].size


def psi(x):
    out = np.empty(M)
    out[:N] = x
    out[N] = 1.0
    out[N + 1:] = np.outer(x, x)[iu]
    return out


t0 = time.time()
x = F + 0.1 * rng.standard_normal(N)
for _ in range(SPIN):
    x = rk4(x)
X = np.empty((TRAIN + HORIZON + 1, N))
X[0] = x
for t in range(1, TRAIN + HORIZON + 1):
    X[t] = rk4(X[t - 1])

P = np.array([psi(v) for v in X[:TRAIN]])
Q = np.array([psi(v) for v in X[1:TRAIN + 1]])
KT, *_ = np.linalg.lstsq(P, Q, rcond=None)   # Psi_next ~= Psi @ KT  =>  K = KT.T
K = KT.T
print(f"n={N} F={F} dt={DT}  observables={M}  train pairs={TRAIN}  fit {time.time()-t0:.1f} s")

# closed loop: only K @ psi(x) - no rhs call
x0 = X[TRAIN]
xp = x0.copy()
coss, errs = [], []
for h in range(1, HORIZON + 1):
    xp = (K @ psi(xp))[:N]
    truth = X[TRAIN + h]
    c = float(xp @ truth / (np.linalg.norm(xp) * np.linalg.norm(truth)))
    coss.append(c)
    errs.append(float(np.linalg.norm(xp - truth) / np.linalg.norm(truth)))
# persistence baseline (x_{t+h} ~ x_t)
pers = [float(x0 @ X[TRAIN + h] / (np.linalg.norm(x0) * np.linalg.norm(X[TRAIN + h])))
        for h in range(1, HORIZON + 1)]
for h in (1, 5, 10, 20):
    print(f"step {h:2d}: koopman cos={coss[h-1]:.4f} relerr={errs[h-1]:.4f} | persistence cos={pers[h-1]:.4f}")
print(f"mean cos over {HORIZON} steps: koopman {np.mean(coss):.4f}  persistence {np.mean(pers):.4f}")
print(f"first step where koopman cos < persistence cos: "
      f"{next((h for h, (a, b) in enumerate(zip(coss, pers), 1) if a < b), 'never')}")
print(f"RESULT: {'PASS' if np.mean(coss) > np.mean(pers) else 'FAIL'} (koopman beats persistence on the horizon mean)")
t0 = time.time()
for _ in range(50):
    z = x0.copy()
    for _ in range(HORIZON):
        z = rk4(z)
t_pde = (time.time() - t0) / 50 / HORIZON
t0 = time.time()
for _ in range(50):
    z = x0.copy()
    for _ in range(HORIZON):
        z = (K @ psi(z))[:N]
t_koop = (time.time() - t0) / 50 / HORIZON
print(f"cost per step (mean over 50 x {HORIZON} steps): PDE {t_pde*1e3:.3f} ms vs Koopman {t_koop*1e3:.3f} ms  (x{t_pde/t_koop:.1f})")
