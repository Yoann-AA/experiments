# SPEC-part2 : conformité des résultats livrés aux specs d'origine (groupe 2)

Date : 2026-12-15 · Périmètre : 8 specs de `C:\Users\Yuri\Desktop\PROMPTS\` · Aucun rapport, aucune spec et aucun `feed.json` modifié.

Légende des verdicts :

- **CIBLE ATTEINTE** : mesure égale ou meilleure que la cible de la spec.
- **ECART DOCUMENTE** : mesure différente, et le rapport nomme l'écart avec la spec ou le papier.
- **ECART NON DOCUMENTE** : mesure différente, sans mention de l'écart (le rapport peut conclure TRUE/PARTIAL par ailleurs).
- **NON TESTE** : aucune mesure de la grandeur revendiquée.

Les références `spec:N` renvoient au fichier de spec listé sous chaque titre ; les autres références sont relatives à `docs/`.

## 1. Compact Random-Fourier Neural Networks

Spec : `PROMPTS/Compact Random-Fourier Neural Networks v.md:7` · Rapports : `docs/J-batch2-rff-synapse.md`, `docs/J17-scaleup.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N neurones cosinus sur coreset | N = 2^20 = 1 048 576 ; coreset 64 points | 20 000 candidats, 12 sélectionnés ; « without the 64-point coreset tuning » | ECART NON DOCUMENTE | spec:7 ; J17-scaleup.md:10,20 ; J-batch2-rff-synapse.md:4,13-14 |
| Dimension d'entrée | R^16, 4 dimensions actives | D = 8 (4 actives) | ECART NON DOCUMENTE | spec:7 ; J17-scaleup.md:10 |
| Construction 12 neurones, zéro backprop | 245.65 ms | 38 s (run par défaut) | ECART NON DOCUMENTE | spec:7 ; J17-scaleup.md:28 |
| Erreur Train / Test | 0.00165 / 0.01907 | 0.86844 / 1.20565 | ECART DOCUMENTE | spec:7 ; J17-scaleup.md:11-12 ; J-batch2-rff-synapse.md:13-14 |
| R² sur 256 échantillons test | 0.9723 | non calculé | NON TESTE | spec:7 ; J17-scaleup.md:11-12 |

Note : `J17-scaleup.md:67-77` montre qu'à nombre de features égal, OMP approxime le noyau moins bien que l'aléatoire (ratio 0.80-0.89x). Cela nuance la prémisse de sélection gloutonne, mais ne mesure aucune cible absolue de la spec.

## 2. Zero-Epoch Local Kernel Ridge Regression

Spec : `PROMPTS/Zero-Epoch Local Kernel Ridge Regression.md:5-12` · Rapports : `docs/J-batch-blind-krr-repulsive.md`, `docs/M35-j18-scaleup.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N points et build d'index | N = 1 048 576 en R^32 ; build 524-780 ms | 1500 train / 400 test, cible 4D ; pas d'index 1M (M35 balaie d = 4..64) | NON TESTE | spec:7 ; J-batch-blind-krr-repulsive.md:22 ; M35-j18-scaleup.md:52-58 |
| KRR Test MSE et latence | 0.00619 en 7.86 ms/query | 0.2696 (best, gamma=0.5) ; 2.32 (gamma calibré, k=20, lam=0.1) ; 1.53 ms/q à d=4 | ECART NON DOCUMENTE | spec:9 ; J-batch-blind-krr-repulsive.md:26-27 ; M35-j18-scaleup.md:54 |
| KRR bat Nadaraya-Watson | KRR < NW = 0.01304 | KRR* 0.0910 < NW 0.3186 à d=4 (ordre reproduit ; valeurs ~15x et ~24x plus hautes que 0.00619 / 0.01304) | ECART NON DOCUMENTE | spec:9 ; M35-j18-scaleup.md:54 ; J-batch-blind-krr-repulsive.md:26-28 |
| KRR meilleure qu'un MLP Adam | 6.9x meilleure (MLP 0.04238) | KRR ~29x pire que MLP (0.00932) ; M35 : MLP 3.2-9.1x meilleur | ECART DOCUMENTE | spec:9 ; J-batch-blind-krr-repulsive.md:29-32 ; M35-j18-scaleup.md:88-91 |
| Spirale 64 classes | 100.0 % (64/64) en 6.52 ms/query ; MLP 90.6 % | non testé | NON TESTE | spec:10 |

## 3. Program-Synth

Spec : `PROMPTS/Program-Synth.md` · Rapport : `docs/J-batch6-fmm-synth.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Bibliothèque d'ASTs et build | N = 2^20 ASTs x 64 points ; build 985.33 ms | 54 candidats uniques (J-20) ; 17 610 gardés après dédup (J-20b) ; pas d'index 1M | NON TESTE | spec:199 ; J-batch6-fmm-synth.md:24,37 |
| Récupération exacte sous bruit | 15 % bruit ; #777123 en 0.499 ms ; 0.9735 % chunks | non testé | NON TESTE | spec:84,345 |
| Pursuit L2 en 2 étapes | 0.1244 -> 0.00121 -> 0.000638 (195x) en 0.72 ms | non testé | NON TESTE | spec:117,346 |

