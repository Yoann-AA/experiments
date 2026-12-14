# M46 — J-36 : la jauge canonique est-elle vraiment incomplète ?

Extension de l'expérience J-36 (`docs/goal/J-36-spec.md`) : comparaison de trois jauges sur
plusieurs familles de formes, avec l'erreur audio mesurée `E = ||x_true - x_recon||₂ / ||x_true||₂`.

- Script : `experiments/science/j36_hear_the_drum.py` (numpy + stdlib seulement)
- Machine : Windows, Python 3.10.4, numpy 2.2.6, 4 processeurs logiques, 16 Go de RAM
- Date : 2026-12-14
- Registre de départ : « jauge partielle, E 1.32 vs 0.89 »

## Commandes exactes

```powershell
cd C:\Users\Yuri\Documents\papersclean

# 1) chemin par defaut (inchange)
python experiments\science\j36_hear_the_drum.py

# 2) extension (option CLI)
python experiments\science\j36_hear_the_drum.py --gauges
```

Vérification que le défaut est inchangé (sortie capturée avant et après l'édition, même commande) :

```powershell
python experiments\science\j36_hear_the_drum.py > "$env:TEMP\j36_before.txt"   # avant edition
python experiments\science\j36_hear_the_drum.py > "$env:TEMP\j36_after.txt"    # apres edition
Compare-Object (Get-Content "$env:TEMP\j36_before.txt") (Get-Content "$env:TEMP\j36_after.txt")
(Get-FileHash "$env:TEMP\j36_before.txt").Hash
(Get-FileHash "$env:TEMP\j36_after.txt").Hash
```

Résultat mesuré : aucune différence (`IDENTIQUE`), et le même SHA-256
`70E91E0DB9DFE11C23E5CE8D58B624323A46F4931232660FFE2AB1F17D9AA83D` pour les deux fichiers.
Le run par défaut reproduit aussi les valeurs du registre : `E unconstrained = 1.316639`,
`E gauge-fixed = 0.893904`.

## Méthode

Trois jauges, appliquées à chaque entrée de la bibliothèque avant la moyenne a posteriori
(les poids `w` du posterior sont inchangés d'une jauge à l'autre) :

| jauge | définition | code |
|---|---|---|
| `canon` (a) | jauge canonique actuelle : `b2 = 0`, `a2 ≥ 0` (rotation par `φ = -½·atan2(b2,a2)`) | `canonical()` |
| `orbit` (b) | moyennage sur l'orbite O(2) complète : moyenne des 16 rotations équidistantes | `gauge_orbit()` |
| `canon2` (c) | `canon` puis l'ambiguïté résiduelle `θ → θ+π` fixée par `a3 ≥ 0` | `gauge_canonical2()` |

La rotation `θ → θ+π` laisse `(a2,b2)` inchangé et change le signe de `(a3,b3)` : le spectre est
invariant sous cette rotation, donc une jauge est incomplète tant qu'elle ne fixe pas ce signe.

Quatre familles de formes (8 formes × 16 rotations = 128 entrées, 20 réalisations de bruit par
famille, même bruit pour toutes les jauges) :

| famille | query (a2, b2, a3, b3) | coefficients nuls | plage des décoy |
|---|---|---|---|
| `spec` | (0.057, -0.031, 0.041, 0.026) | — | [-0.06, 0.06] |
| `2fold` | (0.057, -0.031, 0, 0) | a3, b3 | [-0.06, 0.06] |
| `3fold` | (0, 0, 0.041, 0.026) | a2, b2 | [-0.06, 0.06] |
| `wide` | (0.057, -0.031, 0.041, 0.026) | — | [-0.09, 0.09] |

(`wide` est borné à 0.09 : `1 + 4·0.09 < 1.4`, donc aucune forme n'est coupée par la boîte du
maillage ; le script le vérifie par un `assert` sur chaque forme.)

## Diagnostic direct de la jauge : étalement intra-orbite

Distance maximale entre les images des 16 rotations d'une même forme (query), c'est-à-dire
l'ambiguïté qui reste dans la jauge. 0 = jauge complète au sens du quotient.

| jauge | spec | 2fold | 3fold | wide |
|---|---|---|---|---|
| `canon` | 0.0971 | 0.0000 | 0.0971 | 0.0971 |
| `orbit` | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| `canon2` | 0.0000 | 0.0000 | **0.0952** | 0.0000 |

Vérifié aussi à la main sur la query : `canonical` renvoie exactement **2** valeurs distinctes
(8 rotations chacune), `(0.064885, 0, -0.012409, -0.046936)` et `(0.064885, 0, +0.012409, +0.046936)`,
d'étalement `0.0971 = 2·|(a3,b3)|` (car `2·0.048549 = 0.097097`), et leur moyenne vaut
`(0.064885, 0, 0, 0)` : le moyennage sur l'orbite annule encore le terme 3-fold.

## Résultats

`E` = erreur audio relative, moyenne et maximum sur 20 réalisations de bruit. `temps` = durée
mesurée d'un bras complet (construction des images de jauge + 20 reconstructions `eigvalsh`),
en secondes, sur cette machine.

| famille | jauge | E moyen | E max | temps (s) |
|---|---|---|---|---|
| spec | canon | 0.8545 | 0.8993 | 82.5 |
| spec | orbit | 1.3166 | 1.3166 | 144.8 |
| spec | canon2 | **0.6947** | 0.9383 | 86.0 |
| 2fold | canon | 0.5941 | 1.0541 | 55.1 |
| 2fold | orbit | 1.3555 | 1.3555 | 46.4 |
| 2fold | canon2 | 0.5941 | 1.0541 | 39.9 |
| 3fold | canon | 0.8022 | 0.8022 | 43.6 |
| 3fold | orbit | 0.8022 | 0.8022 | 40.0 |
| 3fold | canon2 | **0.6423** | 0.6865 | 45.0 |
| wide | canon | 0.8475 | 0.9720 | 67.3 |
| wide | orbit | 1.3166 | 1.3166 | 58.1 |
| wide | canon2 | **0.6486** | 0.9560 | 65.7 |

Références mesurées à chaque run :

| famille | plancher bruit (synthèse depuis λq) | jauge parfaite (δ sur la forme vraie) | oracle entrée 0 | masse moyenne sur l'orbite |
|---|---|---|---|---|
| spec | 1.0934 | 0.1917 | 0.0e+00 | 0.1330 |
| 2fold | 1.0696 | 0.1719 | 0.0e+00 | 0.1348 |
| 3fold | 1.0540 | **0.0000** (dégénéré) | 0.0e+00 | 0.1246 |
| wide | 1.0934 | 0.1917 | 0.0e+00 | 0.1502 |

- `oracle entrée 0` vaut 0 par construction (query = entrée 0) : ce n'est pas un plancher utile.
- `jauge parfaite` en 3fold vaut 0.0000 parce que `canonical` est l'identité quand `a2=b2=0` :
  cette référence ne dit rien de la qualité de la jauge dans ce cas.
- La masse a posteriori sur l'orbite est faible (~0.13) dans toutes les familles, comme dans le
  run principal (médiane 0.1406) : les décoy pèsent autant que la vraie forme.

Sortie brute du run (verbatim) :

```
=== J-36 extension: gauges x familles de formes ===
library 8 shapes x 16 rotations = 128 entries; 20 bruit seeds; E = ||x_true-x_recon|| / ||x_true||
--- famille spec: query (0.057, -0.031, 0.041, 0.026), 8 formes x 16 rotations, bibliotheque 336.7 s
    jauge      E moy    E med    E max  temps s  etalement  amp moy   masse
    canon     0.8545   0.8725   0.8993     82.5     0.0971  0.06488  0.1330
    orbit     1.3166   1.3166   1.3166    144.8     0.0000  0.00000  0.1330
    canon2    0.6947   0.6652   0.9383     86.0     0.0000  0.06488  0.1330
    refs    plancher bruit 1.0934 | jauge parfaite (delta sur la forme vraie) 0.1917 | oracle entree 0 0.0e+00
--- famille 2fold: query (0.057, -0.031, 0.0, 0.0), 8 formes x 16 rotations, bibliotheque 371.6 s
    jauge      E moy    E med    E max  temps s  etalement  amp moy   masse
    canon     0.5941   0.5081   1.0541     55.1     0.0000  0.06488  0.1348
    orbit     1.3555   1.3555   1.3555     46.4     0.0000  0.00000  0.1348
    canon2    0.5941   0.5081   1.0541     39.9     0.0000  0.06488  0.1348
    refs    plancher bruit 1.0696 | jauge parfaite (delta sur la forme vraie) 0.1719 | oracle entree 0 0.0e+00
--- famille 3fold: query (0.0, 0.0, 0.041, 0.026), 8 formes x 16 rotations, bibliotheque 343.0 s
    jauge      E moy    E med    E max  temps s  etalement  amp moy   masse
    canon     0.8022   0.8022   0.8022     43.6     0.0971  0.00000  0.1246
    orbit     0.8022   0.8022   0.8022     40.0     0.0000  0.00000  0.1246
    canon2    0.6423   0.6635   0.6865     45.0     0.0952  0.00000  0.1246
    refs    plancher bruit 1.0540 | jauge parfaite (delta sur la forme vraie) 0.0000 | oracle entree 0 0.0e+00
--- famille wide: query (0.057, -0.031, 0.041, 0.026), 8 formes x 16 rotations, bibliotheque 515.2 s
    jauge      E moy    E med    E max  temps s  etalement  amp moy   masse
    canon     0.8475   0.8452   0.9720     67.3     0.0971  0.06488  0.1502
    orbit     1.3166   1.3166   1.3166     58.1     0.0000  0.00000  0.1502
    canon2    0.6486   0.7445   0.9560     65.7     0.0000  0.06488  0.1502
    refs    plancher bruit 1.0934 | jauge parfaite (delta sur la forme vraie) 0.1917 | oracle entree 0 0.0e+00
--- resume E moyen ---
    spec   canon 0.8545  orbit 1.3166  canon2 0.6947
    2fold  canon 0.5941  orbit 1.3555  canon2 0.5941
    3fold  canon 0.8022  orbit 0.8022  canon2 0.6423
    wide   canon 0.8475  orbit 1.3166  canon2 0.6486
```

## Verdict

**Oui, la jauge canonique est incomplète** : elle ne fixe que la phase du terme 2-fold, pas le
signe du terme 3-fold. Preuves mesurées :

1. **Ambiguïté résiduelle** : sur la query, `canon` envoie les 16 rotations sur 2 points
   (étalement 0.0971 = 2·|(a3,b3)|), et leur moyenne annule le 3-fold. Quand `a3=b3=0`
   (famille `2fold`), l'étalement est 0 et `canon` = `canon2` exactement (E 0.5941 et E max 1.0541
   identiques) : l'incomplétude vient bien du terme 3-fold.
