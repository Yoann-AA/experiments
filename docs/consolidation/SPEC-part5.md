# Spec → livré, part 5

**Date :** 2026-12-15 · **Périmètre :** 7 specs de `C:\Users\Yuri\Desktop\PROMPTS` (4 papers + 3 fichiers méta).
Mapping utilisé : `tools/spec_crosscheck.py` MAP (lignes 49-55), plus grep des rapports sous `docs/`.

**Verdicts :** `CIBLE ATTEINTE` (égal ou meilleur) · `ECART DOCUMENTE` (écart signalé par le rapport) ·
`ECART NON DOCUMENTE` (écart non signalé, présenté comme tenu) · `NON TESTE` (aucune mesure) ·
`META` (fichier méta, pas une spec) · `NON LIVRE` (aucun paper livré).
Convention de preuve : `spec:NN` = ligne NN du fichier de spec ; `fichier:NN` = ligne d'un rapport de `docs/`.

---

## 1. XENO-RICCI-DIMENSION.md

**Livré :** J-13 / R-1 / M-19 via `science/r1_lid.py` (`spec_crosscheck.py:49`). La mesure livrée est
un LID Levina-Bickel par couche sur les états cachés de Qwen2.5-0.5B (`R1-lid.md:3`), pas
l'estimateur à double échelle de partitions gaussiennes de la spec.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve |
|---|---|---|---|---|
| Estimateur | partitions gaussiennes dual-échelle via XPv4 (σ1=0.08, σ2=0.13) | Levina-Bickel MLE (aucune fonction de partition) | **ECART NON DOCUMENTE** (substitution non signalée, J-13 marqué TRUE sans caveat) | spec:12-14 ; R1-lid.md:3 ; M19-lid-2models.md:4 |
| Échelle et récupération de d | N=1 048 576 points, 4 sous-variétés d∈{2,4,6,8}⊂R^64, d̂={1.99, 3.97, 5.97, 7.62} | 1921 tokens Qwen 896D, LID par couche 809.33 (L3) → 2.46 (L24), médiane 5.88 | **NON TESTE** | spec:14,41-48 ; J-batch10-partial-completion.md:22-24 |
| Latence | 6.48–7.36 ms par requête | aucune latence mesurée | **NON TESTE** | spec:14,45-48 |
| Pruning | 20.96 %–25.00 % de chunks ouverts | aucune métrique de chunks (pas de BVH) | **NON TESTE** | spec:45-48 |
| Détection OOD | ln Z(s1) = -173.81, 3.01 ms | aucune mesure OOD | **NON TESTE** | spec:49 |
| Mémoire sûre | `-fsanitize=address,undefined` clean | code Python, pas de sanitizer | **NON TESTE** | spec:14 |
| Limite de sparsité | test stress : d̂ = 11.455 quand δ_nn ≫ σ1 | aucun test stress | **NON TESTE** | spec:53 |

*Livré à la place :* un LID réel par couche (médiane 5.88, min 2.46 L24, max 809.33 L3), reproduit
sur un 2e modèle (`M19-lid-2models.md:28`), mais sans le dispositif synthétique 1M ni l'OOD de la spec.

## 2. XENO-SCHRÖDINGER-FLOW.md

**Livré :** J-12 / R-4 via `science/r4_flow_matching.py` (`spec_crosscheck.py:50`) : flow matching
conditionnel 2D two-moons, MLP 2→128→128→2, 2000 pas (`R4-flow-matching.md:3-4`).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve |
|---|---|---|---|---|
| Score de Tweedie exact | débruiteur empirique exact sur N=2^20=1 048 576 vecteurs, D=64, KD-Quickselect | jouet 2D, MLP entraîné, aucun débruiteur exact | **NON TESTE** | spec:16,23 ; R4-flow-matching.md:3-4 |
| Latence / pruning | 0.18–4.26 ms par pas ; 0.061 %–1.68 % de chunks (6.5 %–8.2 % avec bruit transverse) | aucune latence, aucun chunk | **NON TESTE** | spec:16 |
| Exactitude vs oracle | accord 10^-8–10^-16 vs brute-force FP64 | aucune comparaison à un oracle | **NON TESTE** | spec:16,77 |
| Trajectoire 18 pas EDM-Heun | N_eff : 889 622.88 → 340 384.10 → 1 579.67 → 341.40 → 111.21 | aucun N_eff | **NON TESTE** | spec:16,78-79 |
| Transition de mémorisation | N_eff 2 667.91 (σ=0.250) → 7.83 (σ=0.025) | aucun N_eff | **NON TESTE** | spec:83-89 |
| Sensibilité au bruit transverse | table σ / N_eff / O2_ch / erreurs logZ et D* | aucune expérience de ce type | **NON TESTE** | spec:95-103 |
| Transport bruit → cible (tâche de fond) | ODE de diffusion (spec:16) | energy distance 0.0058 vs 0.2360 (97.5 % plus proche), convergence ~50 pas Euler | **ECART DOCUMENTE** (« seed, not the full Schrödinger bridge ») | J-batch10-partial-completion.md:7-18 ; R4-flow-matching.md:8-16 |

