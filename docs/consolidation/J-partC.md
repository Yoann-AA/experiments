# Consolidation J-* - part C (fragment)

Date : 2026-12-15 · Entrées : J-08, J-22, J-23, J-24, J-20, J-21, J-06 · Règle : `docs/consolidation/PLAN.md` §Regle d'audit.
Convention : un arrondi fidèle (1-2 chiffres significatifs) d'un nombre du rapport est TRUE ; une valeur à un ordre de grandeur près est notée TRUE (réserve) ; un nombre absent ou faux est DEFAUT.
J-22 et J-23/J-24 partagent `J-batch5-dp-kessler.md`, J-20/J-21/J-06 partagent `J-batch6-fmm-synth.md`.

---

## J-08 - Arbitrary-subset marginalization over 1M

Rapport cité : `J-batch4-tt-cp-marginal.md` (section aux lignes 27-37).

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-08 | metric « exact » | marginal vectorisée = accumulation brute force pour chaque sous-ensemble | J-batch4-tt-cp-marginal.md:36 | TRUE |
| J-08 | metric « 45-3257x faster than brute » | tableau : 71x, 3257x, 45x → min 45, max 3257 | J-batch4-tt-cp-marginal.md:32-34 | TRUE |
| J-08 | detail « 2^20 joint » | « 2^20 = 1,048,576 entries » | J-batch4-tt-cp-marginal.md:28 | TRUE |
| J-08 | detail « Full marginal = 1.0 » | « full marginal = 1.000000 » (arrondi) | J-batch4-tt-cp-marginal.md:36 | TRUE (arrondi) |

Aucun défaut. Pas de section de correction postérieure dans le rapport ; pas d'obsolescence.

---

## J-22 - XENO-DP-ORACLE (Laplace mechanism)

Rapport cité : `J-batch5-dp-kessler.md` ; le detail cite aussi `J22-scaleup.md`.

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-22 | metric « ratio <= e^eps exact » | max density ratio = colonne e^eps (1.1052…7.3891) ; borne atteinte, pas seulement respectée | J-batch5-dp-kessler.md:8-11,13 ; J22-scaleup.md:20-22 | TRUE |
| J-22 | metric « std=sqrt2/eps » | « empirical noise std = sqrt2/eps exactly » ; écart 14.148 vs 14.142 à eps=0.1 = bruit Monte-Carlo | J-batch5-dp-kessler.md:8,14 | TRUE (réserve MC) |
| J-22 | detail « MAE ~ 1/eps » | « MAE ~ 1/eps tradeoff » | J-batch5-dp-kessler.md:15 | TRUE |
| J-22 | detail « min(eps1, eps2) (±4e-5) » | tableau : 0.100037/0.100037/0.5/1.0/1.0/2.0 ≈ min de chaque paire, à 4e-5 près | J22-scaleup.md:45-52,54-55 | TRUE (voir réserve) |
| J-22 | detail « naive sum is 50-83% loose » | écarts relatifs 49.98 % à 83.33 % | J22-scaleup.md:47-52,59 | TRUE |
| J-22 | detail « round-2 check : somme exacte à delta=0 ; 25-37 % à delta>0 » | absent de J22-scaleup.md (grep `round-2`, `delta`, `25-37` : aucun match) ; les nombres existent dans le doc de benchmark | PROMPT-BENCH-REAL2.md:12-15 (et non J22-scaleup.md) | UNVERIFIABLE dans le rapport cité - DEFAUT (pointeur) |

Réserve sur `min` : `J22-scaleup.md:54` écrit « le maximum des deux epsilons (min(eps1, eps2)) » - la prose se contredit, mais le tableau (:45-52) donne bien le min ; l'entrée feed suit le tableau, donc elle est correcte.

**Correction proposée (detail J-22)** - remplacer l'attribution du round-2 :
> DP guarantee verified: density ratio between neighbours never exceeds e^eps; noise std exactly sqrt2/eps; MAE ~ 1/eps tradeoff. Composition (J22-scaleup.md): the exact composed eps of two Laplace mechanisms = min(eps1, eps2) (±4e-5), while the naive sum is 50-83% loose for that pooled output. Round-2 check (docs/bench/prompt-bench/PROMPT-BENCH-REAL2.md: for the standard joint composition the sum is exact at delta=0, and at delta>0 it overestimates by 25-37%).

