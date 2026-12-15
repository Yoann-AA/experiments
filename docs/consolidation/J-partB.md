# Consolidation J-* · Part B

Ids : J-17, J-39, J-04, J-05, J-35, J-07, J-11. Règle d'audit : `docs/consolidation/PLAN.md`.
Références `fichier:ligne` ; `feed.json` = `docs/feed.json` (lignes 92-112). Aucun rapport ni le feed modifié.
Aucun des 7 rapports cités ne contient de section de correction postérieure : pas de pattern I-09 interne, pas d'obsolescence interne.

## J-17 · feed.json:92-94 · rapport J-batch2-rff-synapse.md (+ J17-scaleup.md)

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-17 | metric « OMP test MSE 1.206 vs random 3.649 (3.03x) » | 1.206 et 3.649 dans la table ; 3.649/1.206 = 3.03 | J-batch2-rff-synapse.md:9-12 | TRUE |
| J-17 | detail « 12 neurons selected by OMP from 20000 cosine features + exact ridge » | 20000 candidats, 12 sélectionnés, ridge exact | J-batch2-rff-synapse.md:4-5 | TRUE |
| J-17 | detail « beats 12 random neurons 3x on unseen test » | test MSE 1.206 vs 3.649 | J-batch2-rff-synapse.md:10-12 | TRUE |
| J-17 | detail « Absolute higher than paper (coreset not tuned) » | papier 0.019 ; 12 neurones cosinus sans coreset 64 points | J-batch2-rff-synapse.md:13-14 | TRUE |
| J-17 | detail « ratio 0.80-0.89x at 3/6/12/24 features » | 0,89 / 0,80 / 0,81 / 0,84 | J17-scaleup.md:50-53 | TRUE |
| J-17 | detail « OMP fits f, not the kernel » | conclusion du scale-up | J17-scaleup.md:73-77 | TRUE |

Le run par défaut est reproduit à l'identique ligne à ligne (J17-scaleup.md:7-14).

## J-39 · feed.json:95-97 · rapport J-batch8-synapse-lora.md

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-39 | metric « 9.7x on 8D manifold; 1.2x full-rank » | 9.7x = 0.1305/0.0134 ; 1.2x = 0.1362/0.1169 | J-batch8-synapse-lora.md:12-13 | TRUE |
| J-39 | detail « Isometric beta=40 expectation over 2^16 adapters (5 seeds) » | beta=40, N=2^16, moyennes sur 5 seeds | J-batch8-synapse-lora.md:5-8 | TRUE |
| J-39 | detail « 9.7x lower test MSE than 80-step SGD ... 8D manifold » | 9.7x, SGD 80 pas | J-batch8-synapse-lora.md:7,13 | TRUE |
| J-39 | detail « only 1.2x (within noise) for a full-rank family » | « 1.2x (within noise) » | J-batch8-synapse-lora.md:12 | TRUE |
| J-39 | detail « The paper's 19.6x needs the manifold prior » | 19.6x non reproduit hors manifold | J-batch8-synapse-lora.md:15-20 | TRUE |
| J-39 | detail « ridge == SGD » | les deux convergent vers la moyenne postérieure | J-batch8-synapse-lora.md:21-22 | TRUE |

Résidu cross-rapport : J-batch2-rff-synapse.md:16-30 (11/12 12:11) concluait « NOT reproduced / UNVERIFIABLE » ; J-batch8 (11/12 13:21) le remplace et le feed suit J-batch8. L'ancien rapport n'est pas marqué obsolète.

## J-04 · feed.json:98-100 · rapport J-batch3-bounds-shannon.md

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-04 | metric « 0 false negatives » | AABB / ball / dual = 0 / 0 / 0 sur 400 essais | J-batch3-bounds-shannon.md:4,8 | TRUE |
| J-04 | metric « ball invariant, AABB not » | 1.78e-15 vs 0.337 | J-batch3-bounds-shannon.md:11-12 | TRUE |
| J-04 | detail « Dual lower bound valid over 400 trials (0 FN) » | 400 trials, 0 FN | J-batch3-bounds-shannon.md:4,8 | TRUE |
| J-04 | detail « ball bound rotation-invariant (1.8e-15) » | le rapport écrit 1.78e-15 (arrondi 1.8) | J-batch3-bounds-shannon.md:11 | TRUE (arrondi) |
| J-04 | detail « vs AABB (0.337) » | 0.3367 | J-batch3-bounds-shannon.md:12 | TRUE |
| J-04 | detail « Tightness 0.10 = loose on isotropic data (as the paper admits) » | table 0.103 ; « Tightness 0.10 » en prose | J-batch3-bounds-shannon.md:10,15-16 | TRUE |