## 3. XENO-MPPI.md

**Livré :** R-2 / J-19 / M-36 via `science/r2_mppi_cartpole.py` (numpy, CartPole en ligne,
`R2-mppi.md:3`). `M36-mppi-seeds.md` ne contient aucune mesure (session arrêtée, `M36-mppi-seeds.md:15`).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve |
|---|---|---|---|---|
| Bibliothèque de rollouts | N=2^20=1 048 576 trajectoires RK4 pré-intégrées + BVH | K=400 rollouts en ligne (numpy), pas de bibliothèque | **NON TESTE** | spec:6-18 ; R2-mppi.md:3 |
| Fréquence / latence | 333–6 186 Hz ; 2.999 ms/pas (large) ; 0.162–0.598 ms/pas (β=180) | aucune latence rapportée (reward seulement) | **NON TESTE** | spec:163,1448-1460 |
| Pruning | 3.454 % / 0.646 % / 3.156 % de chunks ouverts | aucune métrique de chunks | **NON TESTE** | spec:1448-1460 |
| Construction de l'index | 1 748.38 ms pour 1M rollouts + bornes BVH | aucun temps de construction | **NON TESTE** | spec:1461 |
| Stabilisation en boucle fermée | pendule stabilisé (spec:163) | swing-up partiel : 45.1 deg de l'upright, « not stabilized upright » ; T4 10 graines : moyennes négatives | **ECART DOCUMENTE** | R2-mppi.md:9,15 ; J-T4-gpu-results.md:43-50 |
| Enveloppe dimensionnelle | d ≤ 6–8 (index dense) | aucun balayage en dimension | **NON TESTE** | spec:1479-1522 |

*Contexte :* les chiffres K=100/400/800 (0.991 / 0.706 / 0.997, `J-batch10-partial-completion.md:52-54`)
sont non monotones ; 12 graines CI : +0.026 / +0.225 / +0.220 ± ~0.7 (`M36-mppi-12seeds.md:12-14`).

## 4. XENOTRUEPAPER.md

