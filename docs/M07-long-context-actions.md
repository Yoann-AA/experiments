# M-07 — XPv4 à contexte long sur la CI : la courbe hits/speedup vs T

**Date:** 2026-12-15 · **Item:** M-07 · **Fini quand:** courbe mesurée à T = 4096 / 8960 / au-delà.

## Protocole

`xpv4.yml` paramétré par T (input `Ts`) : pour chaque T, `make_bin.py --T` régénère le
`.bin` depuis le npz Qwen2.5-0.5B couche 0 (T <= 4096 : npz T=4096 ; au-delà : npz
T=9201 committé, tronqué à un multiple de PAGE_SZ=256), compilation `-DN_TOK=$T`, run
réel. Le hash T=8960 (`380b9cea…`) reproduit l'export documenté dans
`M07-long-context.md` - la source est la bonne.

Run Actions `49515648218`, 4 T en une seule passe, ubuntu-latest.

## Résultats mesurés (stdout réel)

| T | hits B=1 / 8 / 16 | speedup FP32 B=16 | speedup B=8 | checks ck (B=16) | min_cos (B=16) | XPv4 MiB vs FP32 |
|---|---|---|---|---|---|---|
| 2048 | 1/1, 2/8, 4/16 | 1.0x | 1.0x | 1695 | 0.994773 | 0.58 vs 2.0 |
| 4096 | 1/1, 2/8, 4/16 | 1.4x | 1.4x | 2907 | 0.994773 | 1.17 vs 4.0 |
| 8192 | 1/1, 2/8, 4/16 | **2.7x** | 2.7x | 2907 | 0.994773 | 2.34 vs 8.0 |
| 8960 | 1/1, 2/8, 4/16 | **3.0x** | 3.1x | 2907 | 0.994773 | 2.56 vs 8.8 |

## Lecture

- **TRUE (mesuré) :** les hits et le min_cos sont identiques à tous les T - la qualité
  de l'argmax XPv4 est invariante en T sur ces données.
- **TRUE (mesuré) :** le speedup vs FP32 croît avec T (1.0x à 2048 → 3.0x à 8960) parce
  que le nombre de checks reste plafonné (ck = 2907 dès T=4096) alors que le brute-force
  FP32 croît linéairement. À T=2048, ck ≈ N : presque tout est ouvert, pas de gain.
- **Limite :** le plafond ck = 2907 vient des 16 requêtes du banc (mêmes requêtes à tous
  les T) ; le speedup plafonnera donc aussi à grand T. Ce n'est pas un défaut de la
  courbe, c'est la forme de la borne sur ce jeu de requêtes.

Risque résiduel : un seul modèle et une seule couche ; les speedups sur runner partagé
varient (min vs avg dans le log, écart < 5 % ici).
