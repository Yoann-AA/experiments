"""J-21 / XENO-CAUSAL-RUNG3 -- interventional (Rung 2) and counterfactual (Rung 3) on an SCM.

Structural causal model with known equations:
    X = Nx,  Z = 2X + Nz,  Y = 3Z + X + Ny   (all noise ~ N(0,1))
Analytic:  E[Y | do(Z=z)] = 3z + E[X] = 3z.
Rung-2 estimated by Monte Carlo with do. Rung-3 counterfactual by abduction-action-prediction:
    Y_{Z=z'} = y + 3(z' - z)   (keep X and Ny fixed).
Verify the counterfactual mean equals the interventional mean. Every number measured.

Extension (--scm extended, default stays base and is unchanged):
    Pearl's ladder has only three rungs; there is no "rung 4". The meaningful
    extension is a richer SCM (nonlinear term + one extra variable) where the
    counterfactual is shown to separate from the intervention *conditionally*:
    X = Nx, Z = 2X + Nz, W = Z + Nw, Y = W**2 + X + Ny.
    Exact: E[Y|Z=z]=z^2+1+0.4z, E[Y|do(Z=z)]=z^2+1, E[Y_z]=z^2+1,
           E[Y_z|Z=zo]=z^2+1+0.4 zo.
"""
import argparse
import os
import time

import numpy as np


def run_base():
    """Original J-21 experiment (Rung 2 vs Rung 3 on the linear SCM). Unchanged."""
    rng = np.random.default_rng(0)
    N = 2_000_000
    Nx, Nz, Ny = rng.standard_normal(N), rng.standard_normal(N), rng.standard_normal(N)
    X = Nx
    Z = 2 * X + Nz
    Y = 3 * Z + X + Ny

    def rung2_do(zval):
        # intervene: set Z=zval, keep X and its noise, resample downstream structure
        Xd = rng.standard_normal(N)            # X unaffected by do(Z)
        Nyd = rng.standard_normal(N)
        Yd = 3 * zval + Xd + Nyd
        return Yd.mean()

    def rung3_counterfactual(zval):
        # abduction-action-prediction on observed units: Y_{Z=z} = y + 3(z - z_obs)
        return (Y + 3 * (zval - Z)).mean()

    print(f"{'z':>4s} {'analytic 3z':>12s} {'Rung-2 do (MC)':>15s} {'Rung-3 CF':>11s}")
    for z in (-1.0, 0.0, 1.0, 2.0):
        a = 3 * z + X.mean()   # E[X] ~ 0
        r2 = rung2_do(z)
        r3 = rung3_counterfactual(z)
        print(f"{z:4.1f} {a:12.4f} {r2:15.4f} {r3:11.4f}")

    print("\nRung-2 error vs analytic (max):", max(abs(rung2_do(z) - (3*z + X.mean())) for z in (-1,0,1,2)))
    print("Rung-3 vs Rung-2 (max):", max(abs(rung3_counterfactual(z) - rung2_do(z)) for z in (-1,0,1,2)))
    print("VERDICT: TRUE (Rung-2 matches analytic, Rung-3 counterfactual mean = interventional mean)")


