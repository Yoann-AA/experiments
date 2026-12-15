# Consolidation J-* — part D

Date : 2026-12-15 · IDs : J-38, J-37, J-25, J-09, J-33, J-34, J-16
Source : entrées de `docs/feed.json` telles quelles + rapports cités. Feed non modifié, rapports non modifiés.

Légende des preuves :
- B7 = docs/J-batch7-spear-invariants.md
- B9 = docs/J-batch9-xpv4-heston.md
- B11 = docs/J-batch11-retrieval-spinglass.md
- B12 = docs/J-batch12-goal-ideas.md
- S33 = docs/J33-scaleup.md
- RG34 = docs/J34-real-graphs.md
- T4 = docs/J-T4-gpu-results.md
- HEST = science/r3_heston.py

Méthode : chaque nombre de `metric`/`detail` est recherché dans le rapport cité. `ARR` = la valeur
exacte est dans le rapport et le feed l'arrondit (arrondi standard, jamais une fabrication).

## J-38 · GROUNDED-SPEAR

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-38 | metric : E8 4-design exact | max deviation 0.00e+00 | B7:11 | TRUE |
| J-38 | metric : Cardano 1.5e-13 | 1.49e-13 (ARR à 1.5) | B7:13 | TRUE |
| J-38 | metric : W1 exact | diff 0.00e+00 | B7:14 | TRUE |
| J-38 | detail : sum r r^T = 60 I8 sur 240 racines | 240 vecteurs, norm^2=2, somme = 60 I8 | B7:10-11 | TRUE |
| J-38 | detail : E8 decoder = brute force | 3/3 requêtes identiques (échantillon mince) | B7:12 | TRUE |
| J-38 | detail : Cardano 3x3 vs LAPACK 1.5e-13 | idem 1.49e-13 | B7:13 | TRUE |
| J-38 | detail : Wasserstein-1 = couplage exact | 0.008894163506 vs 0.008894163506 | B7:14 | TRUE |
| J-38 | detail : loi de preuve stabilise, hybride parque à pi | theta=0 stable ; depuis pi : reste à pi, u=0 | B7:16-17,25 | TRUE |

## J-37 · INVARIANTS-NUMERIQUES-VRAM

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-37 | metric : L_inf<=7e-7 invariants on CPU | max CPU = 1.91e-12 <= 7e-7 : borne vraie, mais 7e-7 est la valeur T4 RMSNorm (7.15e-07), pas une mesure CPU | B7:42 ; T4:11 | TRUE (borne) / libellé D1 |
| J-37 | metric : T4 scan 2500x, minp 10.27x, tree 25.90x, rmsnorm 2.07x | 2500.03x / 10.27x / 25.90x / 2.07x | T4:8-11 | TRUE |
| J-37 | detail : MLA absorption 9e-16 | 8.88e-16 (ARR) | B7:38 | TRUE |
| J-37 | detail : CE chunked = CE full, 4x peak logits | 0.00e+00 ; 1 024 000 -> 256 000 (4x à N=512) | B7:39-40 | TRUE |
| J-37 | detail : INT4 KV borne S/2, 8x bande passante | 0.2114 <= 0.2191 ; 8x | B7:41 | TRUE |
| J-37 | detail : Blelloch scan 2e-12 | 1.91e-12 (ARR) | B7:42 | TRUE |
| J-37 | detail : Min-P masque identique | identique, 16/10000 gardés | B7:43 | TRUE |
| J-37 | detail : RoPE 4e-16 | 4.44e-16 (ARR) | B7:44 | TRUE |
| J-37 | detail : Amdahl 1.855 = claimed 1.85 | 1.8550 vs 1.85x | B7:45 | TRUE |
| J-37 | detail : scan 2500.03 vs 452.61 (L_inf 6.0e-7) ; tree 25.90 vs 17.68 (9.5e-7) ; rmsnorm 2.07 vs 5.39 (7.2e-7, non réglé) ; Amdahl mesuré 1.821 | 6.02e-07 ; 9.54e-07 ; 7.15e-07 + "not tuned" ; 1.8212 vs 1.8550 | T4:8-12,29-33 | TRUE |
| J-37 | detail : scan v1 30419.9x, L_inf=nan, écarté | 30419.91x, L_inf nan, "never quoted" | T4:19-23 | TRUE |