---

## J-23 - XENO-KESSLER-ORBIT (Kepler 2-body)

Rapport cité : `J-batch5-dp-kessler.md` (lignes 17-28).

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-23 | metric « closure 2e-13 » | « down to the float64 floor (~2e-13) » ; tableau 2.29e-13 et 2.46e-13 à 10k/100k pas | J-batch5-dp-kessler.md:27,23-24 | TRUE |
| J-23 | metric « dE/dL ~1e-13 » | « energy and angular momentum conserved to ~1e-13 » ; vrai à 10k+ pas (6.22e-15/7.22e-15, 2.61e-14/2.32e-14), faux à 1000 pas (7.74e-12/4.08e-12) | J-batch5-dp-kessler.md:28,22-24 | TRUE (réserve : pas 1000) |
| J-23 | detail « 4th-order convergence » | « closure improves with step count (4th-order RK4) » | J-batch5-dp-kessler.md:27 | TRUE |
| J-23 | detail « analytic E=-0.5 matched » | « analytic specific energy -mu/(2a) = -0.5 matches the numeric E0 exactly » | J-batch5-dp-kessler.md:26 | TRUE |
| J-23 | detail « RK4 one period a=1 e=0.3 » | « Kepler two-body a=1, e=0.3, mu=1, RK4 for one period T=6.2832 » | J-batch5-dp-kessler.md:18 | TRUE |

Aucun défaut du feed. Réserve : le titre du feed ne précise pas le nombre de pas, alors que ~1e-13 n'est atteint qu'à 10k+ pas.

---

## J-24 - XENO-3BODY-CHAOS (Lyapunov)