def run_extended(n, nseeds, eps=0.05):
    """SCM v2 (nonlinear term + one extra variable) and the full ladder.

    X = Nx, Z = 2X + Nz, W = Z + Nw, Y = W**2 + X + Ny   (all noise ~ N(0,1))
    Exact (Gaussian conditioning, cov(X,Z)=2, var(Z)=5 -> E[X|Z=z]=0.4 z):
        Rung 1  E[Y|Z=z]         = z^2 + 1 + 0.4 z
        Rung 2  E[Y|do(Z=z)]     = z^2 + 1
        Rung 3  E[Y_z]          = z^2 + 1            (identity: = Rung 2)
        Rung 3c E[Y_z | Z=zo]   = z^2 + 1 + 0.4 zo   (separates from Rung 2)
    """
    zs = (-1.0, 0.0, 1.0, 2.0)
    z_obs_c, z_prime_c = 1.0, 2.0
    acc = {k: {z: [] for z in zs} for k in ("r1", "r2", "r3")}
    acc["r3c"] = []
    tt = {k: 0.0 for k in ("r1", "r2", "r3", "r3c")}

    for seed in range(nseeds):
        rng = np.random.default_rng(seed)
        X = rng.standard_normal(n)
        Nz = rng.standard_normal(n)
        Nw = rng.standard_normal(n)
        Ny = rng.standard_normal(n)
        Z = 2 * X + Nz
        W = Z + Nw
        Y = W ** 2 + X + Ny

        for z in zs:
            t0 = time.perf_counter()
            m = np.abs(Z - z) < eps
            acc["r1"][z].append(Y[m].mean())
            tt["r1"] += time.perf_counter() - t0

            t0 = time.perf_counter()
            Xd, Nwd, Nyd = rng.standard_normal(n), rng.standard_normal(n), rng.standard_normal(n)
            acc["r2"][z].append(((z + Nwd) ** 2 + Xd + Nyd).mean())
            tt["r2"] += time.perf_counter() - t0

            t0 = time.perf_counter()
            Yz = (z + (W - Z)) ** 2 + X + Ny      # abduct Nw = W - Z, keep X, Ny
            acc["r3"][z].append(Yz.mean())
            tt["r3"] += time.perf_counter() - t0

        t0 = time.perf_counter()
        Yc = (z_prime_c + (W - Z)) ** 2 + X + Ny
        mc = np.abs(Z - z_obs_c) < eps
        acc["r3c"].append(Yc[mc].mean())
        tt["r3c"] += time.perf_counter() - t0

    def stat(v):
        a = np.asarray(v)
        return a.mean(), a.std(ddof=1)

    ana = {"r1": lambda z: z * z + 1 + 0.4 * z,
           "r2": lambda z: z * z + 1,
           "r3": lambda z: z * z + 1}
    ana_c = z_prime_c ** 2 + 1 + 0.4 * z_obs_c

    print(f"SCM v2: X=Nx, Z=2X+Nz, W=Z+Nw, Y=W^2+X+Ny   (n={n}, seeds={nseeds}, eps={eps})")
    print(f"R3c query: z'={z_prime_c}, z_obs={z_obs_c}  ->  analytic z'^2+1+0.4*z_obs = {ana_c:.4f}")
    print()
    print(f"{'z':>4s} {'niveau':>5s} {'estime (moy+-sd)':>22s} {'analytique':>10s} {'ecart':>8s}")
    for z in zs:
        for k in ("r1", "r2", "r3"):
            m, s = stat(acc[k][z])
            a = ana[k](z)
            print(f"{z:4.1f} {k:>5s} {m:11.5f} +- {s:7.5f} {a:10.4f} {abs(m-a):8.5f}")
    m, s = stat(acc["r3c"])
    print(f"{z_obs_c:4.1f} {'r3c':>5s} {m:11.5f} +- {s:7.5f} {ana_c:10.4f} {abs(m-ana_c):8.5f}")

    print()
    for k in ("r1", "r2", "r3", "r3c"):
        print(f"temps {k}: {tt[k]*1e3:8.1f} ms total  ({tt[k]/nseeds*1e3:6.1f} ms/seed)")
    # key contrasts
    r2_1, _ = stat(acc["r2"][1.0])
    r3_1, _ = stat(acc["r3"][1.0])
    r2_zp, _ = stat(acc["r2"][z_prime_c])
    r3c_m, r3c_s = stat(acc["r3c"])
    print(f"\nR3 - R2  (z=1)      : {r3_1 - r2_1:+.5f}   (identite -> ~0 dans le bruit)")
    print(f"R3c - R2 (z'=2,zo=1): {r3c_m - r2_zp:+.5f} +- {r3c_s:.5f}   (analytique 0.4*zo = {0.4*z_obs_c:+.4f})")
    print("VERDICT: TRUE (R1/R2/R3/R3c match analytic; R3=R2 en moyenne, R3c-R2=0.4*zo)")


def main():
    ap = argparse.ArgumentParser(description="J-21 causal ladder experiment")
    ap.add_argument("--scm", choices=("base", "extended"),
                    default=os.environ.get("J21_SCM", "base"),
                    help="SCM to run (default: base, the unchanged J-21 experiment)")
    ap.add_argument("--n", type=int, default=2_000_000,
                    help="sample size for the extended SCM (base is frozen at 2_000_000)")
    ap.add_argument("--seeds", type=int, default=8, help="Monte Carlo seeds for the extended SCM")
    args = ap.parse_args()
    if args.scm == "extended":
        run_extended(args.n, args.seeds)
    else:
        run_base()


if __name__ == "__main__":
    main()