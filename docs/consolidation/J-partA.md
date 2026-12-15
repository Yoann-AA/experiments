# Consolidation J-* - part A

Ids audités : J-51, J-15, J-14, J-18, J-12, J-13, J-19. Règle : `PLAN.md` (chiffre -> rapport,
rapport -> lui-même, pointeur, obsolescence). Arrondis du feed acceptés comme tels.

## J-51 - J51-sphere-rot.md

| ENTRY ID | CLAIM | CHECK | EVIDENCE | VERDICT |
|---|---|---|---|---|
| J-51 | metric : aligned cos 0.97/0.79/0.73/0.75 | arrondis de 0.9692/0.7857/0.7288/0.7536 | J51-sphere-rot.md:28-31 | TRUE |
| J-51 | metric : raw 0.34/0.06/0.01/0.01 | le 3e brut vaut -0.0080, soit -0.01 : le feed écrit 0.01 (signe perdu) | J51-sphere-rot.md:28-31 | FALSE |
| J-51 | metric : yaw 5.6-90 deg | 5.62° à 90.00° | J51-sphere-rot.md:28-31 | TRUE |
| J-51 | detail : l<=6, 64x32, D=128, 384 train, held-out 0.928 | 0.9282 | J51-sphere-rot.md:10-24 | TRUE |
| J-51 | detail : yaw exact = décalage colonne, opérateur par moindres carrés | | J51-sphere-rot.md:14-18 | TRUE |
| J-51 | detail : raw <= 0.34, accord 0.73-0.97 après clé | | J51-sphere-rot.md:36-38 | TRUE |
| J-51 | detail : "The drift grows with the yaw angle" | dérives 0.2483/0.6539/0.7308/0.7016 : 90° (0.7016) < 45° (0.7308), pas monotone | J51-sphere-rot.md:30-31 | FALSE |
| J-51 | detail : "(rank-128 projection limit), not from a geometry break" | le rapport conclut lui-même : "NON ÉTABLI : que la limite de rang 128 soit la cause du gain ... variance de tirage" | J51-sphere-rot.md:92-96, 98-102 | UNVERIFIABLE |
| J-51 | detail : D=256, aligned 0.8747-0.9887 (vs 0.7536-0.9692), held-out 0.9647 | | J51-sphere-rot.md:73-80, 104 | TRUE |
| J-51 | detail : one seed, projections diffèrent | | J51-sphere-rot.md:92-96 | TRUE |

## J-15 - J-batch-blind-krr-repulsive.md

| ENTRY ID | CLAIM | CHECK | EVIDENCE | VERDICT |
|---|---|---|---|---|
| J-15 | metric : argmax invariant | | J-batch-blind-krr-repulsive.md:7 | TRUE |
| J-15 | metric : R recoverable cos=1.0 | cos = 1.000000 | J-batch-blind-krr-repulsive.md:11 | TRUE |
| J-15 | detail : real Qwen 64D | Qwen hidden states -> PCA 64D | J-batch-blind-krr-repulsive.md:6 | TRUE |
| J-15 | detail : ball invariant 2.9e-8 rel | 2.89e-08 | J-batch-blind-krr-repulsive.md:8 | TRUE |
| J-15 | detail : AABB non invariant, 12.32 | | J-batch-blind-krr-repulsive.md:10 | TRUE |
| J-15 | detail : Procrustes 5e-14 | 4.96e-14 (arrondi) | J-batch-blind-krr-repulsive.md:11 | TRUE |

## J-14 - J-batch-blind-krr-repulsive.md (+ J14-scaleup.md cité inline)

| ENTRY ID | CLAIM | CHECK | EVIDENCE | VERDICT |
|---|---|---|---|---|
| J-14 | metric : NN 1.76x | | J-batch-blind-krr-repulsive.md:16 | TRUE |
| J-14 | metric : log-density -11.7 | -11.72 | J-batch-blind-krr-repulsive.md:17 | TRUE |
| J-14 | detail : 0.61->1.08, +16.4->+4.7, 18 pas | 0.6140->1.0806, +16.44->+4.72 | J-batch-blind-krr-repulsive.md:15-17 | TRUE |
| J-14 | detail : N=65k (paper 1M) | | J-batch-blind-krr-repulsive.md:19 | TRUE |
| J-14 | detail : balayage beta, NN 1.55-1.82x, logZ -2.13 à -33.65, beta 10-80, saturation 50-80 | 1,55 (beta 10) à 1,82 (beta 80) ; -2,127 à -33,653 ; "sature (1,81 -> 1,82 entre 50 et 80)" | J14-scaleup.md:71-75, 79-80, 118 | TRUE |