## J-05 · feed.json:101-103 · rapport J-batch3-bounds-shannon.md

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-05 | metric « 0 points below Shannon, gap +0.845 bits » | 0 point (l.28) ; +0.845 (l.30) | J-batch3-bounds-shannon.md:28,30 | TRUE |
| J-05 | detail « Gaussian source, Lloyd-Max 1-8 bits » | Gaussienne sigma^2=1.0028 ; table b = 1,3,5,8 | J-batch3-bounds-shannon.md:19-26 | TRUE |
| J-05 | detail « every empirical point respects R(D)=0.5log2(s2/D) » | vérifié, 0 point sous la borne | J-batch3-bounds-shannon.md:28-29 | TRUE |
| J-05 | detail « scalar quantizer is 0.845 bits suboptimal on average » | +0.845 (l.30) ; mais moyenne des 4 gaps tabulés = 0.9165 ; J05-scaleup:18 reproduit +0.8446 sur b = 1..6,8 (7 points) | J-batch3-bounds-shannon.md:21-30 ; J05-scaleup.md:18 | TRUE (0.845 = moyenne de 7 points, non dérivable des 4 lignes affichées) |

## J-35 · feed.json:104-106 · rapport J-batch3-bounds-shannon.md (+ J35-scaleup.md)

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-35 | metric « power-trace invariant 4.6e-16 » | rapport 4.58e-16 ; 4.6e-16 est explicitement la valeur registre arrondie | J-batch3-bounds-shannon.md:35 ; J35-scaleup.md:16 | TRUE |
| J-35 | metric « T-fid 0.997@L16 » | rapport 0.9969 ; scale-up 0.996923 | J-batch3-bounds-shannon.md:37 ; J35-scaleup.md:21 | TRUE (arrondi) |
| J-35 | detail « exact conjugacy invariants (57 distinct spectra/2000 braids) » | 57 spectres distincts sur 2000 tressages | J-batch3-bounds-shannon.md:35-36 | TRUE |
| J-35 | detail « fidelity rises with braid length then plateaus (random search, not the paper compiler) » | L4 0.9455, L12 0.9889, L16 0.9969, plateau ; compilateur du papier non reproduit | J-batch3-bounds-shannon.md:37-38 | TRUE |
| J-35 | detail « 58 named knots » | 58 nœuds au total = 4 nommés + 8 σ1ᵏ + 6 (σ1σ2)ᵏ + 40 aléatoires ; la l.116 appelle les 58 « nommés » | J35-scaleup.md:77 vs :116 | FALSE |
| J-35 | detail « 8000 stress words to length 1000 » | 8000 mots, longueurs 10-1000 | J35-scaleup.md:88 | TRUE |
| J-35 | detail « max error 9.5e-13 » | 9.51e-13 (Newton, stress) | J35-scaleup.md:89,117 | TRUE (arrondi) |
| J-35 | detail « against 4 independent paths (spectral, Newton recurrence, exact determinant, unitarity) » | 4 contrôles par mot de stress | J35-scaleup.md:89 ; §3 :39-44 | TRUE |

## J-07 · feed.json:107-109 · rapport J-batch4-tt-cp-marginal.md (+ J07-scaleup.md)

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-07 | metric « exact 3.2e-13 » | 3.20e-13 | J-batch4-tt-cp-marginal.md:5 | TRUE |
| J-07 | metric « low-rank 51x smaller » | 51.2x ; « 51× » registre confirmé | J-batch4-tt-cp-marginal.md:7 ; J07-scaleup.md:12 | TRUE |
| J-07 | detail « TT inner product exact vs dense » | |diff| = 3.20e-13 | J-batch4-tt-cp-marginal.md:5 | TRUE |
| J-07 | detail « random tensor full-rank (no win) » | TT 0.2x le dense | J-batch4-tt-cp-marginal.md:6 | TRUE |
| J-07 | detail « low-rank(2) tensor 80 vs 4096 elements (51x) at 1e-14 » | 80 vs 4096, 51.2x, erreur de reconstruction 1.07e-14 | J-batch4-tt-cp-marginal.md:7 | TRUE (arrondi 1e-14) |
| J-07 | detail « exactness holds at every rank (<=2.4e-13 to r=16) » | « ≤ 2,4e-13 jusqu'à r=16 » | J07-scaleup.md:52 | TRUE |
| J-07 | detail « TT contraction is faster than dense only at r=1 (1.48x) » | 1,48× à r=1 ; 0,80 / 0,52 / 0,60 / 0,06 / 0,00 au-delà | J07-scaleup.md:35-40,54 | TRUE |
| J-07 | detail « the real win is storage (7-1024x smaller) » | table : 1024x (r=1) … 7,1x (r=16) … 2,6x (r=32) ; la plage annoncée exclut r=32 | J07-scaleup.md:35-40 vs :56 | FALSE (plage incomplète) |

