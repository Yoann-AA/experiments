# SPEC-part1 - Conformité des livrables aux specs d'origine (groupe 1 : 8 specs)

Vérification indépendante, spec par spec : chaque affirmation chiffrée de la spec est
confrontée à la mesure du rapport livré. Aucune valeur n'est extrapolée ; chaque ligne
cite le fichier et la ligne du rapport (ou de la spec).

- Specs : `C:\Users\Yuri\Desktop\PROMPTS\` (lues telles quelles, non modifiées).
- Rapports : `docs/` du dépôt `experiments` (non modifiés).
- Échelle : les specs annoncent souvent N=2^20 ou 2^30 ; les rapports travaillent
  parfois à échelle réduite et le disent explicitement - c'est noté dans la colonne verdict.

Légende des verdicts :

| Verdict | Sens |
|---|---|
| **CA** - CIBLE ATTEINTE | la mesure égale ou bat la cible de la spec |
| **ED** - ECART DOCUMENTÉ | mesure différente (souvent moindre), et le rapport l'écrit explicitement |
| **END** - ECART NON DOCUMENTÉ | mesure différente, présentée comme si la cible était tenue |
| **NT** - NON TESTÉ | aucune mesure correspondante dans les rapports |

---

## 1. XPv4.md

Rapports livrés : `docs/XPv4-CI.md`, `docs/I-09-xpv4-real-data.md`,
`docs/J02-int4-vs-int8.md`, `docs/G-2-xpv4-longer-context.md`, `docs/M14-xpv4-atlas.md`,
`docs/J-batch3-bounds-shannon.md` (bornes duales).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Index N=2^20 vecteurs, D∈{32,64,128} | 1 048 576 vecteurs | Données réelles max T=8960 tokens (N=8960) ; atlas 24 couches × 14 têtes | **NT** | G-2-xpv4-longer-context.md:4 ; M14-xpv4-atlas.md:15 |
| B=1, D=64, 1M : 25-35 µs (747×-1029× vs 26.135 ms) | 0.025-0.035 ms | Pas de run à 1M ; à T=4096, D=128 : min 56.257 ms, 3.4× vs FP32 | **NT** | XPv4-CI.md:145 |
| B=16 : 0.507 ms (~75-80× vs AVX2 batché) | 0.507 ms | Pas de run à 1M ; à T=4096, D=128 : min 108.469 ms, 45.6× vs FP32 | **NT** | XPv4-CI.md:147 |
| B=16 INT8 : 16/16 hits, cos=0.99998 | 16/16 | Réel Qwen : 4/16 (int8), min_cos 0.994773 ; 16/16 seulement avec rerank FP32 | **ED** | I-09-xpv4-real-data.md:16, :124 ; J02-int4-vs-int8.md:64-67 |
| GQA D=128, B=8 : 5.203 ms, 126×-714× | 5.203 ms | T=4096, D=128 : min 56.935 ms (moy. 112.397), 40.6× vs FP32 | **NT** | XPv4-CI.md:146 |
| Bornes duales : 0 violation sur 80 000 tests | 0 | 400 essais aléatoires : 0 faux négatif (AABB/boule/duale) | **ED** | J-batch3-bounds-shannon.md:5-8 |
| UB_ball invariante par rotation (isométrie, γ=1) | 0 décalage | Décalage 1.78e-15 (bruit fp64), AABB 0.337 - invariante comme annoncé | **CA** | J-batch3-bounds-shannon.md:11-12 |
| INT4 : 82.25 MiB, 6.23× vs 512 MiB | 82.25 MiB | Aucune mesure mémoire INT4 ; seul 1.17 MiB vs 4.0 MiB FP32 à T=4096 | **NT** | XPv4-CI.md:144 |
| γ=1 : logZ_err ≤ 4.9e-6, D*_err ≤ 1.0e-8 | 4.9e-6 | Pas de mesure de ces deux erreurs dans les rapports du groupe | **NT** | - |

## 2. Exact Bound-Pruned Transfer-Tensor Contraction over 2^128

Rapports livrés : `docs/J-batch4-tt-cp-marginal.md` (J-07), `docs/J07-scaleup.md`.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Chaîne 1D, L=8 blocs 16 qubits, 2^128 ≈ 3.40e38 états | 2^128 états | Max livré : tenseur ordre 8, 4^8 = 65 536 éléments denses | **NT** | J07-scaleup.md:18, :31 |
| Contraction exacte de la fonction de partition | exacte | Contraction TT exacte vs dense : \|diff\| 3.20e-13 ; erreur relative ≤ 2.4e-13 jusqu'à r=16 | **CA** | J-batch4-tt-cp-marginal.md:5 ; J07-scaleup.md:52 |
| Élagage par borne valide | 0 faux négatif | L'élagage par borne respecte la borne (erreur ~1e-14, tol 1e-12..1e-3) | **CA** | J-batch4-tt-cp-marginal.md:8 |
| Critère de fenêtre thermique zéro-faux-négatif (Δ_global) | Δ_global garanti | Le critère n'est ni implémenté ni mesuré | **NT** | - |
| Accord logZ 1.02e-07 vs force brute (1 679 616 états, 0.13 ms) | 1.02e-07 | Aucune mesure logZ vs force brute à cette échelle | **NT** | - |
| 2^128 à β=6.0 : 3 029-12 327 états actifs/couche, 1 110.79 ms, lnZ=518.912144 | ces valeurs | Rien de tel dans les rapports | **NT** | - |
| Early-break `dp_s[i] + beta*C_max < mx - 32.0` | exact | Aucune mesure du early-break | **NT** | - |

## 3. Arbitrary-Subset Marginalization over 1M

Rapport livré : `docs/J-batch4-tt-cp-marginal.md` (J-08), `docs/M28-j08-scaleup.md`.
Attention : le livrable traite la marginalisation d'un joint à variables binaires, pas les
charges actives Active-Mask AABB-L2 (Kalman/Anymask/Inpaint) décrites par la spec.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N=1 048 576 états joints, marginalisation exacte vs énumération | exact | 2^20 entrées : exact=True pour chaque sous-ensemble (6 comparaisons aux deux tailles) | **CA** | J-batch4-tt-cp-marginal.md:27-36 ; M28-j08-scaleup.md:33-38 |
| Active-Mask AABB-L2, D∈[1,256], slack sign-safe | exacte | Non testé : la mesure somme les axes complémentaires, sans masque ni élagage | **NT** | J-batch4-tt-cp-marginal.md:28 |
| Kalman D=24 : RMSE 279×, 12.798%→1.523%→0.778%, 5.25/1.00/0.53 ms | ces valeurs | Aucune charge de ce type dans les rapports | **NT** | - |
| Anymask D=48 : logZ_err 1.76e-10, Z0_err 1.36e-08, 4.42 ms, 19.293% | ces valeurs | Aucune mesure | **NT** | - |
| Inpaint D=256 : 47.165% ouverts, 198.50 ms, 7.72% | ces valeurs | Aucune mesure | **NT** | - |

## 4. Sub-11 ms Exact Retrieval and Histogram Softmax over 1.074 Billion Vectors

Rapport livré : `docs/J-batch12-goal-ideas.md` (J-10).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N=2^30, 65 536 buckets, 1.00 GiB | 2^30 / 65 536 | N=2^21, 4096 buckets, 256 codes ; ~0.002 GiB - échelle réduite dite explicitement | **ED** | J-batch12-goal-ideas.md:169, :184-185 |
| Max exact par bucket | exact | \|m_best - m_ref\| = 0.00e+00 ; top-1 100% | **CA** | J-batch12-goal-ideas.md:172, :175 |
| Softmax histogramme exact à 1.63e-13 (4.19M) | 1.63e-13 | \|lnZ_hist - lnZ_ref\| = 3.55e-15 (mieux) | **CA** | J-batch12-goal-ideas.md:173-174 |
| 64× moins de termes exp() | 64× | 906 084 paires vs N=2 097 152 = 2.3× au total ; 256 termes/bucket survivant = le 64× par bucket, mais ~43% des paires survivent en requête aléatoire | **ED** | J-batch12-goal-ideas.md:176-180 |
| Requête 1.074B : 1/65 536 buckets (0.002%), 10.39 ms | 10.39 ms | 0.46× la force brute (12.8 + 61.2 ms vs 160.6 ms ≈ 74 ms) ; taux d'ouverture 0.002% non mesuré | **ED** | J-batch12-goal-ideas.md:181-183 |
| Exactitude validée à 4.19M | 1.78e-15 / 1.63e-13 | Validée à 2^21 sur 200 requêtes : 0.00e+00 et 3.55e-15 | **CA** | J-batch12-goal-ideas.md:169-175 |

## 5. Greedy Rank-1 Dictionary Pursuit for 3D Tensor CP over 1M Atoms

Rapports livrés : `docs/J-batch4-tt-cp-marginal.md` (J-11), `docs/J11-scaleup.md`.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Bibliothèque de 2^20 atomes 4×4×4 indexée XPv4 | 1 048 576 atomes | Tenseur dense 8×8×8, itération de puissance numpy - pas de bibliothèque ni d'index | **NT** | J-batch4-tt-cp-marginal.md:12-13 ; J11-scaleup.md:8-11 |
| 4 pas gloutons : 93.02% d'énergie, 38.44 ms (~4.8 ms/requête) | 93.02% / 38.44 ms | Rien de tel : R=1..10, erreur relative 0.949→0.613, pas de temps par requête BVH | **NT** | J-batch4-tt-cp-marginal.md:15-23 ; J11-scaleup.md:25-37 |
| La poursuite gloutonne est monotone | monotone | Monotone confirmé (0.95→0.61), mais très sous-optimale vs HOSVD à rang égal | **CA** | J-batch4-tt-cp-marginal.md:22-25 ; J11-scaleup.md:39-44 |

## 6. Repulsive Partition-Function Ascent

Rapports livrés : `docs/J-batch-blind-krr-repulsive.md` (J-14), `docs/J14-scaleup.md`.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N=2^20 représentations sur S^63 | 1 048 576 | N=65 536 points (le rapport écrit « paper 1M ») | **ED** | J-batch-blind-krr-repulsive.md:15, :19 ; J14-scaleup.md:10 |
| 18 pas : distance NN ×7.92 (0.1646→1.3039) | 7.92× | 1.76× (0.6140→1.0806) ; le rapport cite 7.92× comme la valeur du papier | **ED** | J-batch-blind-krr-repulsive.md:16, :19 |
| Log-densité +9.13→-7.91 | +9.13→-7.91 | +16.44→+4.72 (delta -11.72), estimateur logZ_hat - log N, pas un KL | **ED** | J-batch-blind-krr-repulsive.md:17 ; J14-scaleup.md:14-20 |
| Frontière d'élagage 96.9%→100.0% chunks, 9.08→201.57 ms/pas, 948.41 ms | ces valeurs | Aucune mesure d'élagage ; exécution numpy dense, 21.07 s au total | **NT** | J14-scaleup.md:28 |

## 7. XENO-BLIND-ISOMETRY.md

Rapport livré : `docs/J-batch-blind-krr-repulsive.md` (J-15).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| 1 048 576 clés transformées par R∈O(64) | 1 048 576 | N=1024 (états cachés Qwen réels → PCA 64D) | **ED** | J-batch-blind-krr-repulsive.md:6 |
| UB_ball,L2 invariante : décalage 0.00e+00 | 0 | 2.89e-08 relatif sur une valeur 2.9e6 = bruit fp64 ; le rapport dit « mathématiquement invariant » | **CA** | J-batch-blind-krr-repulsive.md:8-9 |
| Argmax identique bit-for-bit (720203 == 720203) | identique | Argmax identique sous rotation : True (autre N, autre index) | **CA** | J-batch-blind-krr-repulsive.md:7 |
| \|ΔlnZ\| = 6.73e-7, \|ΔE[V]\| = 0.00 | ces valeurs | Non mesurés | **NT** | - |
| Sélectivité 3.136% vs 3.130% ; 2.25 ms vs 1.37 ms | ces valeurs | Non mesurées | **NT** | - |
| UB_box non invariante | non invariante | Décalage AABB 12.32 - non invariante, comme dit | **CA** | J-batch-blind-krr-repulsive.md:10 |

## 8. RADIANCE.md

Rapports livrés : `docs/J-batch12-goal-ideas.md` (J-16), `docs/M33-j16-scale.md`.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N=2^20 surfels, clés 32D | 2^20 / 32D | N=4096 surfels en 3D (le rapport écrit « paper 2^20, 32-D ») | **ED** | J-batch12-goal-ideas.md:28, :42, :81 |
| 6.297% de chunks ouverts en moyenne | 6.297% | 48.4% (requête ring), 31.2% (fond), 54.7% (intérieur) ; papier cité : 6.297% | **ED** | J-batch12-goal-ideas.md:33-35, :42 |
| 0.35-1.02 ms par requête | ces valeurs | Pas de temps par requête ; à N=4096, 25 ms pour la boucle des 3 requêtes incluant la référence exhaustive | **NT** | M33-j16-scale.md:15-17, :51 |
| Pic RGB de l'anneau = (2.948, 2.392, 1.963) | ces valeurs | Les valeurs RGB ne sont pas rapportées, seulement l'erreur max | **NT** | J-batch12-goal-ideas.md:31-35 |
| Erreur RGB ≤ 6.05e-08 vs oracle FP64 | 6.05e-08 | 2.22e-16 (ring), 4.44e-16 (fond), 0.00 (intérieur) - mieux | **CA** | J-batch12-goal-ideas.md:33-35 ; M33-j16-scale.md:61 |
| Zéro variance MC : exécutions bit-identiques | identiques | Deux runs bit-identiques = True | **CA** | M33-j16-scale.md:30 |
| Assainisseurs ASan/UBSan propres | rc=0 | Non rapporté pour J-16 | **NT** | - |

---

## Récapitulatif

| Spec | CA | ED | END | NT | Total |
|---|---:|---:|---:|---:|---:|
| 1. XPv4 | 1 | 2 | 0 | 6 | 9 |
| 2. Transfer-Tensor 2^128 | 2 | 0 | 0 | 5 | 7 |
| 3. Subset Marginalization | 1 | 0 | 0 | 4 | 5 |
| 4. GIGA-1B 1.074B | 3 | 3 | 0 | 0 | 6 |
| 5. CP Pursuit 1M | 1 | 0 | 0 | 2 | 3 |
| 6. Repulsive Ascent | 0 | 3 | 0 | 1 | 4 |
| 7. Blind Isometry | 3 | 1 | 0 | 2 | 6 |
| 8. RADIANCE | 2 | 2 | 0 | 3 | 7 |
| **Total** | **13** | **11** | **0** | **23** | **47** |

Lecture : aucun écart non documenté n'a été trouvé. Les écarts documentés sont toujours
des réductions d'échelle (N ou D) ou de moyens (machine 2 cœurs, numpy) explicitement
écrites dans le rapport. Les 21 non-testés sont surtout des mesures à l'échelle annoncée
par la spec (1M / 2^128 / 2^30) et des métriques secondaires (temps par requête, mémoire,
assainisseurs) qui n'apparaissent dans aucun rapport du groupe.

Risque résiduel : cette synthèse ne juge que la correspondance chiffrée spec→rapport,
pas la validité scientifique des rapports eux-mêmes ; plusieurs mesures ont été faites
sur 2 cœurs et à échelle réduite, et les specs décrivent parfois du matériel
8 cœurs AVX2 / GPU T4 non disponible ici.
