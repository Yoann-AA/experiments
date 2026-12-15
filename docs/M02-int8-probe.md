# M-02 : probe int8 exacte à coût int8 (correction du biais de quantification)

**Date :** 2026-12-15 · **Persona :** C (Auditor) · **Résultat : POSITIF sur les hits** (16/16 à B=16,
coût mesuré indistinguable de l'int8) **avec une portée précise** : l'exactitude est mesurée sur ces
données avec marge, pas prouvée dans le pire cas.

## Verdict

**TRUE** pour « hits int8 (corrigé) = hits FP32 à B=16 » : **16/16** avec le correctif, contre 4/16 pour
l'int8 pur et 16/16 pour le rerank FP32. **FALSE** pour « speedup mesuré >= int8 actuel » : le correctif
n'est jamais plus rapide que l'int8 pur - médiane du temps XPv4 **4.60 ms** (correctif) vs **4.70 ms**
(int8) sur les 7 runs entrelacés du premier relevé, mais **2.75 ms vs 2.45 ms** (+12 %) sur la
vérification parente de 3 runs entrelacés aux flags CI exacts (`-mavx2 -mfma`), ratio vs FP32 3.1x vs
3.4x. L'égalité est dans le bruit ; le gain de vitesse n'est pas démontré.

**FALSE** pour « exact par construction » : aucune borne pire-cas ne garantit 16/16 (voir §Pourquoi pas
une preuve). Le correctif est exact sur ces données (rang int8 du vrai max <= 11, K=16), pas prouvé.

## Mécanisme du biais (mesuré)

Score int8 du probe : `s_i8 = (q_i16 · K_i8) * q_s * K_sc * inv_sqrt(D)` ; score exact :
`s = (q · K) * inv_sqrt(D)`. L'erreur est `e = e_q·K + q_hat·e_K` (e_q = q_hat - q, e_K = K_hat - K,
second ordre négligé).

Mesuré en numpy (float64, même `.bin`, 16 queries x 4096 tokens) :

- **std(e) = 1.548**, |e| max = 5.66, moyenne -0.12. L'erreur n'a pas de biais global.
- **Au gagnant, elle est toujours positive** : erreur du gagnant int8 = +1.44, +1.72, ..., +3.07 sur les
  16 queries. C'est la **malédiction du vainqueur** : conditionner sur « être le max » gonfle l'erreur.
  Un offset constant ne peut donc pas corriger `m_best` (déjà noté dans `M02-int8-exact.md`).
- **Les écarts exacts top-1/top-2 sont minuscules** : 0.005 à 0.24, très en dessous du bruit int8 (1.55).
  L'int8 seul ne peut pas départager le vrai max : il faut un score exact sur quelques candidats.
- Rang int8 du vrai max : 0 à 5 (numpy float64), **10-11 dans le binaire C réel** (run K=10 : 15/16 ;
  K=12 : 16/16) - le rang effectif dans la shortlist par thread est plus mauvais qu'en numpy, cause
  probable : arrondi float32 du produit de score et découpage par thread (non isolé).

### Pourquoi pas une preuve d'exactitude à coût int8

Une borne pire-cas valide `tau = |e_q|·|K| + |q_hat|·|e_K|` (Cauchy-Schwarz, |e_K| exact par token)
donne **tau = 22 à 26** par token : la fenêtre `2·tau` autour du max int8 contient **~1800 tokens** sur
4096, soit ~44 % des tokens à rescorer exactement : ce n'est plus de l'int8. Le tri int8 + rescoring
d'une shortlist bornée est donc le meilleur compromis mesurable.

## Correctif (macro `M02_TOPK`, défaut K=16)

Dans `xpv4/xp_d128_gqa.c` :

1. Pendant le probe int8 (top-8 pages) et pendant le chunk pass int8, chaque score est inséré dans une
   **shortlist top-K triée par thread** (`topk_insert`, une comparaison par token, insertion rare).
2. Après la passe : les <= K·nthreads candidats (+ le gagnant du probe et le gagnant du chunk pass de
   chaque thread) sont **resscorés exactement en FP32** (`fp32_dot_128`) et l'élection prend le max
   exact. `m_best` ne sert plus de graine à l'élection (c'était la cause B du J02), mais reste le shift
   du logZ : `out_logZ = m_best + log(sum_w)` est inchangé.