## J-11 · feed.json:110-112 · rapport J-batch4-tt-cp-marginal.md (+ J11-scaleup.md)

| ENTRY ID | CLAIM | CHECK | EVIDENCE file:line | VERDICT |
|---|---|---|---|---|
| J-11 | metric « monotone 0.95->0.61 » | écrit tel quel dans le rapport ; table 0.9490 → 0.6126 | J-batch4-tt-cp-marginal.md:15-22 | TRUE |
| J-11 | metric « HOSVD exact@R8 » | HOSVD 0.000 à R=8 | J-batch4-tt-cp-marginal.md:19,23 | TRUE |
| J-11 | detail « HOSVD exact at R=8, greedy 0.61 at R=10 » | 0.684 / 0.000 à R=8 ; 0.613 à R=10 | J-batch4-tt-cp-marginal.md:19-20,23 | TRUE |
| J-11 | detail « Simple but suboptimal » | verdict du rapport | J-batch4-tt-cp-marginal.md:24 | TRUE |
| J-11 | detail « best mean gain -0.38% » | −0.0023 d'erreur = −0.38 % relatif | J11-scaleup.md:98 | TRUE |
| J-11 | detail « ~10x larger seed spread » | dispersion 0.0243 vs gain 0.0023 | J11-scaleup.md:101 | TRUE |
| J-11 | detail « the weakness is the missing joint ALS refinement » | le rapport écrit « hypothèse (non mesurée ici) » | J11-scaleup.md:110-114 | UNVERIFIABLE |

## Synthèse

Entrées auditées : 7/7.

**Défauts (3)**
1. **J-35** · « 58 named knots » est faux : 58 nœuds au total, dont 4 nommés (`J35-scaleup.md:77`).
   Correction : `58 named knots` -> `58 knots (4 named + 8 σ1ᵏ + 6 (σ1σ2)ᵏ + 40 random)`.
2. **J-07** · « storage 7-1024x smaller » : la table va de 2,6x (r=32) à 1024x (`J07-scaleup.md:40`).
   Correction : `(7-1024x smaller)` -> `(2.6-1024x smaller; 7x at r=16)`.
3. **J-11** · « the weakness is the missing joint ALS refinement » est une hypothèse non mesurée (`J11-scaleup.md:110-114`).
   Correction : `the weakness is the missing joint ALS refinement` -> `hypothesis: the weakness is the missing joint ALS refinement`.

**Arrondis non verbatim (4, non bloquants)** : J-04 `1.8e-15` -> `1.78e-15` (`J-batch3-bounds-shannon.md:11`) ;
J-35 `0.997` -> `0.9969` (`J-batch3-bounds-shannon.md:37`) ; J-35 `9.5e-13` -> `9.51e-13` (`J35-scaleup.md:89`) ;
J-07 `1e-14` -> `1.07e-14` (`J-batch4-tt-cp-marginal.md:7`).

**Résidus documentés (hors périmètre du plan, les deux ont leur propre entrée feed)**
- J-39 : `M47-j39-ranks.md:154-160` (20 seeds) donne 12.1x à 8D et 1.1x à plein rang, contre 9.7x/1.2x à 5 seeds ; le feed dit bien « 5 seeds ».
- J-04 : `M48-j04-adversarial.md:90,103-111` : sur `tight_far9` à 1e9 en tolérance absolue, 35/45/60 faux négatifs (AABB/ball/dual) dus à l'arrondi flottant ; la métrique « 0 false negatives » n'est vraie qu'à tolérance relative.
- J-batch2-rff-synapse.md:16-30 (J-39) reste non marqué obsolète alors que J-batch8 le remplace.

**Sans défaut de fond** : J-17, J-39, J-05, J-04 (aux réserves ci-dessus), J-11 (chiffres).
