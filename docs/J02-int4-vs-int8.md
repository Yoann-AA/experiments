# J02 - Dégradation de l'argmax XPv4 selon la précision des clés

Mesure demandée : à D = 32, 64 et 128, comparer les clés Tier-0 **int8** et **int4**, avec et sans
`XP_FP32_RERANK`, sur la ligne B = 16 (hits, min_cos, max_dlogZ), et noter les hits à B = 8 et B = 1.

## Dispositif

- Données : `top10/i08_qkv_D128_T4096_real.bin` (K, V, Q float32, T = 4096, D = 128).
  Le fichier périmé `i08_qkv_D128_T4096.bin` (T = 8960) n'a **pas** été utilisé.
- Sources copiées dans `C:\Users\Yuri\AppData\Local\Temp\opencode\j02q\` ; les originaux de
  `top10\xpv4_real\` n'ont pas été modifiés.
- Référence : argmax / softmax / moyenne de V calculés en FP32 sur tous les tokens, dans le même
  binaire. `hits` = nb de requêtes dont l'argmax XPv4 égale l'argmax FP32 (sur B).
- int4 : `D128_INT4=1` (clés Tier-0 en int4, métadonnées de pages toujours int8).
- 4096 tokens = 16 pages de 256 ; 16 requêtes (les 16 premières lignes de Q).

### Note de construction (honnête)

Contrairement à l'énoncé, `xp_d128_gqa.c` n'était **pas** paramétré par `-DD` : `D_DIM` était figé
à 128. Dans la copie temporaire, `D_DIM` vaut `D` (défaut 128), les boucles des noyaux
(produits scalaires int16×int8, boîte, FP32, accumulateurs) vont jusqu'à `D_DIM`, les données
128-d sont tronquées aux `D_DIM` premières composantes, et le chemin AVX-512 (noyaux 128-d
uniquement) n'est activé qu'à D = 128.

- **Validation** : à D = 128, le binaire paramétré reproduit **exactement** (hits, min_cos,
  max_dlogZ, ck) le binaire d'origine non modifié.
- Un premier build paramétré **plantait** à D = 64 (corruption du tas, code 0xC0000374) : deux
  boucles d'accumulation étaient restées à 128 itérations et débordaient les tableaux de `D_DIM`.
  Corrigé dans la copie temporaire. Tous les runs finaux ci-dessous sortent avec `exit=0`.

## Commandes exactes

```powershell
cd C:\Users\Yuri\AppData\Local\Temp\opencode\j02q
# sources copiées depuis top10\xpv4_real\ : xp_d128_gqa.c, xp512_d128.c, xp512_d128.h

gcc -O3 -mavx512f -mavx512bw -mavx512vnni -c xp512_d128.c -o xp512.o

# pour D dans {32, 64, 128} :
gcc -O3 -march=native -fopenmp -DN_TOK=4096 "-DD=$d" xp_d128_gqa.c xp512.o -lm -o "xp_d${d}_norr.exe"
gcc -O3 -march=native -fopenmp -DN_TOK=4096 "-DD=$d" -DXP_FP32_RERANK xp_d128_gqa.c xp512.o -lm -o "xp_d${d}_rr.exe"