**Livré :** `PAPER1-DRAFT.md` + I-02, I-03, I-04, I-06, G1, G2-G4, E8 (`spec_crosscheck.py:52`).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve |
|---|---|---|---|---|
| Réduction associative | 1T == 8T bit-identique | affirmé dans le draft en citant la roadmap ; aucune mesure dans `docs/` | **NON TESTE** | spec:13,61 ; PAPER1-DRAFT.md:35-37 |
| Immunité Kulisch | erreur 0.000e+00 sur [+1e18, 3.141593, -1e18] | float32 et float64 somment à 0 ; le bucket redonne bf16(pi) = 3.140625 exactement | **CIBLE ATTEINTE** | spec:13,63 ; PAPER1-DRAFT.md:68-71 |
| Freivalds exact | F_{2^61-1}, honnête 1/1, triche 1 bit attrapée 1/1 | décrit comme mécanisme de vérification, aucun compte mesuré | **NON TESTE** | spec:64 ; PAPER1-DRAFT.md:82-87 |
| Ratio v6 tANS | 65.98 %–66.22 % | 0.6622 (gaussien N(0,1)) ; 0.6664 sur Qwen2.5-0.5B | **CIBLE ATTEINTE** | spec:14,132 ; E8-ratio-invariance.md:98 ; I-02-safetensors-result.md:12 |
| Débit v6 | 5.93–6.86 GiB/s | décompression XENO 0.40–0.48 GB/s | **ECART DOCUMENTE** (mesure documentée compute-bound ; la valeur de la spec n'est pas citée) | spec:14,132 ; I-06-l3-vs-dram-result.md:28-36 |
| Top7-3Bit | 71.94 % | prototype 1.375 B/poids (68.75 %), « prototype (e19), not the final v7 codec » | **ECART DOCUMENTE** | spec:85,134 ; PAPER1-DRAFT.md:101,234-235 ; I-06-l3-vs-dram-result.md:9 |
| Ratio v7 | 75.02 %–75.11 % | aucun ratio v7 mesuré ; seule une borne de format ≤ 0.7513 | **NON TESTE** | spec:133 ; E8-ratio-invariance.md:127 |
| Décodage DRAM | 19.32–23.88 GB/s | 0.40–0.48 GB/s | **ECART DOCUMENTE** (même mesure que le débit v6) | spec:14,133 ; I-06-l3-vs-dram-result.md:28-36 |
| Bypass RFO | 1.72× (`vmovntdq`) | mécanisme non mesuré dans `docs/` | **NON TESTE** | spec:97 |
| φ32 | exhaustif sur 2^32 motifs, 0 erreur, 2.06 s | affirmé dans le draft via TOP10-DEEP-ANALYSIS.md §17 (fichier absent du repo), aucun chiffre | **NON TESTE** | spec:107 ; PAPER1-DRAFT.md:94-95 |
| RoPE 0-ULP | 38.5 %–48.0 % → 60.3 %–73.1 % | seule mesure RoPE : phasor == rotation cos/sin, diff max 4.44e-16 | **NON TESTE** | spec:113 ; J-batch7-spear-invariants.md:44 |
| Unified-4K | 64.90 % | non mesuré dans `docs/` | **NON TESTE** | spec:95 |
| Gain mémoire | 1.05×–1.27× vs Raw 4-acc FMA | non reproduit : GEMV compressé ~2.9× plus lent | **ECART DOCUMENTE** | spec:142 ; PAPER1-DRAFT.md:176-210 ; I-06-l3-vs-dram-result.md:18-19,38-44 |
| Couverture Top-7 | 97.87 % | 97.89 % mesuré | **CIBLE ATTEINTE** | spec:55,72 ; PAPER1-DRAFT.md:73-74 |
| Entropie H(E) | 2.546 bits | H16 = 2.5443 bits (dérivation) | **CIBLE ATTEINTE** | spec:72 ; E8-ratio-invariance.md:83-86 |

## 5. MIRACULUS.txt

**META** : rapport de résultats « mission accomplished » (4 miracles + tableau), pas une spec.
`spec_crosscheck.py:54` ne lui associe ni script, ni rapport, ni entrée feed ; aucun document de
`docs/` ne mentionne UNIVERSE-320Q, YOTTABYTE, SU4-MITM ou TRILLION-TWEEDIE.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve |
|---|---|---|---|---|
| Nature du fichier | rapport de 4 miracles, pas une spec | aucun paper livré dans ce repo | **META** | MIRACULUS.txt:1-14 ; spec_crosscheck.py:54 |
| XENO-UNIVERSE-320Q | 2^320 états, ~604 MiB, lnZ/S/Ω, erreurs oracle | aucun rapport | **NON LIVRE** | MIRACULUS.txt:16-29 |
| XENO-YOTTABYTE-80Q-K4 | 2^80 états, K4 treewidth 3, ~463 MiB | aucun rapport | **NON LIVRE** | MIRACULUS.txt:33-46 |
| XENO-TRILLION-TWEEDIE-40 | 2^40 modes Minkowski, débruiteur exact | aucun rapport (J-33 « XENO-TRILLION-40Q » est un verre de spin 24 qubits, autre moteur) | **NON LIVRE** | MIRACULUS.txt:50-64 ; J-batch11-retrieval-spinglass.md:23-37 |
| XENO-SU4-MITM-40 | 2^40 circuits SU(4), Dinkelbach T-gates | aucun rapport | **NON LIVRE** | MIRACULUS.txt:68-77 |
| Tableau récapitulatif | RAM réelle, facteurs, latences, ASAN | aucun rapport | **NON LIVRE** | MIRACULUS.txt:90-97 |

## 6. BEYONDSOTA.txt

**META** : prompt « carte blanche » (idée/consigne), pas une spec : moteur CPU faisant Shor à
3000 qubits logiques, puis focus Bitcoin/secp256k1. Aucun document du repo ne traite Shor,
secp256k1 ou bitcoin (grep sur `experiments/` : 0 résultat).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve |
|---|---|---|---|---|
| Nature du fichier | consigne/idea, pas de claims mesurables | aucun paper livré | **META** | BEYONDSOTA.txt:1-6 |
| Moteur Shor 3000 qubits logiques (CPU) | puis secp256k1 256-bit | aucun rapport | **NON LIVRE** | BEYONDSOTA.txt:6,9,12,15 |

## 7. BASEFORRESEARCHPROMPT.md

**META** : template de prompt (« base toi de ces papers stp ») suivi d'une monographie
XENO-PHOTON collée (v8/v9) puis « carte blanche ». Ce n'est pas la spec d'un paper unique et il
n'y a pas de liste de claims à vérifier ; `spec_crosscheck.py:53` ne lui associe rien.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve |
|---|---|---|---|---|
| Nature du fichier | prompt de base + monographie de contexte | aucun paper livré sous ce nom | **META** | BASEFORRESEARCHPROMPT.md:1-2 ; spec_crosscheck.py:53 |

---

## Synthèse

| Verdict | Nombre |
|---|---:|
| CIBLE ATTEINTE | 4 |
| ECART DOCUMENTE | 6 |
| ECART NON DOCUMENTE | 1 |
| NON TESTE | 24 |
| META | 3 |
| NON LIVRE | 6 |
| **Total (lignes de verdict)** | **44** |

- Les 4 papers (Ricci, Schrödinger, MPPI, XENOTRUEPAPER) sont livrés, mais les 3 premiers à une
  échelle ou avec une méthode très inférieures à leur spec : l'essentiel est **NON TESTE**.
- Le seul **ECART NON DOCUMENTE** est la substitution d'estimateur du paper Ricci (Levina-Bickel au
  lieu des partitions gaussiennes dual-échelle), présentée comme TRUE sans caveat.
- Le paper compression (XENOTRUEPAPER) est le seul recouvrement substantiel : ratio et entropie
  atteints, exactitude Kulisch atteinte ; les débits de décodage et le gain mémoire sont des écarts
  documentés ; 1T==8T, Freivalds, φ32, v7, RFO et RoPE restent non testés dans les rapports livrés.
- Les 3 fichiers méta ne correspondent à aucun paper livré dans ce repo.
