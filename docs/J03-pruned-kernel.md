# J-03 · N-05 : noyau élagué matérialisé (blocs fermés réellement sautés, temps mesuré)

Suite de `J03-dual-bound.md` et `M08-j03-dual-bound.md`, dont la limite était : « l'élagage n'est
pas matérialisé dans un noyau ; un vrai kernel devrait sauter les blocs fermés ». C'est fait et
mesuré ici.

Machine : Windows 10, 2 cœurs (4 processeurs logiques), Python 3.10.4, numpy 2.2.6, machine
partagée et chargée pendant les mesures. Les temps absolus varient d'un facteur ~2 entre deux runs du même
code : seul le classement à l'intérieur d'un même run est interprétable.

## 1. Ce qui est mesuré

Les deux rapports précédents élaguent en mettant à zéro les blocs fermés **après** avoir calculé
tous les scores. `science/j03_pruned_kernel.py` matérialise l'élagage : borne par bloc → masque →
somme softmax sur les seules clés des blocs ouverts. Une clé d'un bloc fermé n'est jamais touchée
(aucun produit scalaire, aucune exponentielle, aucun accès à V).

Règle inchangée : ouvrir un bloc si `exp(ub − s_max)·(B + ‖v_bloc‖₁) > δ`, avec δ = 1e-2.

**Référence de `s_max`.** Le noyau ne peut pas connaître `s_max` sans évaluer toutes les clés.
Partir de `s_max = max(ub)` (≥ vrai max, valide) a été essayé et **rejeté** : la borne étant lâche,
`max(ub)` écrase la masse réelle et le noyau n'ouvre que 0.1 % des blocs pour une erreur relative
de 27.7 (d = 16, B = 8, balle). Le noyau retenu raffine : il part de `max(ub)`, évalue les blocs qui passent, abaisse
`s_max` au max réel des scores ouverts, et recommence. À convergence, tout bloc fermé vérifie
`ub ≤ s_max + log(δ/(B+‖v‖₁)) < s_max`, donc `s_max` est le max global et le masque final est
**exactement** celui de la règle publiée. L'ensemble *évalué* est l'union des passes, un
sur-ensemble du masque final : le raffinement ne peut qu'ouvrir plus de blocs, jamais moins.

**Bornes** : celles de `j03_xpv4_factorized.py`, importées telles quelles (`ellipsoid_bound` et la
formule balle), aucune formule réécrite. Une variante de calcul contigu (`reduceat`) a été essayée
et mesurée plus lente (ex. d=64, B=8 : 294 ms contre 124 ms pour la balle, min sur 5×20 appels) :
la borne du script est conservée.

## 2. Commandes exactes

```powershell
cd experiments
python science/j03_pruned_kernel.py        # 3 répétitions × 20 appels
python science/j03_pruned_kernel.py 3 40   # run canonique rapporté ci-dessous
```

Chaque répétition chronomètre 40 appels en boucle (`perf_counter`) ; les variantes sont entrelacées
(bruteforce, balle, ellipsoïde, borne balle seule, borne ellipsoïde seule) et les données
(q, K, V) sont générées une fois par cellule puis partagées par toutes les variantes. Les chiffres
sont la médiane et [min–max] des 3 répétitions.

Contrôles automatiques : à δ = 0 le noyau redonne le bruteforce à 1e-10 près et la sortie égale la
référence masquée à 1e-12 (`checks()`, cellules d = 16/B = 8 et d = 64/B = 16) ; le masque final
égale le masque publié par assertion dans chacune des 6 cellules mesurées. Tous OK.

## 3. Temps mesurés (run canonique, 3×40 appels)

ms par appel, médiane [min–max] ; ×n = rapport à la médiane du bruteforce de la même cellule.