Note J-14 : le balayage beta n'est pas dans le rapport principal cité (J-batch-blind) ; le feed le
pointe inline vers J14-scaleup.md, qui contient bien les chiffres. Pas un défaut, pointeur explicite.

## J-18 - J-batch10-partial-completion.md

| ENTRY ID | CLAIM | CHECK | EVIDENCE | VERDICT |
|---|---|---|---|---|
| J-18 | metric : best KRR 0.091 (gamma=0.1) | 0.0910 (gamma=0.1, k=20, lam=1e-2) ; le meilleur du balayage k x lambda est 2.2452 : "best" désigne le contrôle gamma, que le rapport appelle "its best gamma (0.09)" | J-batch10-partial-completion.md:38, 41, 44 | TRUE (nuance) |
| J-18 | metric : MLP 0.0093 | 0.0093 | J-batch10-partial-completion.md:39 | TRUE |
| J-18 | detail : gamma calibré = mode d'échec, 2.27 au gamma médian-NN | 2.2716 | J-batch10-partial-completion.md:42-43 | TRUE |
| J-18 | detail : ~10x pire que le MLP | 0.0910/0.0093 = 9.8 | J-batch10-partial-completion.md:44-45 | TRUE |
| J-18 | detail : zéro-époque non soutenu | | J-batch10-partial-completion.md:30, 45 | TRUE |

Résidu J-18 (hors entrée) : l'ancien rapport J-batch-blind-krr-repulsive.md:26-27 donne "best
0.2696 (gamma=0.5), calibré 2.32" pour la même expérience - divergence inter-rapports, non citée
par l'entrée ; le feed pointe J-batch10, plus récent.

## J-12 - J-batch10-partial-completion.md

| ENTRY ID | CLAIM | CHECK | EVIDENCE | VERDICT |
|---|---|---|---|---|
| J-12 | metric : 0.0058 vs bruit 0.236 (97.5%) | 0.0058 vs 0.2360 ; (0.236-0.0058)/0.236 = 97.5% (agrégation exacte) | J-batch10-partial-completion.md:15 | TRUE |
| J-12 | detail : convergence ~50 pas Euler (0.0069), plateau ensuite | table 50:0.0069, 100:0.0075, 500:0.0078 ; "converges by ~50 Euler steps" | J-batch10-partial-completion.md:11-17 | TRUE |
| J-12 | detail : mean/std = cible | | J-batch10-partial-completion.md:16 | TRUE |
| J-12 | detail : flow-matching seed, pas le pont complet | | J-batch10-partial-completion.md:18 | TRUE |

Nuance J-12 : 0.0058 (l.15) est inférieur à toutes les valeurs de la table (min 0.0069 à 50 pas,
l.11) ; incohérence interne du rapport, non expliquée, mais le nombre y figure bien.

## J-13 - J-batch10-partial-completion.md

| ENTRY ID | CLAIM | CHECK | EVIDENCE | VERDICT |
|---|---|---|---|---|
| J-13 | metric : LID 809 (L3) -> 2.46 (L24), médiane 5.88 | 809.33, 2.46, 5.88 | J-batch10-partial-completion.md:23-24 | TRUE |
| J-13 | detail : 1921 tokens, dim 896 | | J-batch10-partial-completion.md:22 | TRUE |
| J-13 | detail : début quasi plein-dim, compression ~2.5 | | J-batch10-partial-completion.md:23, 26-27 | TRUE |
| J-13 | detail : stable k=5/10/20 | 3.02/2.46/2.26 - mot du rapport ; écart ~25%, "stable" est optimiste | J-batch10-partial-completion.md:25 | TRUE (nuance) |

Note J-13 : le rapport signale "process exited 1" (l.28) ; l'entrée ne le reprend pas - caveat
d'exécution, pas un chiffre.

## J-19 - J-batch10-partial-completion.md (+ J-T4-gpu-results.md, M36-mppi-12seeds.md, txt Actions)