2. **Compléter la jauge améliore E** dans 3 familles sur 4 (E moyen) : `spec` 0.8545 → 0.6947
   (−18.7 %), `3fold` 0.8022 → 0.6423 (−19.9 %), `wide` 0.8475 → 0.6486 (−23.5 %), et `2fold`
   inchangé (0.5941 = 0.5941). Le gain n'est pas uniforme : en `spec`, E max se dégrade
   (0.8993 → 0.9383), alors qu'il s'améliore en `3fold` (0.8022 → 0.6865) et `wide` (0.9720 → 0.9560).
3. **Le moyennage O(2) est le pire** dans 3 familles sur 4 : E moyen 1.3166 (`spec`), 1.3555
   (`2fold`), 1.3166 (`wide`), contre 0.5941–0.8545 pour `canon` et 0.5941–0.6947 pour `canon2`.
   Il reste au-dessus du plancher de bruit (1.0540–1.0934) : l'annulation des coefficients détruit
   l'information de forme (amplitude moyenne (a2,b2) = 0.00000 contre 0.06488 pour la query).
   En `3fold` il est égal à `canon` (0.8022 = 0.8022) : là `canon` est l'identité (`a2=b2=0`),
   donc les deux jauges coïncident. C'est une vérification de cohérence, pas un résultat indépendant.