| d | B | bruteforce | balle élaguée | ellipsoïde élaguée |
|---|---|---|---|---|
| 16 | 8 | 16.50 [12.97–22.83] | 139.18 [124.26–151.98] ×8.4 | 129.28 [82.07–130.33] ×7.8 |
| 16 | 16 | 14.58 [13.17–15.83] | 131.62 [119.02–137.84] ×9.0 | 122.54 [107.38–128.24] ×8.4 |
| 32 | 8 | 26.46 [12.49–33.21] | 269.62 [138.40–419.52] ×10.2 | 178.79 [149.38–301.17] ×6.8 |
| 32 | 16 | 15.08 [13.41–16.51] | 172.14 [156.84–192.53] ×11.4 | 134.46 [132.52–150.16] ×8.9 |
| 64 | 8 | 20.37 [16.87–28.35] | 337.42 [322.32–403.76] ×16.6 | 289.48 [273.94–299.49] ×14.2 |
| 64 | 16 | 20.82 [20.41–49.94] | 325.31 [276.18–615.68] ×15.6 | 317.25 [294.07–340.13] ×15.2 |

Diagnostic : coût de la **borne seule** (sans scores ni softmax), même run.

| d | B | borne balle | borne ellipsoïde |
|---|---|---|---|
| 16 | 8 | 69.39 [35.03–81.62] | 46.50 [29.49–47.43] |
| 16 | 16 | 70.90 [65.86–76.60] | 42.51 [39.74–42.70] |
| 32 | 8 | 89.35 [80.68–211.29] | 60.80 [48.54–138.45] |
| 32 | 16 | 70.96 [69.98–96.03] | 44.96 [44.52–45.51] |
| 64 | 8 | 189.13 [126.04–193.15] | 105.25 [80.05–153.89] |
| 64 | 16 | 266.02 [146.39–288.25] | 118.10 [79.08–198.61] |

Quatre runs complets du code final (un protocole 3×10, un 3×20, deux 3×40) donnent des médianes
absolues qui diffèrent d'un facteur ~2 pour la même cellule, mais le bruteforce est le plus rapide
dans les 24 cellules des 4 runs (48 comparaisons sur 48) ; le rapport élagué/brute varie de ×3.9
à ×26.6 selon cellule et run.

## 4. Sortie et élagage (déterministe, identique dans tous les runs)

| d | B | faux nég. | balle : évalués | balle : ouverts | ell : évalués | ell : ouverts | err balle | err ell |
|---|---|---|---|---|---|---|---|---|
| 16 | 8 | 0 | 93.7 % | 93.0 % | 76.1 % | 76.1 % | 4.77e-05 | 5.96e-04 |
| 16 | 16 | 0 | 93.8 % | 93.7 % | 91.7 % | 91.7 % | 1.34e-06 | 8.22e-05 |
| 32 | 8 | 0 | 94.5 % | 93.9 % | 72.1 % | 72.1 % | 2.02e-06 | 7.05e-04 |
| 32 | 16 | 0 | 96.2 % | 93.9 % | 92.7 % | 92.7 % | 1.99e-06 | 5.04e-05 |
| 64 | 8 | 0 | 100.0 % | 93.9 % | 68.3 % | 68.3 % | 4.24e-07 | 6.04e-04 |
| 64 | 16 | 0 | 100.0 % | 95.0 % | 93.8 % | 86.7 % | 3.82e-07 | 5.52e-05 |

- « évalués » = blocs dont les scores ont été calculés (union des passes) / blocs ;
  « ouverts » = masque final / blocs ; « err » = erreur relative L2 de la sortie du noyau contre le
  bruteforce, même définition que `J03-dual-bound.md`.
- Les 12 erreurs et les 12 taux d'ouverture reproduisent **exactement** la table δ = 1e-2 de
  `J03-dual-bound.md` (graine 0) : le noyau matérialisé sort la même chose que l'élagage hors ligne.
- Le masque final égale le masque publié dans les 6 cellules (vérifié par assertion).

## 5. Claims TRUE / FALSE