3. Coût ajouté : une comparaison par token + **<= 64 produits scalaires FP32 par query** (K=16,
   2 threads). Estimation par le compte de MAC (pas une mesure) : 64x128 FMA contre 2048x128 MAC au
   probe, soit ~3 %. Ce n'est pas un rerank de nombreux candidats.

Sans `-DM02_TOPK`, le code est inchangé (baseline 4/16 reproduite à l'identique).

## Commandes (MinGW gcc 15.2.0, i7-7660U, 2 cœurs)

```
gcc -O3 -mavx512f -mavx512bw -mavx512vnni -c xp512_d128.c -o xp512.o
gcc -O3 -march=native -fopenmp -DN_TOK=4096 xp_d128_gqa.c xp512.o -lm -o xp_i8.exe
gcc -O3 -march=native -fopenmp -DN_TOK=4096 -DM02_TOPK=16 xp_d128_gqa.c xp512.o -lm -o xp_m02k16.exe
gcc -O3 -march=native -fopenmp -DN_TOK=4096 -DXP_FP32_RERANK xp_d128_gqa.c xp512.o -lm -o xp_rr.exe
```

`XP_BIN=...\i08_qkv_D128_T4096_real.bin` (6 291 456 octets, sha256 e473c674...b58cf, vérifié). Le CPU
n'a pas AVX-512 : `xp512.o` est lié mais jamais sélectionné au runtime (AVX2). `-march=native` est
accepté par MinGW ; aucun flag n'a dû être abandonné.

## Hits (stdout, reproductible : 8+ runs identiques)

| build | B=1 | B=8 | B=16 | min_cos (B=16) | max_dlogZ | ck |
|---|---|---|---|---|---|---|
| int8 pur | 1/1 | 2/8 | **4/16** | 0.994773 | 1.70679 | 2907 |
| **M02_TOPK=16** | 1/1 | **8/8** | **16/16** | 0.994773 | 1.70679 | 2907 |
| rerank FP32 | 1/1 | 8/8 | 16/16 | 1.000000 | 0.00006 | 2907 |

Seul l'argmax change : cos, dlogZ, ck et le nombre de chunks ouverts sont **identiques** à l'int8 pur
(la valeur et le logZ ne sont pas améliorés - hors périmètre de M-02).

Sensibilité à K à B=16 : K=4 → 13/16, K=8 → 13/16, K=10 → 15/16, **K=12 → 16/16**, K=16 → 16/16,
K=32 → 16/16. Le rang pire observé est donc 10-11 ; K=16 garde >= 4 rangs de marge.

## Timings à B=16 (7 runs entrelacés, médiane [min, max])

| build | XPv4 min (ms) | Van FP32 (ms) | ratio affiché |
|---|---|---|---|
| int8 pur | 4.703 [4.172, 9.121] | 14.60 [12.92, 54.10] | 3.1x [2.9, 5.9] |
| M02_TOPK=16 | 4.603 [4.372, 8.151] | 13.18 [12.89, 43.06] | 3.0x [2.7, 5.3] |
| rerank FP32 | 4.719 [4.283, 5.239] | 13.25 [12.68, 22.82] | 2.9x [2.5, 5.3] |

Machine à 2 cœurs partagée : les plages sont larges et se chevauchent. Vérification parente (2026-12-15,
flags CI exacts `-mavx2 -mfma -fopenmp -DN_TOK=4096`, 3 runs entrelacés) : int8 2.289 / 2.445 / 2.810 ms
(médiane 2.445), K=16 2.390 / 2.752 / 2.955 ms (médiane 2.752) - **K16 ~12 % plus lent en médiane**,
jamais plus rapide ; ratio vs FP32 médian 3.1x (K16) vs 3.4x (int8). Les hits sont reproduits avec ces
flags : 4/16 (int8) et 16/16 (K16). Le ratio absolu (~3x) est plus bas que les 5.6x d'I-09 (run moins
chargé) : seul le **classement relatif entre builds dans le même run** est interprétable, et il place
le correctif au mieux à égalité avec l'int8.

## Claims TRUE / FALSE

- **TRUE (mesuré)** : à B=16, M02_TOPK=16 donne 16/16 hits, égal au rerank FP32.
- **FALSE (mesuré)** : « coût ≤ int8 ». Le correctif n'est jamais plus rapide (4.60 vs 4.70 ms médians
  sur 7 runs entrelacés ; 2.75 vs 2.45 ms, +12 %, sur 3 runs aux flags CI) - le critère de vitesse de
  M-02 n'est pas strictement rempli.