## J-25 · XENO-HESTON-COV

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-25 | metric : closed 8.6378 | 8.637773 (ARR) | B9:27 | TRUE |
| J-25 | metric : MC 8.6698 +- 0.018 (1.77 SE) | 8.669772 +- 0.018126 (+1.77 SE) | B9:27 | TRUE |
| J-25 | detail : Gil-Pelaez vs Euler full-truncation | non nommé dans le rapport (grep "Gil-Pelaez|full-truncation|Euler" : aucun match) ; confirmé dans le code | HEST:4,55-57 | TRUE (hors rapport) |
| J-25 | detail : limite BS à 7e-6 | 8.916030 vs 8.916037 = 7e-6 | B9:28 | TRUE |
| J-25 | detail : audit de discrétisation, 4 pas, pas de biais | -2.05/-1.84/-0.77/-1.61 SE, pas de tendance | B9:30-32 | TRUE |
| J-25 | detail : vol stochastique -0.278 vs BS plat | -0.2783 | B9:29 | TRUE |

## J-09 · Exact Continuous-Query Retrieval

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-09 | metric : argmax exact | True clustered et uniform | B11:13-14 | TRUE |
| J-09 | metric : 21.7% blocs ouverts (4M) | 21.70%, N=4M | B11:9,13 | TRUE |
| J-09 | detail : 27.6% uniforme | 27.64% | B11:14 | TRUE |
| J-09 | detail : Gibbs 32% / 62% | 32.05% / 61.84% | B11:13-14 | TRUE |
| J-09 | detail : logZ erreur 0 | 0.0 (bornes 1.4e-16 / 4.6e-16) | B11:13-14 | TRUE |
| J-09 | detail : papier 100M | 100.66M (ARR) | B11:9 | TRUE |
| J-09 | detail : tri en chunks essentiel, sans tri rien n'élague | sans tri : 100% ouverts | B11:20-21 | TRUE |

## J-33 · Exact Bounded-Cut Spin-Glass

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-33 | metric : Emin exact | match True aux 3 tailles (brute-force) | S33:17-25,80-82 | TRUE |
| J-33 | metric : 99.99% paires élaguées à 28 qubits | 99.99 (68/1 048 576) | S33:15,25 | TRUE |
| J-33 | detail : 24/26/28 qubits, papier 40 qubits / D_cut=8 | 24/26/28 mesurés ; papier 40 q / D_cut=8 | S33:13-15 ; B11:27 | TRUE |
| J-33 | detail : 99.96/99.997/99.99% élagués | 99.96 / 99.997 / 99.99 | S33:13-15 | TRUE |
| J-33 | detail : 12.1/25.6/229.0 s | 12.1 / 25.6 / 229.0 s | S33:13-15 | TRUE |
| J-33 | detail : 0.5/2.1/6.1 GB peak | 533/2088/6058 MB (GB décimaux ; ARR) | S33:13-15 | TRUE |
| J-33 | detail : 30 qubits ~26 GB, ne tient pas | 32768^2 x 8 x 3 ≈ 26 GB, non lancé | S33:73-76 | TRUE |
| J-33 | detail : logZ(beta=4) 100% ouvert | 100.00% ouvert à toutes les tailles | B11:33 ; S33:47,83 | TRUE |
| J-33 | pointeur report | 26/28q absents de B11, présents dans S33 (cité dans le detail) | B11:25-27 ; S33:9-25 | TRUE (pointeur secondaire) |

## J-34 · Spectral Heat-Kernel Forensics

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-34 | metric : ring-bg 22.44 vs 0.27 | exact | B12:17-18 | TRUE |
| J-34 | metric : top-8 précision 0.52 | 0.52 | B12:11-15,19 | TRUE |
| J-34 | metric : ratio N_eff 98.7 | 98.7 (sigma=1) | B12:15,21 | TRUE |
| J-34 | detail : M=4000 graphes, 8 anneaux, tau inféré | M=4000, 8 anneaux, "tau range ... INFERRED" | B12:5-7 | TRUE |
| J-34 | detail : pas la précision 1.0 du papier | "0.52, not 1.0" (valeur papier non citée telle quelle) | B12:19-20 | TRUE |
| J-34 | detail : vs ~6e4 revendiqué | ~6e4 (sigma=0.1) | B12:21-22 | TRUE |
| J-34 | detail : incohérence N_eff != e^{lnZ} confirmée | rapport : "noted in the spec" ; N_eff = e^{entropy} par définition | B12:23-24 | TRUE (formulation plus forte que le rapport) |
| J-34 | detail : réel 0.00 (taille variable) / 0.16 (30 nœuds) | 0.00 / 0.16 | RG34:23-24 | TRUE |
| J-34 | detail : ratio N_eff 367 / 19 | 366.9 / 19.0 (ARR) | RG34:23-24 | TRUE |
| J-34 | detail : mauvaise statistique de séparation | "mauvaise statistique de séparation" | RG34:35-36 | TRUE |
| J-34 | date de l'entrée | entrée datée 2026-12-11, RG34 daté 2026-12-14 (résidu R2) | RG34:3 | observation |

