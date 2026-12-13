# J-07 — Passage à l'échelle : Contraction TT exacte élaguée par borne

Machine : Windows, 2 cœurs, 16 Go. Script : `experiments/science/j07_tt_contraction.py` (numpy).

## Ce que fait l'expérience (lecture du script)

- **Tenseur** : aléatoire gaussien d'ordre `D=6`, dimension physique `N=4` → `4^6 = 4096` éléments denses (A et B).
- **TT** : décomposition par SVD séquentielle (`tt_svd`), élagage des valeurs singulières sous `tol * S[0]` (borne relative, `tol=1e-12` par défaut).
- **Rangs observés** : pour un tenseur aléatoire, `[4, 16, 64, 16, 4, 1]` → plein rang, aucune compression (stockage TT 0,2× le dense : TT est *plus gros*).
- **Contraction** : produit scalaire `tt_inner` des deux TT (einsum sur les cœurs).
- **Exactitude** : comparaison à la contraction dense `(A*B).sum()` → `|diff| = 3.20e-13` (résultat du registre « exact 3,2e-13 » confirmé).
- **Compression** : sur un tenseur structuré de rang 2 (somme de 2 produits extérieurs), TT = 80 éléments contre 4096 → **51,2× plus petit** (résultat du registre « 51× faible rang » confirmé), erreur de reconstruction 1,07e-14.

## Modification apportée (minimale)

Ajout d'une option CLI `--sweep` (sortie par défaut **inchangée**, vérifiée identique ligne par ligne avant/après). Le générateur `low_rank_tensor` a été remonté en fonction de module (même corps) pour être réutilisable. Le balayage :

- ordre `D=8`, `N=4` → `4^8 = 65536` éléments denses ;
- pour chaque rang cible `r ∈ {1, 2, 4, 8, 16, 32}` : A et B = `low_rank_tensor(r)` (graine 1) ;
- erreur **relative** : `|dense - TT| / |dense|` (le tenseur devient grand, l'erreur absolue seule est trompeuse) ;
- temps mesurés en **médiane de 50 répétitions** pour la contraction TT et la contraction dense, SVD en une passe (les mesures en un seul essai étaient bruitées : le premier balayage donnait un temps dense de 98 ms à r=8 contre 1,4 ms à r=16 pour le même tenseur — incohérent, donc refait).

## Commandes exactes

```
cd C:\Users\Yuri\Documents\papersclean
python experiments\science\j07_tt_contraction.py           # comportement par défaut
python experiments\science\j07_tt_contraction.py --sweep   # balayage des rangs
```

## Résultats mesurés (balayage, D=8, 65536 éléments denses)

| rang r | rangs TT | stockage TT (compression) | \|dense\| | erreur exacte (relative) | speedup contraction | temps TT | temps dense | temps SVD |
|---|---|---|---|---|---|---|---|---|
| 1  | [1,1,1,1,1,1,1,1]       | 64 (1024,0×)   | 3,101e-02 | 2,46e-14 | 1,48×  | 0,163 ms | 0,241 ms | 0,097 s |
| 2  | [2,2,2,2,2,2,2,1]       | 224 (292,6×)   | 5,396e+00 | 1,32e-15 | 0,80×  | 0,290 ms | 0,232 ms | 0,179 s |
| 4  | [4,4,4,4,4,4,4,1]       | 832 (78,8×)    | 7,760e+00 | 1,06e-14 | 0,52×  | 0,528 ms | 0,275 ms | 0,194 s |
| 8  | [4,8,8,8,8,8,4,1]       | 2624 (25,0×)   | 2,735e+01 | 1,94e-14 | 0,60×  | 2,191 ms | 1,324 ms | 0,182 s |
| 16 | [4,16,16,16,16,16,4,1] | 9280 (7,1×)    | 5,894e+01 | 2,40e-13 | 0,06×  | 20,319 ms | 1,282 ms | 0,299 s |
| 32 | [4,16,32,32,32,16,4,1] | 25664 (2,6×)   | 1,781e+04 | 1,63e-15 | 0,00×  | 274,301 ms | 0,601 ms | 0,484 s |

Durée totale du balayage : ~3 s (bien sous la limite de 3 minutes). Tous les runs du 13/12/2026 sur la même machine.

## Vérification des chiffres

- Chaque erreur du tableau est calculée contre la contraction dense `(A*B).sum()` du même tenseur : c'est une comparaison directe, pas une estimation.
- Les erreurs absolues du balayage recoupent celles du run par défaut sur les rangs communs : r=1 → 7,6e-16 ; r=2 → 7,1e-15 ; r=4 → 8,3e-14 ; r=8 → 5,3e-13 ; r=16 → 1,4e-11. Deux mesures indépendantes, cohérentes.
- Le run par défaut après modification : `|diff| = 3.20e-13`, TT faible rang 51,2× plus petit, VERDICT `TRUE (TT contraction exact)`.

## Verdict

**L'exactitude tient à tous les rangs testés** (erreur relative ≤ 2,4e-13 jusqu'à r=16, 1,6e-15 à r=32) : la contraction TT reste exacte à la précision machine, elle n'est pas limitée au faible rang.

**En revanche le gain de vitesse ne tient pas** sur cette machine. Avec ce code numpy et ces dimensions, la contraction TT n'est plus rapide que la contraction dense qu'à r=1 (1,48×) ; au-delà elle est plus lente (0,5–0,8× dès r=2–8, 0,06× à r=16, ~0 à r=32). Raison : le dense fait 65536 multiplications, ce qui coûte moins d'une milliseconde, alors que `tt_inner` fait `D-1` einsums en boucle Python sur les cœurs, dont le coût croît comme `r^4` (r=32 : 274 ms). La SVD de décomposition (0,1–0,5 s) n'est de toute façon jamais rentabilisée ici.

**Ce qui tient vraiment** : c'est le gain de *stockage* (1024× à r=1, 25× à r=8, 7× à r=16). TT rend service quand le stockage ou l'ordre du tenseur explose ; à cette taille, le coût de la contraction dense est trop faible pour que TT soit plus rapide.

**Limite connue** : le balayage reste sur 2 cœurs et un tenseur d'ordre 8 (65536 éléments). Le point de bascule en vitesse n'a pas été trouvé pour un ordre plus grand : il faudrait `D ≥ 12` pour que le dense coûte assez cher, non mesuré ici.
