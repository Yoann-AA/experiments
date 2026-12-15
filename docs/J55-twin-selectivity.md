# J-55 XENO-TWIN-SELECTIVITY - max exact d'un ratio de deux formes bilineaires, elague

**Date:** 2026-12-15 · **Script:** `science/j55_twin_selectivity.py` · **Run local** (numpy, 2 coeurs).

## Methode

`lambda* = max_t <Qon, Kt> / (<Qoff, Kt> + c0)`, c0 > 0 tel que le denominateur soit strictement positif (hypothese du theoreme de Dinkelbach). Dinkelbach : `lambda_{k+1} = f(t*_k)` ou `t*_k = argmax_t <Qon - lambda_k Qoff, Kt> - lambda_k c0`. Le probleme interne est **lineaire** en Kt, donc les bornes duales du corpus (box + ball par bloc de 256) l'elaguent exactement. N = 1M cles en 256 clusters (page structure), D = 64.

## Resultats mesures (stdout)

| grandeur | valeur |
|---|---|
| c0 (positivite) | 16.032 = -min off + 1 |
| lambda* force brute | 2.691472056149 (argmax t=1037742) |
| lambda* Dinkelbach elague | **2.691472056149** - diff **0.00e+00** |
| iterations | 4 (dont 2 de certification) |
| blocs ouverts | 5186 / 16384 possibles (31.65 %) |
| temps elague vs 1 passe complete | 510.2 ms vs 1348.6 ms -> **x10.6** (vs 4 passes completes) |

## Claims TRUE / FALSE

- **TRUE (mesure)** : le lambda final egale l'optimum global a 0 ulp pres - l'optimalite de Dinkelbach avec elagage exact tient sur 1M cles.
- **TRUE (mesure)** : le speedup est reel (x10.6 contre 4 passes completes), contrairement aux experiences M-08/N-05 ou la borne coutait plus qu'elle ne rapportait : ici l'argmax interne est lineaire et la borne est amortie par les iterations.
- **TRUE (mesure, negatif)** : sans l'hypothese de positivite du denominateur (c0=1 avec Qoff d'echelle 0.5 traversant zero), Dinkelbach ne converge pas - cycle de periode 2 entre 4.3856 et -0.5034, RESULT FAIL. L'hypothese n'est pas cosmetique.
- **Limite** : 1 instance (1M cles, 256 clusters), un seul couple (Qon, Qoff) ; le taux d'ouverture depend de la structure en clusters.

**Preuve CI** (run 49554420308, docs/bench/actions/j55_twin_selectivity.txt) : lambda = 2.691472056149 identique au local (0 ulp), 4 iterations, 5186/16384 blocs, x12.8 sur le runner (x10.6 local) - le gain est reel sur les deux machines, seul son montant varie.
