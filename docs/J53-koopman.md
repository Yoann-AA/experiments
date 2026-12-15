# J-53 XENO-LORENZ96-KOOPMAN - operateur de Koopman d'un systeme chaotique, sans PDE a l'inference

**Date:** 2026-12-15 · **Script:** `science/j53_koopman_l96.py` · **Run local** (numpy, 2 coeurs).

## Methode

Lorenz-96 (n=40, F=8, RK4 dt=0.01) integre 5000 pas ; EDMD ajuste un operateur lineaire K sur le dictionnaire polynomial `Psi(x) = [x, 1, x_i x_j (i<=j)]` (861 observables, 3000 paires) par moindres carres. La prediction en boucle fermee n'utilise QUE des produits matrice-vecteur `K @ Psi(x)` - **zero appel PDE a l'inference** - et est notee par le cosinus a la trajectoire vraie sur 20 pas, contre une baseline de persistance.

## Resultats mesures

| pas | cos Koopman | erreur rel. | cos persistance |
|---|---|---|---|
| 1 | 1.0000 | 0.0000 | 0.9990 |
| 5 | 1.0000 | 0.0001 | 0.9752 |
| 10 | 1.0000 | 0.0034 | 0.8961 |
| 20 | 0.9570 | 0.2978 | 0.5878 |

Moyenne sur 20 pas : **Koopman 0.9960** vs persistance 0.8499 ; Koopman n'est jamais moins bon.
Cout par pas (moyenne sur 50 x 20 pas) : **PDE 0.806 ms vs Koopman 0.797 ms (x1.0)**.

## Claims

- **TRUE (mesure)** : la prediction en boucle fermee bat la persistance sur tout l'horizon et garde cos > 0.95 a 20 pas, sans aucun appel PDE.
- **FALSE** : « le pas Koopman est plus rapide que le PDE » - a n=40 le RHS de Lorenz-96 est bon marche (4 evaluations de 40 dimensions) alors que le produit dense 861x861 coute autant : x1.0, pas de gain. **Nuance CI (run `49552317343`, `docs/bench/actions/j53_koopman_l96.txt`)** : sur le runner, le meme code donne 0.072 ms (Koopman) contre 0.117 ms (PDE), soit **x1.6 plus rapide** - le ratio depend de la machine (cache, AVX), et le cosinus est identique (0.9570 au pas 20, moyenne 0.9960). Le gain n'est donc pas garanti : il est de 1.0x a 1.6x selon le silicium.
- **FALSE** : « la prediction reste stable hors horizon » - la boucle diverge (overflow observe avant correction de la boucle de timing) : c'est le chaos, pas un bug de fit.
- **Limite** : un seul seed, un seul horizon, dictionnaire quadratique non normalise ; le cout de fit (15 s) n'est pas compte dans le pas d'inference.

## Comparaison au monographe

Le monographe (XENO-LORENZ96-KOOPMAN) revendique Cos = 0.8738 sur 20 pas a 63D avec 1M etats et un gain de vitesse. Ici : cos moyen 0.9960 sur 20 pas (n=40, dictionnaire 861), mais **aucun gain de vitesse** (x1.0) - l'exactitude se reproduit, le speedup non, et c'est documente.