Rapport cité : `J-batch5-dp-kessler.md` (lignes 30-36).

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-24 | metric « energy drift 6e-13 » | « drift 5.95e-13 » (6e-13 = arrondi ; la valeur exacte n'apparaît pas sous cette forme) | J-batch5-dp-kessler.md:32 | TRUE (arrondi) |
| J-24 | metric « Lyapunov 0.113>0 » | « fitted Lyapunov exponent ~= 0.113 / time (>0 = chaotic) » | J-batch5-dp-kessler.md:34 | TRUE |
| J-24 | detail « energy & momentum conserved to ~1e-13 » | énergie 5.95e-13 (~6e-13, 6x au-dessus de 1e-13) ; moment 1.82e-14 ; contredit la metric 6e-13 de la même entrée | J-batch5-dp-kessler.md:32-33 | FALSE (énergie) / TRUE (momentum) |
| J-24 | detail « lambda~0.113 = chaos confirmed » | séparation 1e-6 → 2.236e-05, exposant positif | J-batch5-dp-kessler.md:34-36 | TRUE |

**Correction proposée (detail J-24)** :
> Three-body RK4: energy & momentum conserved (drift 5.95e-13 / 1.82e-14); nearby trajectories diverge exponentially (lambda~0.113) = chaos confirmed.

---

## J-20 - Program-Synth (enumerate & prune)

Rapport cité : `J-batch6-fmm-synth.md` (section lignes 20-25 ; J-20b/J-20c postérieurs portent sur d'autres expériences).

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-20 | metric « 54 unique candidates » | « unique candidate programs explored: 54 » | J-batch6-fmm-synth.md:24 | TRUE |
| J-20 | metric « exact fit » | « matches all 25 examples » | J-batch6-fmm-synth.md:25 | TRUE |
| J-20 | detail « 25 I/O examples » | « 25 examples (a,b in 0..4) » | J-batch6-fmm-synth.md:22 | TRUE |
| J-20 | detail « synthesized (b + a*a) » | « synthesized (b + (a * a)) » | J-batch6-fmm-synth.md:25 | TRUE |
| J-20 | detail « Semantic dedup by value-signature » | « semantic dedup by value-signature » | J-batch6-fmm-synth.md:23 | TRUE |

Aucun défaut. Les sections J-20b (:27-39) et J-20c (:56-62) sont des expériences distinctes, elles ne retractent pas J-20.

---

## J-21 - XENO-CAUSAL-RUNG3 (do & counterfactual)

Rapport cité : `J-batch6-fmm-synth.md` (lignes 41-54).

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-21 | metric « Rung-2 err 2e-3 » | « max error 0.0022 » (2e-3 = arrondi) | J-batch6-fmm-synth.md:52 | TRUE (arrondi) |
| J-21 | metric « Rung-3 = Rung-2 » | « Rung-3 ... matches the interventional mean: max diff 0.0011 » + « counterfactuals ... reproduce what a fresh intervention would give » ; égalité approchée, pas exacte | J-batch6-fmm-synth.md:53-54 | TRUE (approximatif) |
| J-21 | detail « max err 0.0022 » | « max error 0.0022 » | J-batch6-fmm-synth.md:52 | TRUE |
| J-21 | detail « max diff 0.0011 » | « max diff 0.0011 » | J-batch6-fmm-synth.md:53 | TRUE |
| J-21 | detail « SCM X->Z->Y, matches analytic 3z » | SCM X=Nx, Z=2X+Nz, Y=3Z+X+Ny ; « Analytic E[Y|do(Z=z)] = 3z » | J-batch6-fmm-synth.md:43,52 | TRUE |

Aucun défaut.

---

## J-06 - XENO-FMM-64D (multipole kernel sum)

Rapport cité : `J-batch6-fmm-synth.md` (lignes 3-18).

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-06 | metric « 5.6x @D=2 » | tableau D=2 : speedup 5.6x | J-batch6-fmm-synth.md:9 | TRUE |
| J-06 | metric « 1.0x @D=8/64 » | tableau D=8 : 1.0x ; D=64 : 1.0x | J-batch6-fmm-synth.md:10-11 | TRUE |
| J-06 | detail « error ~1e-2 throughout » | 3.59e-02, 1.13e-02, 1.14e-02 ; le rapport écrit lui-même « accurate everywhere (1e-2) » - 3.6e-2 à D=2 est 3.6x au-dessus | J-batch6-fmm-synth.md:9-11,13 | TRUE (réserve) |
| J-06 | detail « curse of dimensionality » | « that is the curse of dimensionality for multipole methods, measured » | J-batch6-fmm-synth.md:16 | TRUE |
| J-06 | detail « Honest negative for high D » | verdict « FALSE in high D (honest negative) » ; correction interne : l'ancien verdict TRUE (error-only) est explicitement retiré | J-batch6-fmm-synth.md:3,17-18 | TRUE |

Aucun défaut. La correction interne (:17-18) est correctement répercutée dans l'entrée - pas de pattern I-09.

---

## Synthèse part C

- Entrées auditées : 7 (J-08, J-22, J-23, J-24, J-20, J-21, J-06).
- DEFAUTS trouvés : **2**
  1. **J-22** (pointeur) : les chiffres du « round-2 check » (somme exacte à delta=0 ; surestimation 25-37 % à delta>0) n'apparaissent pas dans `J22-scaleup.md` ; ils viennent de `PROMPT-BENCH-REAL2.md:12-15`. Correction exacte proposée ci-dessus.
  2. **J-24** (précision) : detail « conserved to ~1e-13 » alors que la dérive d'énergie est 5.95e-13 (~6e-13) et que la metric de la même entrée dit 6e-13. Correction exacte proposée ci-dessus.
- Entrées sans défaut : J-08, J-23, J-20, J-21, J-06.
- Réserves documentées (pas des défauts du feed) : `J22-scaleup.md:54` dit « maximum » là où le tableau (:45-52) donne min - le feed suit le tableau ; écart-type empirique 14.148 vs 14.142 à eps=0.1 (bruit MC) ; J-23 « ~1e-13 » seulement à 10k+ pas (7.74e-12 à 1000) ; J-06 « ~1e-2 » inclut 3.59e-02.
- Risque résiduel : rapports compagnons (`M28-j08-scaleup.md`, `M40-j23-orbits.md`, `M37-j20-grammar.md`, `M38-j21-rung4.md`) non audités ici car non cités par les entrées ; ils pourraient nuancer (sans les rétracter) les résultats de base.
