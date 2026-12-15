# N-02 - MPPI CartPole : 12 graines par K (suite de M-36)

**Date:** 2026-12-15 · **Script:** `science/r2_mppi_cartpole.py --seeds=12` · **Actions:** run `49526082843` · **Preuve:** `docs/bench/actions/r2_mppi_cartpole.txt`

Suite de `M36-mppi-seeds.md` (rapport en encodage casse, conserve tel quel) et du sweep a
5 graines. Commande : `gh workflow run bench.yml -f scripts="r2_mppi_cartpole" -f requirements="numpy" -f cli="--seeds=12"`.

## Resultats mesures (stdout CI, steady-state reward = dernier tiers)

| K | moyenne (12 graines) | ecart-type | min | max |
|---|---|---|---|---|
| 100 | +0.026 | 0.717 | -0.840 | +0.988 |
| 400 | +0.225 | 0.695 | -0.813 | +0.998 |
| 800 | +0.220 | 0.703 | -0.743 | +0.998 |

## Lecture

- **TRUE (mesure)** : l'ecart-type entre graines (~0.7) est ~3x l'effet maximal de K (0.2).
  K=400 et K=800 se valent ; K=100 est legerement en dessous.
- **FALSE** : « K=400 est significativement meilleur que K=800 » - 2 graines suffisent a
  inverser l'ordre.
- **FALSE** : la non-monotonie du sweep a 5 graines (K=100 +0.592, K=400 -0.096,
  K=800 +0.585) se reproduit telle quelle - a 12 graines l'ordre change encore une fois,
  ce qui est exactement la signature d'un bruit de tirage.
- La conclusion qui tient depuis M-36 : **plus de rollouts n'aide pas de facon fiable** ;
  certains seeds echouent (-0.84), d'autres atteignent ~1.0.

Risque residuel : 12 graines ne bornent l'ecart-type qu'a ~20 % pres ; la machine du runner
est saine mais chaque graine est encore une realisation unique d'un systeme chaotique.
