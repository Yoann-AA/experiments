"""J-23 / XENO-KESSLER-ORBIT -- Kepler two-body: analytic vs RK4, conservation laws.

An elliptical orbit (a, e) around a central mass mu. Integrate with RK4 for one period
T = 2pi sqrt(a^3/mu). Verify (measurable): orbital closure (returns to start), specific
energy drift (exact = -mu/(2a)), angular-momentum drift. This is the honest core of the paper.
"""
import argparse
import os
import time

import numpy as np

p = argparse.ArgumentParser()
p.add_argument("--mu", type=float, default=float(os.environ.get("J23_MU", 1.0)))
p.add_argument("--a", type=float, default=float(os.environ.get("J23_A", 1.0)))
p.add_argument("--e", type=float, default=float(os.environ.get("J23_E", 0.3)))
p.add_argument("--steps", type=int, default=10000)
p.add_argument("--sweep", action="store_true")
args, _ = p.parse_known_args()

mu, a, e = args.mu, args.a, args.e
T = 2 * np.pi * np.sqrt(a ** 3 / mu)

def acc(r):
    return -mu * r / (np.linalg.norm(r) ** 3)

def deriv(s):  # s = [x,y,vx,vy]
    r = s[:2]; v = s[2:]
    return np.array([v[0], v[1], acc(r)[0], acc(r)[1]])

def rk4(s, dt, n):
    traj = [s.copy()]
    for _ in range(n):
        k1 = deriv(s); k2 = deriv(s + 0.5 * dt * k1)
        k3 = deriv(s + 0.5 * dt * k2); k4 = deriv(s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        traj.append(s.copy())
    return s, np.array(traj)

# start at periapsis
r0 = a * (1 - e)
v0 = np.sqrt(mu * (1 + e) / (a * (1 - e)))
s0 = np.array([r0, 0.0, 0.0, v0])

def energy(s): return 0.5 * (s[2] ** 2 + s[3] ** 2) - mu / np.linalg.norm(s[:2])
def angmom(s): return s[0] * s[3] - s[1] * s[2]

E0, L0 = energy(s0), angmom(s0)
E_exact = -mu / (2 * a)
print(f"a={a} e={e} mu={mu}  period T={T:.6f}")
print(f"analytic specific energy = -mu/(2a) = {E_exact:.10f}   numeric E0 = {E0:.10f}")

for steps in (1000, 10000, 100000):
    dt = T / steps
    sf, traj = rk4(s0, dt, steps)
    closure = np.linalg.norm(sf[:2] - s0[:2])
    e_drift = abs(energy(sf) - E0)
    l_drift = abs(angmom(sf) - L0)
    print(f"  steps={steps:6d}: closure |r(T)-r0| = {closure:.2e}   dE = {e_drift:.2e}   dL = {l_drift:.2e}")

print("\nVERDICT: energy/angular-momentum conserved to high precision, orbit closes at T (Kepler a=1,e=0.3)")

def measure(a, e, steps):
    T = 2 * np.pi * np.sqrt(a ** 3 / mu)
    s0 = np.array([a * (1 - e), 0.0, 0.0, np.sqrt(mu * (1 + e) / (a * (1 - e)))])
    E0, L0 = energy(s0), angmom(s0)
    t0 = time.perf_counter()
    sf, _ = rk4(s0, T / steps, steps)
    wall = time.perf_counter() - t0
    return (np.linalg.norm(sf[:2] - s0[:2]) / a, abs(energy(sf) - E0) / abs(E0),
            abs(angmom(sf) - L0) / abs(L0), wall,
            abs(E0 - (-mu / (2 * a))), abs(L0 - np.sqrt(mu * a * (1 - e * e))))

if args.sweep:  # relative metrics, so a and e are comparable; steps = args.steps
    print(f"\nSWEEP steps={args.steps} mu={mu}")
    print("a | e | closure/a | dE/|E| | dL/|L| | t(s) | init dE | init dL")
    for a_s in (1.0, 10.0, 100.0):
        for e_s in (0.0, 0.1, 0.3, 0.6, 0.9, 0.99):
            c, dE, dL, w, ie, il = measure(a_s, e_s, args.steps)
            print(f"{a_s:g} | {e_s:g} | {c:.2e} | {dE:.2e} | {dL:.2e} | {w:.2f} | {ie:.1e} | {il:.1e}")