Note : J-20/20b/20c valident la dédup sémantique et la synthèse à petite échelle, pas l'index de 2^20 fingerprints.

## 4. XENO-CAUSAL-RUNG3

Spec : `PROMPTS/XENO-CAUSAL-RUNG3ANMORE.md` · Rapports : `docs/J-batch6-fmm-synth.md`, `docs/M38-j21-rung4.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| XENO-MOE : mémoire noyau 1M prototypes | 3.636 % chunks ; 7.98 ms/token ; MSE 0.08966 -> 0.00608 (14.75x) | aucune mesure (pas de rapport MOE) | NON TESTE | spec:79,749 |
| XENO-VSA : cleanup 1M atomes | 16/16 exact ; 25.54 ms/hop ; 33.74 % chunks ; depth 9 -> 1 | aucune mesure (pas de rapport VSA) | NON TESTE | spec:106,760 |
| XENO-CAUSAL-RUNG3 : inférence sur 1M mondes | err 1.30e-14-3.55e-08 vs FP64 ; 2.66-14.53 % chunks ; 1.14-57.55 ms | SCM jouet : Rung-2 err max 0.0022 ; Rung-3 diff max 0.0011 ; R3c-R2 = +0.39403 +/- 0.01705 vs 0.4 ; pas d'index 1M, pas de chunks, pas de latence | NON TESTE | spec:141,768-769 ; J-batch6-fmm-synth.md:52-53 ; M38-j21-rung4.md:107 |

## 5. XENO-DP-ORACLE

Spec : `PROMPTS/XENO-DP-ORACLE.md` · Rapports : `docs/J-batch5-dp-kessler.md`, `docs/J22-scaleup.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Sampler catégoriel exact du mécanisme exponentiel | échantillon t* proportionnel à exp(eps<Q,Kt>/(2 delta u)) à N=1M | seul le mécanisme de Laplace est testé | NON TESTE | spec:130-139 ; J-batch5-dp-kessler.md:3-15 ; J22-scaleup.md:20-22 |
| Cutoff adaptatif et queue | delta_cut(eps,delta) = eps/2 + ln(N/delta) | non testé (J22 ne teste que la composition de deux Laplace) | NON TESTE | spec:137-163 ; J22-scaleup.md:45-59 |
| Latence et erreurs | 26-139 ms à N=1M ; 0 erreur | non testé | NON TESTE | spec:164-171,676-686 |
| Ouverture des chunks à petit eps | eps <= 8 => 100 % des chunks ouverts | non testé | NON TESTE | spec:171-191,744-751 |

## 6. XENO-KESSLER-ORBIT

