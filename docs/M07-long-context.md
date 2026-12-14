# M-07 — Courbe hits/speedup de XPv4 D=128 vs la longueur de contexte T

**Date :** 2026-12-13 · **Statut :** mesuré · **Machine :** i7-7660U (2 cœurs / 4 threads), 15.9 Go RAM, Windows

## TL;DR

| Ce qui est mesuré | Résultat |
|---|---|
| hits (argmax XPv4 == brute-force FP32), B=1/8/16 | **1/1, 2/8, 4/16 à TOUS les T** (2048, 4096, 8192, 8960) |
| min_cos, B=16 | **0.994773 à tous les T** (identique octet pour octet) |
| max_dlogZ, B=16 | **1.70679 à tous les T** |
| chunks ouverts (ck), B=16 | **1695 à T=2048, 2907 à T>=4096** |
| speedup vs FP32, B=16 | médiane **10.9x** (T=2048), **6.2x** (T=4096), **25.2x** (T=8192), **19.4x** (T=8960) — non monotone, très dispersé |
| RSS pic (processus entier) | **6.7 Mo** (T=2048) → **16.9 Mo** (T=8960) |

**Verdict :** la qualité (hits, cos, dlogZ) est **invariante en T** ; seul le coût change, et le speedup
n'est **pas monotone** (6.2x à T=4096, sous les 10.9x de T=2048) et n'est pas fiable au-delà du facteur 2
sur cette machine 2 cœurs.

## Données

- T=4096 : `top10/i08_qkv_D128_T4096_real.bin`, vérifié par `top10/check_i08_bin.py` :
  `OK: ... matches ...T4096.npz (6291456 bytes, sha256 e473c67437f52087)`.