- **TRUE (mesuré)** : valeur et logZ inchangés vs int8 pur (min_cos 0.994773, dlogZ 1.70679) ; seul
  l'argmax est corrigé.
- **TRUE (mesuré)** : le rang int8 du vrai max est 10-11 au pire (K=10 manque 1 query, K=12 non) ;
  K=16 couvre avec marge.
- **FALSE** : « l'argmax est exact par construction ». Aucune borne pire-cas ne tient à coût int8
  (tau ~ 22-26 → ~1800 tokens à rescorer).
- **FALSE** : « le score int8 du probe est corrigé ». Le score est inchangé ; c'est l'élection qui
  devient exacte sur une shortlist bornée.

## Vérifié / non vérifié

Vérifié : hits, cos, dlogZ, ck déterministes sur 8+ runs ; le `.bin` est le fichier validé (sha256) ;
les deux builds (avec et sans macro) partent de la même source `experiments/xpv4/xp_d128_gqa.c`.

Non vérifié : autres jeux de données, autres B/D ; ici le vrai max tombait dans la page 0 pour les 16
queries (page toujours sondée), donc le cas « vrai max hors des 8 pages sondées » n'est pas exercé. La
borne de page n'est pas mise en cause par ces mesures, mais reste non prouvée sur données réelles.

## Risque résiduel

- L'exactitude est **empirique** : le mode d'échec est un vrai max classé int8 au-delà de K (jamais
  observé ici, marge ~4-6 rangs). Sur une distribution de scores plus plate, augmenter K
  (`-DM02_TOPK=32`, coût dérivé ~6 % du probe) ou revenir au rerank.
- K=16 par thread fixe une mémoire négligeable (16x16x4 o par thread) et un coût borné : pas de
  dépassement possible, contrairement à une collecte par seuil.
- Le logZ reste celui de l'int8 (dlogZ 1.71) : M-02 ne concerne que l'argmax.

## N-06 : second jeu de données (colonnes 128:256) - K=16 ne tient pas

**Date :** 2026-12-15 · Test du rang 10-11 et de la marge de K=16 sur un second jeu indépendant,
construit sur les deux autres têtes du même npz (colonnes 128:256 au lieu de 0:128). Résultat :
**0/16 hits à K=16** (contre 16/16 sur le premier jeu) : le rang int8 du vrai max y est ~860, ~80x
le rang 10-11 du premier jeu.

### Jeu de données

`xpv4/make_bin.py` accepte maintenant `--cols START:END` (défaut 0:128 ; la sortie par défaut est
inchangée et toujours vérifiée par hash) :

```
python xpv4/make_bin.py               # défaut : OK, sha256 e473c674...b58cf (vérifié)
python xpv4/make_bin.py --cols 128:256
```

Nouveau fichier : `xpv4/i08_qkv_D128_T4096_c128_256.bin`, 6 291 456 octets,
**sha256 5ab555291622d92a43e1c502494670235c440f7a8fb8cd9c0fcc678cc5c08c6b**.

### Commandes

Mêmes sources, flags CI exacts (`-mavx2 -mfma`), MinGW gcc 15.2.0, 2 cœurs :

```
gcc -O3 -mavx512f -mavx512bw -mavx512vnni -c xpv4/xp512_d128.c -o xp512.o
gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 xpv4/xp_d128_gqa.c xp512.o -lm -o xp_i8.exe
gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 -DM02_TOPK=16 xpv4/xp_d128_gqa.c xp512.o -lm -o xp_m02k16.exe
gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 -DXP_FP32_RERANK xpv4/xp_d128_gqa.c xp512.o -lm -o xp_rr.exe
# contrôles de K :
gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 -DM02_TOPK=1024 xpv4/xp_d128_gqa.c xp512.o -lm -o xp_m02k1024.exe
gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 -DM02_TOPK=2048 xpv4/xp_d128_gqa.c xp512.o -lm -o xp_m02k2048.exe
gcc -O3 -mavx2 -mfma -fopenmp -DN_TOK=4096 -DM02_TOPK=4096 xpv4/xp_d128_gqa.c xp512.o -lm -o xp_m02k4096.exe
```

Exécution : `$env:XP_BIN = "...\i08_qkv_D128_T4096_c128_256.bin"; .\xp_i8.exe` (puis les autres).
Les timings ne sont pas rapportés : machine chargée, seuls les hits sont déterministes ici.

### Hits (stdout, 2 runs identiques par build sur le nouveau jeu)

