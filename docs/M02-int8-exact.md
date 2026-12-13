# M-02 : rendre l'argmax XPv4 exact à coût int8, SANS rerank FP32

**Date :** 2026-12-13 · **Persona :** C (Auditor) · **Résultat : NÉGATIF** (aucune variante int8-seule n'atteint 16/16)

## Verdict

**FALSE** pour la proposition « l'argmax XPv4 est exact à coût int8 sans rerank FP32, sur ces données ».
Meilleure variante int8-seule mesurée : **4/16** (la baseline), soit 0/16 de progrès. Le rerank FP32
donne 16/16 mais ce n'est plus de l'int8 : il est hors périmètre de ce chantier.

## Environnement (mesuré)

- CPU : Intel Core i7-7660U, **2 cœurs**, 16 Go. Pas d'AVX-512 → la voie AVX2 tourne (le dispatch runtime
  n'a jamais choisi `xp512`).
- gcc 15.2.0 (MinGW-w64), `-O3 -march=native -fopenmp -DN_TOK=4096`.
- Données : `top10\i08_qkv_D128_T4096_real.bin` (6 291 456 octets), validé avant les runs par
  `check_i08_bin.py` : `OK: ... matches i08_qkv_L0_H2x128_T4096.npz (6291456 bytes, sha256 e473c67437f52087)`.
- N_TOK=4096 → N_PAGES=16, N_CHUNKS=256, PAGE_SZ=256, CHUNK_SZ=16.
- Harnais source lu en lecture seule ; toutes les builds dans
  `C:\Users\Yuri\AppData\Local\Temp\opencode\m02\` (copie de travail instrumentée).

## Baseline reproduite (mesuré)

| build | hits B=1 | B=8 | B=16 | min_cos | max_dlogZ | ck |
|---|---|---|---|---|---|---|
| int8 pur (`XP_FP32_RERANK` off) | 1/1 | 2/8 | **4/16** | 0.994773 | 1.70679 | 2907 |
| rerank FP32 (`-DXP_FP32_RERANK`) | 1/1 | 8/8 | **16/16** | 1.000000 | 0.00006 | 2907 |

Le 4/16 est reproduit exactement (mêmes cos, dlogZ, ck que J02). Le rerank est déjà corrigé dans la
source (élection sur scores exacts seuls).

## Diagnostic (instrumenté, `#ifdef M02` dans la copie de travail)

Décomposition de l'erreur de score int8 par token, sur les 16 queries de B=16 :

- **Erreur de la query arrondie en i16 (`e_q`)** : |e_q| ≈ 0.002–0.022. Négligeable.
- **Erreur de la clé int8 (`e_k`)** : **positive** (+0.47 à +2.05) au vrai max ET au gagnant int8.
  Le gagnant int8 est en moyenne plus gonflé que le vrai max : c'est du **biais de sélection
  (winner's curse)**, pas un offset constant.
- Conséquence : le score int8 du vrai max dépasse son score exact de +0.47 à +1.99, et un autre token
  dépasse encore plus. Un offset constant ne peut pas corriger un biais qui dépend du token.

Écart-type de l'erreur de clé mesuré côté numpy : **1.548** avec l'échelle par token, **0.420** avec une
échelle par dimension. D'où la piste KTD ci-dessous.

## Variantes essayées (chacune compilée et mesurée sur B=16)

| # | variante | ce qu'elle change | hits/16 | exact ? |
|---|---|---|---|---|
| 0 | baseline int8 | rien | 4/16 | non |
| 1 | `M02_MINFIRST` + `M02_MARGIN=1.0` | le max du chunk pass est élu d'abord, le probe ne gagne que s'il dépasse de > 1.0 | 4/16 | non |
| 2 | `M02_MINFIRST` + `M02_MARGIN=2.0` | idem, marge 2.0 | 4/16 | non |
| 3 | `M02_MINFIRST` + `M02_MARGIN=3.0` | idem, marge 3.0 | 4/16 | non |
| 4 | `M02_KTD` | clé int8 quantifiée par dimension (échelle par dim dans les valeurs int8, `q'[d]=q[d]*kdim[d]` replié dans la query i16, `K_sc=1`) | **1/16** | non |
| 5 | rerank (`XP_FP32_RERANK`) | scores du chunk pass en FP32 | **16/16** | oui, mais PAS int8 |
| 6 | `M02_KTD` + rerank | KTD puis élection FP32 | 16/16 | non-int8 (dlogZ non comparable) |
| 7 | probe FP32 (`PROBE_FP32`) | probe exact, chunk pass int8 (déjà mesuré en I-09) | 4/16 | non |

**Aucune variante 1–4 ou 7 n'est exacte.** Seules 5 et 6 atteignent 16/16, et les deux utilisent le
rerank FP32.

### Pourquoi les variantes d'élection (1–3) ne bougent rien

En int8 pur, le probe de pages et le chunk pass calculent le score avec **la même formule**
(`dot_i16_i8(q_i16, k_i8) * q_s * k_sc * inv_sqrt_d`). Quel que soit le critère d'élection
(`>`, `>=`, marge, `-inf`), on choisit donc le même argmax. La correction d'élection du J02 n'aide que
quand le chunk pass est **déjà** exact (rerank). C'est un résultat négatif, pas un bug.

### KTD (variante 4) : meilleure erreur, pire argmax

KTD réduit l'écart-type de l'erreur de clé de 1.548 à ~0.42 (numpy), mais mesure **1/16**. Le biais
résiduel reste positif sur les tokens de tête (même biais de sélection), et l'échelle partagée `K_sc=1`
gonfle les bornes de page : plus de chunks ouverts (ck 3196 vs 2907), donc plus lent pour un pire résultat.
Garde comme résultat négatif.

## Timings (honnêtes sur leur incertitude)

La machine était chargée pendant les mesures et le Van FP32 de référence varie de 12 à 33 ms entre runs
(le harnais prend le min de 5 runs XPv4 mais une seule mesure FP32). Les speedups affichés par le
harnais vont de **2.6x à 6.9x** selon le run pour la même build : je ne peux PAS affirmer un speedup
précis. Minima bruts sur 7 runs à B=16 :

| build | xp_min (ms) | fp32 mesuré (ms) | ratio indicatif |
|---|---|---|---|
| baseline int8 | 7.62 | 33.41 | 4.38x |
| rerank | 6.29 | 18.17 | 2.89x |
| minfirst marge 2 | 6.62 | 17.52 | 2.64x |
| KTD | 5.96 | 15.45 | 2.59x |
| KTD + rerank | 4.63 | 12.14 | 2.62x |

Ces ratios ne sont pas fiables au-delà de « quelques x » ; ils ne servent pas de preuve.

## Verdict honnête

**FALSE** : sur ces données (T=4096, D=128, 16 queries), l'argmax XPv4 n'est pas exact à coût int8
sans rerank. Tous les essais int8-seuls mesurés font 4/16 ou moins. Le 16/16 exige une évaluation
exacte (rerank FP32) de l'élection finale. L'erreur int8 restante est un biais de sélection sur les clés
quantifiées, non corrigeable par un offset, une marge ou un critère d'égalité.

## Caveats

- Un run par variante pour les hits (déterministe : les hits, cos, dlogZ et ck sont identiques d'un run
  à l'autre, vérifié) ; les timings sont eux très variables.
- Le vrai max tombait dans la page 0 pour les 16 queries de ce jeu : un autre jeu pourrait exposer un
  défaut de borne que celui-ci ne peut pas montrer.
- KTD change le domaine de score : son logZ n'est comparable au FP32 qu'avec l'hack de rescaling
  (`#ifdef M02_KTD`), et son 16/16 avec rerank ne dit rien du coût int8.
- Rien d'autre dans le dépôt n'a été modifié, et aucun git n'a été lancé.