# exécution, 12 configurations :
#   $env:D128_INT4="1"  pour int4, variable retirée pour int8
.\xp_d32_norr.exe    # ... xp_d32_rr, xp_d64_norr, xp_d64_rr, xp_d128_norr, xp_d128_rr
```

Chaque binaire passe B = 1, 8 puis 16 dans la même exécution.

## Tableau complet (mesuré)

Ligne B = 16 = mesure principale ; B = 8 et B = 1 = hits seuls.

| D | clés | rerank | hits B=1 | hits B=8 | hits B=16 | min_cos B=16 | max_dlogZ B=16 |
|---|------|--------|----------|----------|-----------|--------------|----------------|
| 32 | int8 | non | 0/1 | 0/8 | 0/16 | 0.999929 | 0.35172 |
| 32 | int4 | non | 0/1 | 0/8 | 0/16 | 0.998978 | 2.49595 |
| 32 | int8 | oui (`XP_FP32_RERANK`) | 1/1 | 8/8 | 16/16 | 1.000000 | 0.00001 |
| 32 | int4 | oui | 1/1 | 8/8 | 16/16 | 1.000000 | 0.00001 |
| 64 | int8 | non | 0/1 | 0/8 | 0/16 | 0.999974 | 0.16440 |
| 64 | int4 | non | 0/1 | 0/8 | 0/16 | 0.998726 | 2.62746 |
| 64 | int8 | oui | 1/1 | 8/8 | 16/16 | 1.000000 | 0.00002 |
| 64 | int4 | oui | 1/1 | 8/8 | 16/16 | 1.000000 | 0.00002 |
| 128 | int8 | non | 1/1 | 2/8 | 4/16 | 0.994773 | 1.70679 |
| 128 | int4 | non | 0/1 | 0/8 | 0/16 | 0.962219 | 19.44336 |
| 128 | int8 | oui | 1/1 | 8/8 | 16/16 | 1.000000 | 0.00006 |
| 128 | int4 | oui | 1/1 | 8/8 | 16/16 | 1.000000 | 0.00006 |

Chunks ouverts à B = 16 (ck, sur 4096 max) : D=32 int8 4050 / int4 4088 ; D=64 4096 / 4096 ;
D=128 int8 2907 / int4 693.

## Diagnostic complémentaire : l'argmax est-il perdu à cause de la précision ou de la recherche ?

À D = 32 et 64, XPv4 ouvre presque tous les chunks (ck ≈ 4096) : le résultat sans rerank est donc
presque un balayage complet. Un script numpy (`prec_fullscan.py`, même schéma de quantification que
le C : échelle par token pour K, int16 pour Q) score les 4096 tokens en entier et compare l'argmax
quantifié à l'argmax FP32 :

| D | hits int8 (balayage complet) | hits int4 | marge médiane top1-top2 (FP32) |
|---|------------------------------|-----------|-------------------------------|
| 32 | 0/16 | 0/16 | 0.0705 |
| 64 | 0/16 | 0/16 | 0.0423 |
| 128 | 4/16 | 0/16 | 0.0875 |

Ces hits reproduisent **exactement** ceux de XPv4 sans rerank (6 combinaisons sur 6) : la perte
d'argmax vient de la quantification des clés, pas de l'élagage des pages. La marge entre le top-1
et le top-2 est très petite devant l'échelle des scores, donc l'argmax est fragile même en int8.

## Verdict

- **Avec `XP_FP32_RERANK` : int4 ne dégrade rien de mesurable.** À D = 32, 64 et 128, int8 et
  int4 donnent 16/16 hits, min_cos = 1.000000 et max_dlogZ ≤ 0.00006 : la réélection en FP32
  masque entièrement la précision Tier-0 (les bornes de pages restent en int8).
- **Sans rerank : int4 n'aggrave que là où int8 réussit déjà parfois.** À D = 128, int8 réussit
  4/16 et int4 tombe à 0/16 ; à D = 32 et 64, int8 est déjà à 0/16 (confirmé par balayage
  complet), donc int4 ne dégrade pas un argmax déjà perdu.
- **Sur les valeurs/softmax (sans rerank), int4 est toujours plus loin que int8** : min_cos
  0.998978 vs 0.999929 (D=32), 0.998726 vs 0.999974 (D=64), 0.962219 vs 0.994773 (D=128) ;
  max_dlogZ 2.50 vs 0.35, 2.63 vs 0.16, 19.44 vs 1.71. L'écart int4-int8 augmente avec D.

## Limites

- Un seul jeu de données (Qwen2.5-0.5B, une tête, T = 4096) et 16 requêtes ; D = 32/64 sont les
  premières composantes des mêmes vecteurs 128-d (troncature), pas des données générées en 32/64-d.
- Les hits sans rerank dépendent de la marge top1-top2 de ce jeu ; un autre jeu pourrait classer
  int8 et int4 différemment.
- Les temps d'exécution ne sont pas rapportés : ils fluctuent fortement sur cette machine et ne
  font pas partie de la question.