| ENTRY ID | CLAIM | CHECK | EVIDENCE | VERDICT |
|---|---|---|---|---|
| J-19 | metric : CPU steady 0.706 (K=400) | K=100 0.991, K=400 0.706, K=800 0.997 | J-batch10-partial-completion.md:52-54 | TRUE |
| J-19 | metric : T4 10 graines, toutes NEGATIF (-0.14/-0.06/-0.20) | -0.136/-0.059/-0.198 | J-T4-gpu-results.md:13-15, 43-45 | TRUE |
| J-19 | detail : monte la perche vs hasard 0.017, 45° résiduel à K=400 | final /theta/ = 0.787 rad = 45.1° | J-batch10-partial-completion.md:56 | TRUE |
| J-19 | detail : sweep K non monotone, variance mono-graine | 0.991/0.706/0.997 | J-batch10-partial-completion.md:57-58 | TRUE |
| J-19 | detail : T4 torch 2.14.1+cu130, 10 graines, moyennes -0.136+-0.651, -0.059+-0.641, -0.198+-0.571 | | J-T4-gpu-results.md:1, 43-45 | TRUE |
| J-19 | detail : sweep CPU 5 graines sur Actions (r2_mppi_cartpole.txt) : +0.592+-0.664 / -0.096+-0.726 / +0.585+-0.343 | le txt cité contient le run 12 graines (+0.026/+0.225/+0.220, l.3-5) ; les moyennes 5 graines ne subsistent qu'en M36-mppi-12seeds.md:22-23, sans écart-type ; grep 0.664/0.726/0.343 : aucune source hors copies du feed (feed.json, MASTER.md:65, COMPENDIUM.md:161) | bench/actions/r2_mppi_cartpole.txt:3-5 ; M36-mppi-12seeds.md:22-23 | FALSE |
| J-19 | detail : rerun 12 graines +0.026+-0.717, +0.225+-0.695, +0.220+-0.703 | | M36-mppi-12seeds.md:12-14 ; r2_mppi_cartpole.txt:3-5 | TRUE |
| J-19 | detail : l'ordre change encore | | M36-mppi-12seeds.md:22-24 | TRUE |

## Synthèse

- **Défauts : 3**, sur 2 entrées.
  1. J-51 metric : le 3e brut est écrit 0.01 au lieu de -0.01 (rapport : -0.0080).
  2. J-51 detail : "drift grows with the yaw angle (rank-128 projection limit), not from a geometry
     break" - la monotonie est fausse à 90° et la cause rang-128 est explicitement NON ÉTABLIE par
     la section d'extension du rapport.
  3. J-19 detail : le sweep CPU 5 graines est attribué à un txt qui contient désormais le run 12
     graines ; les écarts-types 0.664/0.726/0.343 n'existent dans aucun fichier de preuve.
- **Sans défaut : 5 entrées** - J-15, J-14, J-18, J-12, J-13 (nuances notées, non comptées).
- **Résidus** : divergence inter-rapports J-18 (0.0910 vs 0.2696 "best") ; 0.0058 de J-12 absent
  de sa table de convergence ; "stable across k" de J-13 à ~25% d'écart.

## Corrections proposées (texte exact)

1. J-51 `metric` :
   `aligned cos 0.97/0.79/0.73/0.75 vs raw 0.34/0.06/-0.01/0.01 (yaw 5.6-90 deg)`
2. J-51 `detail`, remplacer la phrase
   "The drift grows with the yaw angle (rank-128 projection limit), not from a geometry break."
   par :
   `The drift is large at all yaw angles (0.25/0.65/0.73/0.70, non-monotone at 90 deg); the
   rank-128 projection-limit explanation is consistent with the D=256 gain but NOT established
   (one seed, projections differ between runs).`
3. J-19 `detail`, remplacer la phrase du sweep 5 graines par :
   `5-seed CPU sweep (means only, M36-mppi-12seeds.md:22): K=100 +0.592, K=400 -0.096,
   K=800 +0.585 -- seed spread dwarfs any K effect; per-K std not archived (the Actions txt now
   holds the 12-seed run).`
   (Supprimer la phrase est aussi acceptable : le rerun 12 graines qui suit la remplace.)