Spec : `PROMPTS/XENO-KESSLER-ORBIT.md:5-45` · Rapports : `docs/J-batch5-dp-kessler.md`, `docs/M40-j23-orbits.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Trajectoires et build | N = 2^20 trajectoires, 10 époques, R^30 ; build 759.05 ms | non testé (J-23 : une orbite 2 corps a=1, e=0.3) | NON TESTE | spec:5-23 ; J-batch5-dp-kessler.md:18 |
| Conjonction exacte | #573526 ; miss-distance 4D 0.0109 | non testé (aucune recherche de conjonction) | NON TESTE | spec:24-36 |
| Pruning et latence | 0.125 % chunks ; 0.44 ms | non testé | NON TESTE | spec:36 |
| Densité de flux | lnZ(beta) = 1020.55 | non testé | NON TESTE | spec:36-45 |

Note : J-23 et M40 ne valident que l'intégration RK4 à deux corps (fermeture 2.29e-13 à 10 000 pas ; 1.42e-01 à e=0.99), pas le screening de conjonctions à 1M.

## 7. XENO-3BODY-CHAOS

Spec : `PROMPTS/XENO-3BODY-CHAOS.md` · Rapport : `docs/J-batch5-dp-kessler.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Rencontres et build | N = 2^20 rencontres ; build BVH 640.55 ms | non testé (J-24 : une trajectoire figure-8, 40 000 pas) | NON TESTE | spec:6-18 ; J-batch5-dp-kessler.md:31 |
| Latence et chunks | 0.56-0.88 ms ; 6.012 % chunks | non testé | NON TESTE | spec:33-59 |
| b = -0.80 | P(éjection) = 0.908 ; E[rmin] = 0.113 | non testé | NON TESTE | spec:59-89,351 |
| b = +0.95 | P = 0.838 ; E[rmin] = 0.124 | non testé | NON TESTE | spec:90-103,354 |
| b = +0.20 | P = 0.153 ; E[rmin] = 0.262 | non testé | NON TESTE | spec:103-133,353 |

Note : J-24 mesure la dérive d'énergie (5.95e-13), la dérive de moment (1.82e-14) et l'exposant de Lyapunov (0.113) : intégrateur et chaos, pas l'atlas de bassins.

## 8. XENO-HESTON-COV

Spec : `PROMPTS/XENO-HESTON-COV.md` · Rapports : `docs/J-batch9-xpv4-heston.md`, `docs/M20-heston-bias.md`, `docs/R3-heston.md`

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Bibliothèque de chemins | N = 2^20 chemins Heston ; 3 payoffs | non testé (J-25 : call européen seul) | NON TESTE | spec:9-21 ; J-batch9-xpv4-heston.md:25-32 |
| Latence par quote | 3.02 ms | non testé | NON TESTE | spec:98,460 |
| Asian Call | 7.408 ; Delta = +0.671 | non testé | NON TESTE | spec:98-110,484-490 |
| Up-and-Out Barrier Call | 3.968 ; Delta = -0.046 | non testé | NON TESTE | spec:104-110,490-500 |
| Vanilla Call | 11.532 | non testé (J-25 : call européen S0=K=100, forme fermée 8.637773 vs MC 8.669772 +/- 0.018126) | NON TESTE | spec:110,501 ; J-batch9-xpv4-heston.md:27 |
| Identité covariance des Delta | vérifiée à 3.02e-13 | non testé (aucun Delta calculé) | NON TESTE | spec:110-154,502-511 |

## Résumé

| Verdict | Nombre |
|---|---|
| CIBLE ATTEINTE | 0 |
| ECART DOCUMENTE | 2 |
| ECART NON DOCUMENTE | 5 |
| NON TESTE | 28 |
| **Total** | **35** |

Reproductions qualitatives présentes mais hors cibles numériques : KRR > NW (`M35-j18-scaleup.md:54`), contrefactuel Rung-3 (`J-batch6-fmm-synth.md:52-53`, `M38-j21-rung4.md:107`), DP de Laplace (`J22-scaleup.md:20-22`), intégration conservante à 2 et 3 corps (`J-batch5-dp-kessler.md:20-35`), pricing européen Heston (`J-batch9-xpv4-heston.md:27`), synthèse et dédup à petite échelle (`J-batch6-fmm-synth.md:20-61`).

Conclusion : sur 35 cibles de tête, aucune n'est atteinte. Les rapports livrés reproduisent des propriétés qualitatives ou des aspects différents des specs (orbite à deux corps au lieu du screening 1M, Laplace au lieu du mécanisme exponentiel, SCM jouet au lieu de l'index 1M, pricing européen au lieu des exotiques et des Greeks) ; les chiffres de tête des specs ne sont pas vérifiés par le corpus livré.