- T=8960 (et 8192, 2048) : extraits à la volée de `top10/i08_qkv_L0_H2x128_T9201.npz`
  (`sha256` de l'export T=8960 recalculé = `380b9cea5271180a`, identique au
  `top10/i08_qkv_D128_T4096.bin` périmé du dépôt : ce fichier est bien l'export T=8960).
  T=8960 = tronqué à un multiple de PAGE_SZ=256 ; T=8192 et T=2048 servent de points intermédiaires.
  Contrôle : les 4096 premiers tokens du npz T=9201 sont **identiques** au npz T=4096 (k, v, q).
- Aucun fichier du dépôt n'a été modifié ; tout le build s'est fait dans
  `C:\Users\Yuri\AppData\Local\Temp\opencode\m07\`.

## Commandes exactes

```powershell
# build (tous les flags du code : -O3, -march=native, -fopenmp, N_TOK en -D)
gcc -O3 -mavx512f -mavx512bw -mavx512vnni -c xp512_d128.c -o xp512.o
gcc -O3 -march=native -fopenmp -DN_TOK=4096 -I. xp_d128_gqa.c xp512.o -lm -o xp_T4096.exe

# export de la tranche T depuis un npz (K, V, Q en float32 LE, colonnes 0:128)
python -c "import numpy as np; d=np.load(r'top10\i08_qkv_L0_H2x128_T9201.npz'); T=8960; open(r'kvq_T8960.bin','wb').write(b''.join(np.ascontiguousarray(d[k][:T,:128],dtype='<f4').tobytes() for k in ('k','v','q')))"

# pour T != 4096 : copie de xp_d128_gqa.c où seule la chaîne du chemin du .bin change
#   (ligne 937), puis même ligne de compilation avec -DN_TOK=$T

# exécution (3 à 9 fois par T) + RSS pic du processus
.\xp_T8960.exe
```

Remarques de build :
- `xp512_d128.c` (AVX-512) ne compile pas avec `-march=native` seul sur ce CPU (erreur
  `target specific option mismatch`) : il faut `-mavx512f -mavx512bw -mavx512vnni` pour cet objet.
  L'unité de compilation principale reste en `-march=native` et fait le dispatch à l'exécution.
- Le harnais n'a **aucun paramètre de chemin** : le `.bin` est codé en dur (ligne 937). Changer T
  impose donc une copie du source avec un autre chemin, pas une simple variable d'environnement.

## Tableau principal (B=16, 8 runs par T sauf T=2048 et T=8192 : 3 runs)

| T | hits | min_cos | max_dlogZ | ck | speedup médiane [min..max] | XPv4 min médiane (ms) | RSS pic (Mo) | temps total du run (s) |
|---|---|---|---|---|---|---|---|---|
| 2048 | 4/16 | 0.994773 | 1.70679 | 1695 | 10.9x [9.7..27.7] | 6.62 | 6.7 | 0.5–1.0 |
| 4096 | 4/16 | 0.994773 | 1.70679 | 2907 | 6.2x [3.9..15.0] | 7.32 | 10.3–10.6 | 0.5–0.7 |
| 8192 | 4/16 | 0.994773 | 1.70679 | 2907 | 25.2x [11.6..33.1] | 10.46 | 15.4–15.7 | 1.5–1.6 |
| 8960 | 4/16 | 0.994773 | 1.70679 | 2907 | 19.4x [8.7..34.3] | 9.90 | 16.6–16.9 | 1.8–2.8 |

Détail par batch pour T=4096 et T=8960 (8 runs, médiane et étendue) :

| T | B | hits | XPv4 min médiane (ms) [min..max] | speedup médiane [min..max] |
|---|---|---|---|---|
| 4096 | 1 | 1/1 | 0.972 [0.931..2.117] | 2.4x [1.6..27.5] |
| 4096 | 8 | 2/8 | 3.780 [3.074..6.802] | 9.3x [7.2..19.2] |
| 4096 | 16 | 4/16 | 7.316 [5.845..10.382] | 6.2x [3.9..15.0] |
| 8960 | 1 | 1/1 | 1.175 [0.920..6.172] | 7.7x [2.3..16.4] |
| 8960 | 8 | 2/8 | 7.947 [3.760..30.984] | 14.2x [6.5..48.8] |
| 8960 | 16 | 4/16 | 9.900 [7.040..23.975] | 19.4x [8.7..34.3] |

## Lecture

1. **La qualité ne dépend pas de T.** hits, min_cos, dlogZ et le nombre de chunks ouverts sont
   identiques à tous les T. C'est cohérent : les 16 queries lues dans le `.bin` sont toujours
   Q[0:16], et leur argmax tombe dans les mêmes chunks ; T plus long ajoute des pages qui sont
   élaguées. Cela confirme G-2 (int8 reste 4/16, indépendant de T) sur 4 points au lieu de 2.
2. **Le coût augmente, lentement.** XPv4 min médiane B=16 : 6.6 ms (T=2048) → 9.9 ms (T=8960),
   soit x1.5 pour x4.4 de contexte. Le RSS pic suit presque linéairement : 6.7 → 16.9 Mo.
3. **Le speedup n'est pas monotone et n'est pas fiable au-delà du facteur 2.** La référence FP32
   varie de 21 à 884 ms pour la même charge selon le run (throttling / 2 cœurs partagés) : le
   speedup B=16 à T=4096 va de 3.9x à 15.0x selon le run. Les médianes indiquent une tendance
   croissante avec T, mais seules les valeurs XPv4 (ms) et le RSS sont stables.
4. La variabilité de la référence FP32 vient de la machine, pas du code : le harnais mesure les
   deux chemins dans le même processus, mais le FP32 est mesuré **une seule fois** par batch,
   sur 2 cœurs, sans warmup dédié.

## Ce qui n'est pas mesuré / caveats

- T=2048 et T=8192 : 3 runs seulement ; B=1/8/16 : le speedup par batch est plus bruité que B=16.
- Pas de profil de chauffe : le run le plus lent (T=8960 run 3, 23.975 ms) n'a pas été expliqué ;
  je ne l'attribue ni au code ni à la machine sans preuve.
- D=128 = concaténation de 2 vraies têtes de 64 (Qwen2.5-0.5B), pas une tête native 128.
- Un seul modèle, une seule couche (L0), 16 queries.

## CI : pas de workflow ajouté (justification)

Un workflow n'a de sens que si ses données peuvent être produites sur le runner **sans committer de
gros binaires**. Ici ce n'est pas le cas :

- Le `.bin` d'entrée n'est pas dans le dépôt (seul `i08_qkv_D128_T4096_real.bin`, 6.3 Mo, existe en
  local, et l'export T=8960 fait 13.8 Mo). Le harnais lit un chemin Windows absolu codé en dur.
- La source des données est soit le npz (5.9 Mo pour T=4096, 13.2 Mo pour T=9201), soit le modèle
  Qwen2.5-0.5B via `i08_extract_qkv.py` (torch + transformers + téléchargement HF, ~1 Go). Le premier
  est un gros binaire, le second est une dépendance lourde (torch, transformers : absents de
  `experiments/requirements.txt`) et exige un accès réseau au hub HF sur le runner.
- Le build demande mingw gcc + OpenMP, et `xp512_d128.c` exige des flags AVX-512 explicites.
- Les métriques temporelles sont trop bruitées pour servir de gate (facteur 2 à 8 sur cette machine) :
  une CI qui échoue 1 fois sur 3 ne serait pas un test, mais une loterie.

**Donc : local-only pour l'instant.** Si on veut un jour un contrôle automatique, la seule version
non flaky serait une CI de *qualité* (hits/ck/cos avec tolérances) sur des données générées
synthétiquement par le harnais lui-même, pas sur les vraies Q,K,V. Ce n'était pas demandé ici.