| build | B=1 | B=8 | B=16 |
|---|---|---|---|
| **ancien jeu (0:128)** | | | |
| int8 pur | 1/1 | 2/8 | 4/16 |
| M02_TOPK=16 | 1/1 | 8/8 | 16/16 |
| **nouveau jeu (128:256)** | | | |
| int8 pur | 0/1 | 0/8 | 0/16 |
| M02_TOPK=16 | 0/1 | 0/8 | 0/16 |

Le premier jeu reproduit exactement le tableau précédent (mêmes cos 0.994773 et dlogZ 1.70679) ; le
nouveau jeu échoue à tous les B, y compris B=1, et K=16 ne fait pas mieux que l'int8 pur (0/16).
Comme sur le premier jeu, seul l'argmax change : cos 0.999890 et dlogZ 0.63925 sont identiques entre
int8 et K=16.

### Pourquoi 0/16 : le rang, pas la marge

- **Rang int8 du vrai max** (même recette de quantification que le C, numpy) : 0-5 sur l'ancien jeu,
  **750 à 896 sur les 16 queries du nouveau** (identique en float64 et en chaîne float32 du C).
  Contrôle dans le binaire C (instrumentation ponctuelle d'une copie temporaire) : q0, rang 860.
- **Le bruit de quantification est le même** : std(e) = 1.809 (nouveau) contre 1.548 (ancien) - la
  recette numpy reproduit le 1.548 du rapport. Ce n'est pas l'erreur qui change, c'est le paysage.
- **Le sommet est plat** : nombre de tokens à moins d'un std(e) du max, médiane sur 16 queries =
  **561** (nouveau) contre **10** (ancien). Avec ~560 tokens quasi ex æquo, un bruit de 1.8 suffit à
  reléguer le vrai max au rang ~860.

### Contrôles (nouveau jeu)

| build | B=1 | B=8 | B=16 |
|---|---|---|---|
| rerank FP32 | 1/1 | 8/8 | 16/16 |
| M02_TOPK=1024 (1 thread) | 0/1 | 0/8 | 0/16 |
| M02_TOPK=2048 (1 thread) | 1/1 | 8/8 | 16/16 |
| M02_TOPK=4096 | 1/1 | 8/8 | 16/16 |

Le rerank FP32 est exact sur ce jeu : les bornes de pages ouvrent bien tous les chunks (ck=4096 à
B=16) et le harnais n'est pas en cause. Il faut donc K >= 2048 pour retrouver 16/16, soit ~2048
produits scalaires FP32 par query (1 thread), contre 16 pour K=16 : 128x le coût du correctif, ce
n'est plus de l'int8.

Détail mesuré à K=1024 : la shortlist est pleine avec **1024 entrées de score > celui du vrai max
alors que 860 tokens seulement le dépassent**. La shortlist ne déduplique pas : le probe insère les
tokens des 8 pages que le chunk pass rescore ensuite. La capacité effective en tokens distincts
est donc au pire ~K/2, ce qui est cohérent avec le seuil observé à K=2048 (à K=16 cela ne change
rien : le rang 860 est la cause dominante).

### Claims TRUE / FALSE

- **TRUE (mesuré)** : sur le second jeu, M02_TOPK=16 donne 0/16, identique à l'int8 pur.
- **TRUE (mesuré)** : le rang int8 du vrai max y est 750-896 (C : 860), pas 10-11.
- **FALSE** : « le rang pire est 10-11 et K=16 garde >= 4 rangs de marge » comme propriété du
  correctif - c'est une propriété du premier jeu, pas du correctif.
- **FALSE** : « l'exactitude empirique à K=16 tient sur un second jeu de la même famille ».
- **TRUE (mesuré)** : K=2048 et K=4096 redonnent 16/16 ; mais ce n'est plus un coût int8.
- **TRUE (mesuré)** : le rerank FP32 reste exact (16/16) sur le même fichier.

### Risque résiduel

- Deux jeux de données ne font pas une distribution : d'autres têtes/couches peuvent être plus
  faciles ou plus dures. Mais le mode d'échec est maintenant **observé**, plus seulement théorique :
  K=16 est calé sur un jeu où le vrai max était un outlier net, et échoue dès que le sommet est plat.
- Tant que M-02 n'a pas de borne sur le rang (ou de déduplication + K adaptatif validé par jeu), son
  exactitude ne doit pas être annoncée sans le nom du jeu de données ; le rerank FP32 reste la
  référence exacte à coût connu.