## J-16 · RADIANCE

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-16 | metric : RGB err 2.2e-16 | 2.22e-16 (ring ; ARR) | B12:33 | TRUE |
| J-16 | metric : gap de certification -47 (règle -28) | pire gap -46.91 (interior) ; règle e^-28 | B12:35,38-39 | TRUE (ARR) |
| J-16 | detail : N=4096 surfels, 64 blocs Morton | N=4096 ; 64 blocs de 64 | B12:28-29 | TRUE |
| J-16 | detail : papier 2^20, clés 32-D | 2^20, 32-D | B12:81 | TRUE |
| J-16 | detail : gather élagué = exhaustif, runs bit-identiques | 2e-16 ; deux runs identiques | B12:37-40 | TRUE |
| J-16 | detail : ring lnZ 2.815 > background 0.000 | 2.815 / 0.000 | B12:33-34,41 | TRUE |
| J-16 | detail : 48.4% ouverts vs 6.3% papier | 48.4% ; papier 6.297% (ARR) | B12:33,42 | TRUE |

## Synthèse

- **Défauts feed : 1** (mineur).
  - **D1, J-37 metric** : `L_inf<=7e-7 invariants on CPU`. 7e-7 n'apparaît pas dans B7 ; le max
    CPU mesuré est 1.91e-12 (B7:42) et 7.15e-07 est la mesure T4 RMSNorm (T4:11). La borne est
    vraie mais mal étiquetée.
    **Correction proposée** : `L_inf<=1.91e-12 invariants on CPU (7.2e-7 sur T4 RMSNorm); T4 speedups scan 2500x, minp 10.27x, tree 25.90x, rmsnorm 2.07x`.
- **Défauts de rapport (pas de correction feed nécessaire) : 2.**
  - **R1, J-16** : B12:38 dit "at least 47 below" alors que le minimum du tableau est 46.91
    (B12:35). Le "-47" du feed reste un arrondi correct ; option si le parent veut l'exactitude :
    `certification gap -46.9`.
  - **R2, J-34** : B12:21 attribue le pic 98.7 à sigma=1, RG34:18-22 l'attribue à sigma=0.10
    (ligne synthétique). Le feed ne cite pas sigma : pas d'impact, mais incohérence entre rapports.
- **Résidus d'arrondi (vérifiés, non faux)** : J-38 1.5e-13 (1.49e-13) ; J-37 9e-16 (8.88e-16),
  2e-12 (1.91e-12), 4e-16 (4.44e-16), 30419.9 (30419.91) ; J-25 8.6378/8.6698/0.018 (8.637773/
  8.669772/0.018126) ; J-09 100M (100.66M) ; J-33 0.5/2.1/6.1 GB (533/2088/6058 MB) ; J-34 367
  (366.9) ; J-16 2.2e-16 (2.22e-16), -47 (-46.91), 6.3% (6.297%).
- **Pointeurs secondaires explicites** : J-37 -> T4 (cité dans le detail) ; J-33 -> S33 (cité dans
  le detail). Les deux fichiers existent et contiennent les chiffres.
- **Motifs I-09 (correction postérieure contredite par le résumé)** : aucun trouvé dans cette part.
  J-37 mentionne bien le scan v1 écarté ; J-33 ne reprend pas la version à borne supérieure
  (corrigée en B11:36-37) ; J-16 reprend le pic 533 MB post-correction (S33:52-57).
- **Bilan** : 7 entrées, 59 claims vérifiées, 0 nombre faux ou fabriqué, 1 défaut de libellé feed
  (D1), 2 incohérences internes aux rapports (R1, R2).
