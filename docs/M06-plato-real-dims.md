# M-06 — Plato sur de vrais hidden states Qwen à D ≠ 128

**Date:** 2026-12-15 · **Item:** M-06 · **Fini quand:** s et R retrouvés sur Qwen pour D=64/128/256, cos > 0.99.

## Protocole

`plato/c/xp_plato_d128.c` accepte maintenant `KVQFILE` : un fichier `k[T,D] v[T,D] q[T,D]`
float32 little-endian (même recette que `xpv4/make_bin.py`), généré depuis le vrai
checkpoint Qwen2.5-0.5B (couche 0) par `plato/make_kvq.py` sur le npz
`xpv4/i08_qkv_L0_H2x128_T4096.npz` (T=4096, 256 colonnes = 4 têtes de 64 ; D=64/128/256
= 1/2/4 têtes tronquées). Les clés, valeurs et la requête sont donc réelles ; seule la
transformée receiver est simulée (`b = s R a + bruit`), car il faut une vérité terrain
pour mesurer « s et R retrouvés ».

Commandes (Windows, gcc 15.2 MinGW) :

```
python plato\make_kvq.py 64 128 256
gcc -O2 -DD=<D> -o plato_D<D>.exe plato\c\xp_plato_d128.c -lm
KVQFILE=%TEMP%\plato_kvq_D<D>.bin plato_D<D>.exe
```

## Résultats mesurés (stdout réel)

| D | N | s fit (true 1.85) | orth_err | cos(adjoint) | control (sans adjoint) | retrieval agree | bornes violées | RESULT |
|---|---|---|---|---|---|---|---|---|
| 64 | 4096 | 1.84983 | 3.73e-13 | **0.999991** | -0.20369 | 1 | 0 | PASS |
| 128 | 4096 | 1.85009 | 1.92e-12 | **0.999991** | -0.23641 | 1 | 0 | PASS |
| 256 | 4096 | 1.84997 | 9.56e-12 | **0.999993** | -0.02974 | 1 | 0 | PASS |

Valeur transférée (cos avec la vraie) : 0.999989 / 0.999992 / 0.999991.

Non-régression du mode synthétique par défaut (sans KVQFILE, N=262144, D=128) :
`s=1.85000`, orth_err 1.92e-12, cos 0.999992, retrieval agree, 0 viol, PASS.

## Lecture

- **TRUE (mesuré) :** sur de vraies K/V/Q, à D=64, 128 et 256, le fit Procrustes retrouve
  s à < 2e-4 de 1.85 et l'alignement de requête à cos > 0.9999 - le critère de M-06
  (cos > 0.99) est dépassé d'un ordre de grandeur aux trois dimensions.
- **TRUE :** le contrôle sans adjoint a un cos proche de 0 (voire négatif) : c'est bien
  l'identité adjointe `<qB, sRk> = <sR^T qB, k>` qui fait fonctionner le transfert, pas
  une coïncidence de la requête.
- **Limite :** la transformée receiver reste simulée avec un ground truth connu ; on ne
  mesure pas une « vraie » relation entre deux modèles. Ce qui est prouvé : le fit tient
  sur la distribution réelle des K/V/Q (non gaussienne, corrélée) et à D ≠ 128.

Risque résiduel : un seul modèle (Qwen2.5-0.5B), une seule couche (L0), un seul texte ;
le coût de build à D=256 (6.6 s vs 0.7 s à D=128) est mesuré mais non optimisé.