4. **Mais `canon2` n'est pas complète non plus quand `a2=b2=0`** : en `3fold` l'étalement reste
   0.0952 (8 points distincts, le signe de `a3` ne fixe que l'ambiguïté `π`). La phase canonique
   est indéfinie dans ce cas, et E max (0.6865) y est plafonné.
5. **Les écarts de temps entre jauges ne sont pas imputables aux jauges** : le calcul de la jauge
   pour 128 entrées coûte, mesuré séparément, 24.8 ms (`canon`), 339.9 ms (`orbit`, 16 rotations
   par entrée) et 26.5 ms (`canon2`), soit au plus 0.85 % des 40–145 s d'un bras (0.06 % pour
   `canon`), dominés par les 20 `eigvalsh` 65×65. Les temps du tableau varient donc avec la charge
   de la machine.

Bilan : `E orbit` (1.32) > `E canon` (0.85) > `E canon2` (0.69) pour la famille de référence ;
la jauge canonique est partielle mais le moyennage O(2) non contraint est clairement pire, et la
jauge complétée est la meilleure des trois.

## Limites (mesurées ou non testées)

- Familles à échelle réduite : 8 formes × 16 rotations = 128 entrées, 10 valeurs propres
  (le papier annonce N = 2^20 et 32 valeurs propres) : aucun chiffre du papier (temps 738.58 ms /
  1.89 ms, 13.098 %, N_eff = 1701.1, −0.0891 / −0.1311) n'est testé ici.
- Solver 65×65 : λ1 du disque = 5.56678 contre 5.78319 analytique (3.742 % d'erreur), biais de
  discrétisation connu ; les comparaisons entre jauges reposent sur les mêmes spectres, donc ce
  biais est commun.
- La famille `spec` de l'extension réutilise la même distribution que le run principal mais un
  tirage indépendant (`SEED + 100 + indice`), donc `E canon` (moyenne 0.8545, médiane 0.8725) n'est
  pas la médiane 0.8939 du run principal ; `E orbit` = 1.3166 coïncide exactement parce que la
  moyenne d'orbite est le disque et que l'audio ne dépend que de la query et du bruit.
- La masse a posteriori reste faible (~0.13) : les chiffres mesurent une situation de forte
  ambiguïté a posteriori, pas une jauge isolée du reste du pipeline.
- Aucune mesure sur `N_SEEDS_EXT` autres que les 20 réalisations de bruit du script ; le maximum
  de E sur 20 tirages n'est pas une queue de distribution.