- **TRUE** : le noyau saute réellement les blocs fermés (aucune clé fermée n'est lue) et sa sortie
  est identique à la règle d'élagage publiée : 0 faux négatif, masque final identique, erreurs
  identiques à `J03-dual-bound.md`.
- **TRUE** : l'élagage matérialisé est **plus lent** que le bruteforce dans toutes les cellules
  mesurées : ×6.8 à ×16.6 (médianes du run canonique), ×3.9 à ×26.6 sur les 4 runs. Aucun gain.
- **TRUE** : la borne seule coûte déjà 2.3 à 12.8× le bruteforce complet (médianes du run
  canonique) ; tout élagage qui doit calculer la borne est donc perdant ici, quel que soit le coût
  du reste.
- **TRUE** : à d = 64, B = 8 et 16, la balle évalue 100 % des blocs (le raffinement ouvre tout)
  alors que le masque final n'en garde que 93.9 % / 95.0 % : le noyau n'y saute rien du tout.
- **TRUE** : l'ellipsoïde ouvre moins de blocs que la balle dans les 6 cellules (68.3–92.7 %
  contre 93.0–95.0 %) et son erreur relative est plus grande dans les 6 cellules (max 7.05e-04
  contre 4.77e-05 pour la balle).
- **FALSE** : « l'élagage matériel donne un gain de vitesse ». Mesuré : jamais, ×3.9 au mieux
  sur les 4 runs.
- **FALSE** : « le raffinement n'évalue que le masque final ». Faux pour la balle : jusqu'à
  100 % évalué contre 93.9 % ouvert (d = 64, B = 8). Vrai pour l'ellipsoïde dans les 6 cellules.
- **FALSE / non établi** : « l'ellipsoïde est plus rapide que la balle parce qu'il élague plus ».
  Le run canonique donne ell < balle dans 6/6 cellules, mais les trois autres runs inversent
  1, 2 et 3 cellules sur 6 : l'écart est du même ordre que le bruit machine, alors que l'écart
  d'élagage, lui, est net.

## 6. Verdict

L'élagage est matérialisé et exact, mais **il ne paie pas en Python/numpy** : le noyau élagué est
3.9 à 26.6× plus lent que le bruteforce. La raison est mesurée : la borne par bloc coûte à elle seule
2.3 à 12.8× le bruteforce complet, et le gain possible est de toute façon plafonné par le taux
d'ouverture (68–95 % des blocs restent ouverts, donc l'essentiel des produits scalaires est
toujours fait). Même un élagage parfait ne compenserait pas le coût de la borne.

## 7. Non vérifié / risque résiduel

- Machine chargée : les temps absolus ne sont pas des temps au repos ; le classement intra-run
  est stable sur 4 runs, les ratios individuels ne le sont pas à ±2.
- Une seule graine, T = 65536, δ = 1e-2, blocs B = 8/16 : c'est le régime où l'élagage est le plus
  fort mesuré jusqu'ici (δ = 1e-4 élague encore moins). Avec des bornes plus serrées ou des blocs
  plus petits, le taux d'ouverture baisserait, mais le coût de la borne ne baisserait pas : la
  conclusion resterait la même, elle ne s'inverserait pas.
- Les statistiques de blocs sont recalculées à chaque appel. Les amortir sur K fixe n'a pas été
  mesuré : pour la balle la borne deviendrait O(nblocs·d), mais la copie des clés ouvertes (le
  `gather`) coûte déjà l'ordre du produit scalaire économisé à 94 % d'ouverture ; pour
  l'ellipsoïde la borne reste O(T·d) même avec les matrices A_b précalculées (nblocs·d² > T·d à
  d = 64). Un noyau compilé (C/GPU) qui évite la copie pourrait gagner quelques pourcents au
  mieux ; aucune mesure ne le montre.
- Aucune comparaison à une bibliothèque d'attention optimisée (pas de BLAS fusionné, pas de
  flash-attention) : le bruteforce de référence est le même numpy que le noyau, ce qui est le
  cadre demandé, mais les deux seraient plus rapides en code compilé.
