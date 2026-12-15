# Consolidation SPEC · partie 4

Vérification des 8 spécifications de ce groupe contre les rapports livrés.
Sources : specs dans `C:\Users\Yuri\Desktop\PROMPTS\` ; rapports dans `experiments\docs\`.
Date : 2026-12-15. Aucun rapport ni spec modifié ; `docs/feed.json` non touché.

Verdicts utilisés :
- **CIBLE ATTEINTE** : la mesure est égale ou meilleure que la spec.
- **ÉCART DOCUMENTÉ** : la mesure est différente ou moins bonne, et le rapport le dit.
- **ÉCART NON DOCUMENTÉ** : la mesure est différente ou moins bonne, mais le rapport la présente comme atteinte.
- **NON TESTÉ** : aucune mesure correspondante ; l'élément manquant est nommé entre parenthèses.

---

## 1. Spectral Heat-Kernel Forensics (XENO-AML-GRAPH, J-34)

Spec : `Spectral Heat-Kernel Forensics for Detec.md` · Rapports : `J-batch12-goal-ideas.md` (§J-34), `J34-real-graphs.md`.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Indexation de 2^20 signatures NetLSD 64D | N = 1 048 576 | M = 4 000 graphes de 40 nœuds | ÉCART DOCUMENTÉ | spec:23-35,318 ; J-batch12:5,80 |
| Séparation de densité σ=0.10 : hub lnZ=12.80, N_eff=627 883.1 ; anneaux lnZ=2.30, N_eff=10.0 | ces valeurs | N_eff hub 1.0 / anneau 1.0 à σ=0.10 ; ratio max 98.7 (σ=1.0) vs ~6e4 | ÉCART DOCUMENTÉ | spec:59-92,325-326 ; J-batch12:9-15,21-22 |
| Isolation exacte des anneaux injectés (dont #1048572) | 10 anneaux, précision 1.0 | 8 anneaux ; top-8 précision 0.52 ; graphes réels 0.00 / 0.16 | ÉCART DOCUMENTÉ | spec:318,326,334 ; J-batch12:5,19-20 ; J34-real-graphs:23-24 |
| Requête KDE O2 = 9.55 ms ; NN O1 = 0.09 ms | 9.55 / 0.09 ms | aucun temps mesuré | NON TESTÉ (temps) | spec:92,324,334 |
| Build BVH = 1 076.69 ms | 1 076.69 ms | aucun temps mesuré | NON TESTÉ (build) | spec:230 |
| ASAN/UBSAN rc=0 | 0 | non rapporté | NON TESTÉ (sanitizers) | spec:318 |
| Mécanisme : anneaux séparés du fond | séparation | ring-bg 22.44 vs bg-bg 0.27 | CIBLE ATTEINTE | spec:47-59 ; J-batch12:17-18 |

Note : le rapport confirme une incohérence interne de la spec, N_eff ≠ e^{lnZ} pour le hub (`J-batch12:23-24`).

---

## 2. XENO-KNOT-B3 (J-35)

Spec : `XENO-KNOT-B3.md` · Rapports : `J-batch3-bounds-shannon.md` (§J-35), `J35-scaleup.md`.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Indexation de 2^20 tressages B3 | N = 1 048 576 | 2 000 tressages L=8 + 8 000 mots de stress (L≤1000) | ÉCART DOCUMENTÉ | spec:39-70 ; J-batch3:36 ; J35-scaleup:88 |
| Build de l'index | 669.28 ms | aucun temps d'index mesuré | NON TESTÉ (build) | spec:70 |
| Fidélité T-gate 0.998986 à BraidLen=24 | 0.998986 | recherche aléatoire : L=24 → 0.988857 ; « needs its dedicated compiler » | ÉCART DOCUMENTÉ | spec:100-103 ; J-batch3:37-38 ; J35-scaleup:21 |
| Dinkelbach : compression 6x (24→4, Fid 0.945503) | 6x | aucune mesure Dinkelbach | NON TESTÉ (compression) | spec:103 |
| Traces de puissances m=1..10 invariantes de conjugaison | exact | max\|Tr(U^m)−Tr(V^m)\| = 4.58e-16 ; m≤10 vérifié | CIBLE ATTEINTE | spec:103-128 ; J-batch3:35 ; J35-scaleup:33,83-90 |
| Temps des traces | 0.39 ms | aucun temps mesuré | NON TESTÉ (temps) | spec:121 |

---

## 3. XENO-HEAR-THE-DRUM (J-36)

Spec : `XENO-HEAR-THE-DRUM.md` · Rapports : `J-36-result.md`, `M46-j36-gauges.md`.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| Bibliothèque 2^20 disques étoilés, 32 valeurs propres | 1 048 576 / 32 | 128 entrées (8 formes × 16 rotations) / 10 valeurs propres | ÉCART DOCUMENTÉ | spec:23-62 ; J-36-result:12-13 ; M46:187-189 |
| Build 738.58 ms ; requête 1.89 ms ; 13.098% chunks ; N_eff=1701.1 | ces valeurs | aucune de ces grandeurs mesurée | NON TESTÉ (temps, chunks, N_eff) | spec:62,79-88 ; J-36-result:112-113 |
| Rotation φ : (a2,b2)→2φ, (a3,b3)→3φ, spectre invariant | zéro changement de valeur propre | max_φ \|l(φ)−l(0)\|/l(0) = 1.2387% (< 2% : PASS) | CIBLE ATTEINTE | spec:89-130 ; J-36-result:30,75-76 |
| Moyennage O(2) non contraint : les amplitudes s'annulent | annulation | amplitude (a2,b2) 0.00000 vs vraie 0.06488 | CIBLE ATTEINTE | spec:130-137 ; J-36-result:37-43,55-59 |
| Amplitudes −0.0891 (O(2)) vs −0.1311 (jauge) | ces valeurs | non mesurées (la grandeur moyennée n'est pas identifiée) | NON TESTÉ (valeurs) | spec:130-137 ; J-36-result:82-84,116 |
| Jauge canonique (b2=0, a2≥0) : récupération des coefficients | récupération | partielle : a2 = 0.04696 (72%) ; a3/b3 annulés ; masse d'orbite 0.112 | ÉCART DOCUMENTÉ | spec:137-154 ; J-36-result:60-68 ; M46:155-174 |

---

## 4. Invariants Numériques / VRAM (J-37)

Spec : `# Invariants Numériques, Réduction Drast.txt` (citée par section) · Rapports : `J-batch7-spear-invariants.md` (§J-37), `J-T4-gpu-results.md` (§J-37).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| MLA : absorption matricielle exacte (L_inf = 0) | 0 | 8.88e-16 (résidu d'arrondi fp) | CIBLE ATTEINTE | spec §3.1 ; J-batch7:38 |
| MLA : réduction VRAM | 16x | non mesurée (seule l'identité est vérifiée) | NON TESTÉ (ratio VRAM) | spec Résumé,§3.1 ; J-batch7:38 |
| CE chunked = CE full (L_inf 1.78e-15), >90% VRAM | 1.78e-15 / >90% | 0.00e+00 ; logits 1 024 000 → 256 000 (4x à N=512, 32x à N=4096) | CIBLE ATTEINTE | spec §3.2 ; J-batch7:39-40 |
| INT4 KV : \|Δ\|∞ ≤ S/2, bande passante /8 | S/2 ; 8x | 0.2114 ≤ 0.2191 ; 8x (ratio 32/4 bits) | CIBLE ATTEINTE | spec §3.3 ; J-batch7:41 |
| Min-P : masque identique au tri | L_inf 0 | identique, 16/10000 gardés | CIBLE ATTEINTE | spec §4.3 ; J-batch7:43 |
| RoPE : L_inf | 4.77e-7 | 4.44e-16 | CIBLE ATTEINTE | spec §6 ; J-batch7:44 |
| Scan parallèle : L_inf | 2.24e-5 | 1.91e-12 | CIBLE ATTEINTE | spec §4.2 ; J-batch7:42 |
| Scan GPU | 452.61x | 2500.03x (Tesla T4) | CIBLE ATTEINTE | spec §4.2,§6 ; J-T4:8,29 |
| Tree-Attention | 17.68x | 25.90x (T4) | CIBLE ATTEINTE | spec §4.1,§6 ; J-T4:10,31 |
| Min-P | 3.39x | 10.27x (T4) | CIBLE ATTEINTE | spec §4.3,§6 ; J-T4:9,30 |
| RMSNorm Triton | 5.39x | 2.07x (T4, noyau non réglé) | ÉCART DOCUMENTÉ | spec §5,§6 ; J-T4:11,32 |
| 11 autres lignes GPU (top-2 13.36x, KV 8.74x, RoPE 3.49x, horizon 3.12x, GELU 2.82x, grammar 2.60x, ragged 1.58x, SwiGLU 1.42x, MLA 1.08x, sinks 1.09x, MXFP4 1.00x) | ces valeurs | non mesurées (machine CPU seulement) | NON TESTÉ (GPU) | spec §6 ; J-batch7:47-49 |
| Amdahl global | 1.85x | S_global = 1.8550 (chiffres du papier) ; 1.8212 avec les vitesses mesurées | CIBLE ATTEINTE | spec §6 ; J-batch7:45 ; J-T4:12,33 |

---

## 5. XENO-SYNAPSE-LORA (J-39)

Spec : `XENO-SYNAPSE-LORA.md` · Rapports : `J-batch8-synapse-lora.md`, `M47-j39-ranks.md` (et `J-batch2-rff-synapse.md` pour le premier essai).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N = 2^20 adaptateurs indexés | 1 048 576 | N = 2^16 | ÉCART DOCUMENTÉ | spec:7 ; J-batch8:23 ; M47:22 |
| Synthèse 1.45–1.93 ms, 7.24% chunks | ces valeurs | 20–60 ms CPU numpy, non comparable | NON TESTÉ (latence, chunks) | spec:7 ; J-batch8:23-24 |
| Test MSE 0.0442 vs SGD 0.8643 → 19.6x | 19.6x | plein rang 1.2x (0.1169 vs 0.1362) ; manifold 8D 9.7x (0.0134 vs 0.1305) ; 12.1x à 8D/20 seeds, 1.1x à 64D | ÉCART DOCUMENTÉ | spec:7 ; J-batch8:10-18 ; M47:81,85,155 |
| ASAN/UBSAN clean | propre | non testé | NON TESTÉ (sanitizers) | spec:7 |

---

## 6. Exact Continuous-Query Retrieval 100M (J-09)

Spec : `Exact Continuous-Query Retrieval over 100M.md` · Rapport : `J-batch11-retrieval-spinglass.md` (§J-09).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N = 100 663 296 vecteurs 64 bits | 100.66M | N = 4M | ÉCART DOCUMENTÉ | spec:19-26 ; J-batch11:9 |
| argmax exact (O1) | exact | True, données clustered et uniformes | CIBLE ATTEINTE | spec:148-155 ; J-batch11:13-14,16 |
| Chunks ouverts : 3.108% (O1) / 5.598% (O2) | 3.108 / 5.598% | 21.70 / 27.64% (argmax) ; 32.05 / 61.84% (Gibbs) | ÉCART DOCUMENTÉ | spec:171-185 ; J-batch11:13-14,17-18 |
| Temps total 41.61 ms (8 cœurs) | 41.61 ms | aucun temps mesuré | NON TESTÉ (temps) | spec:185 |
| Empreinte 768 MiB | 768 MiB | aucune mesure mémoire | NON TESTÉ (mémoire) | spec:8,185 |
| m_err = 0.00 ; logZ_err = 1.42e-14 | 0 / 1.42e-14 | argmax exact (deux jeux) ; logZ err 0.0 (borne 1.4e-16) | CIBLE ATTEINTE | spec:185 ; J-batch11:13-14,16 |
| Tri MSD en chunks indispensable à l'élagage | (étape clé) | sans tri : 100% ouverts | CIBLE ATTEINTE | spec:26,185 ; J-batch11:20-21 |

---

## 7. XENO-FMM-64D (J-06)

Spec : `XENO-FMM-64D.md` · Rapport : `J-batch6-fmm-synth.md` (§J-06).

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N = 2^20 oscillateurs en R^32, build 732.47 ms | 1 048 576 / 732.47 ms | N = 1 500, K = 50 clusters, D = 2/8/64 | ÉCART DOCUMENTÉ | spec:12,26,37 ; J-batch6:5,9-11 |
| Requête locale 8.74–9.58 ms | ces valeurs | aucun temps mesuré | NON TESTÉ (latence) | spec:12,41-42 |
| r = 0.9999, phase 0.750 rad ; r = 0.0000 | ces valeurs | non mesurées | NON TESTÉ (r, phase) | spec:12,41-42,50 |
| Gain de pruning en D ∈ [10,64], pas d'explosion 2^D | gain | 5.6x à D=2 ; 1.0x à D=8 ; 1.0x à D=64 (verdict « FALSE in high D ») | ÉCART DOCUMENTÉ | spec:10-12,44 ; J-batch6:3,9-18 |
| Normalisation certifiée exacte e^−28 | exacte | erreur relative 3.59e-2 / 1.13e-2 / 1.14e-2 (monopôle) ; certification non reproduite | ÉCART DOCUMENTÉ | spec:29,44 ; J-batch6:9-13 |

---

## 8. XENO-SHANNON-RD (J-05)

Spec : `XENO-SHANNON-RD.md` · Rapports : `J-batch3-bounds-shannon.md` (§J-05), `J05-scaleup.md`.

| SPEC CLAIM | CIBLE spec | MESURE rapport | VERDICT | preuve file:line |
|---|---|---|---|---|
| N = 2^20 codewords unit-norm en R^32, passe unique | 1 048 576 × 32D | source gaussienne 1-D, N = 400 000 échantillons, quantifieur scalaire Lloyd-Max | NON TESTÉ (codebook 32D) | spec:51-68 ; J-batch3:19 ; J05-scaleup:52-56 |
| D(β) et R(β) exacts : 1.33e-15 / 3.55e-15 | 1.33e-15 / 3.55e-15 | aucune erreur vs référence ; seule la courbe RD empirique est comparée à la borne de Shannon | NON TESTÉ (exactitude pointwise) | spec:69-141 ; J-batch3:28-31 ; J05-scaleup:88-89 |
| Distorsion monotone 0.30945 → 0.05117 sur β∈[2,300] | ces valeurs | non mesuré | NON TESTÉ (plage β) | spec:142-171 |
| 4.62 ms, 63.61% chunks, N_eff = 892 | ces valeurs | non mesuré | NON TESTÉ (temps, chunks, N_eff) | spec:162-171 |
| Caveats : R(β)=Shannon en espérance ; ~100% chunks à bas β | (analyse) | non traité | NON TESTÉ (caveats) | spec:171-201 |

Note : le rapport conclut « TRUE » pour une autre affirmation (aucun point sous la borne de Shannon, écart +0.845 bit), pas pour l'exactitude pointwise de la spec.

---

## Synthèse globale

| spec | CIBLE ATTEINTE | ÉCART DOCUMENTÉ | ÉCART NON DOCUMENTÉ | NON TESTÉ | total |
|---|---:|---:|---:|---:|---:|
| 1. Spectral Heat-Kernel (J-34) | 1 | 3 | 0 | 3 | 7 |
| 2. XENO-KNOT-B3 (J-35) | 1 | 2 | 0 | 3 | 6 |
| 3. XENO-HEAR-THE-DRUM (J-36) | 2 | 2 | 0 | 2 | 6 |
| 4. Invariants Numériques (J-37) | 10 | 1 | 0 | 2 | 13 |
| 5. XENO-SYNAPSE-LORA (J-39) | 0 | 2 | 0 | 2 | 4 |
| 6. Exact Continuous-Query 100M (J-09) | 3 | 2 | 0 | 2 | 7 |
| 7. XENO-FMM-64D (J-06) | 0 | 3 | 0 | 2 | 5 |
| 8. XENO-SHANNON-RD (J-05) | 0 | 0 | 0 | 5 | 5 |
| **Total (53 claims)** | **17** | **15** | **0** | **21** | **53** |

Constats transverses :
- Aucun écart non documenté dans ce groupe : chaque écart mesuré est explicitement reconnu par le rapport.
- Le facteur d'échelle N = 2^20 de la famille XENO n'est jamais reproduit ici (max 4M pour J-09, 2^16 pour J-39).
- Les specs J-06 et J-05 sont les cas les plus faibles : J-06 est un négatif honnête en haute dimension, J-05 n'exerce aucune des grandeurs de sa spec (expérience 1-D au lieu du codebook 32D).
- J-37 est le mieux couvert : les invariants numériques passent, seules les latences GPU non mesurées ou le RMSNorm non réglé restent ouverts.
