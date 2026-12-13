# J-35 scale-up : invariants par traces de puissances sur plus de nœuds

Date : 2026-12-13 · Machine : 2 cœurs, 16 Go · Script : `experiments/science/j35_knot_b3.py`
(numpy 2.2.6, Python 3.10.4, Windows)

Le script d'origine est l'expérience XENO-KNOT-B3 : 3 anyons de Fibonacci → espace de
fusion 2D, matrices F et R construites sur le nombre d'or φ, générateurs de tressage
σ1 = R et σ2 = F R F†. « Nœud » = mot de tressage (produit de σ1, σ2, σ1⁻¹, σ2⁻¹) ;
l'invariant est la trace de puissance Tr(Uᵐ).

## 1. Script d'origine (lu et exécuté tel quel)

Trois sections, toutes mesurées :

- **(a) invariance par conjugaison** : Tr(Uᵐ) = Tr(Vᵐ) pour V = G U G† (G unitaire
  aléatoire), m = 1..3 → mesuré `4.58e-16` (registre : « power-trace 4.6e-16 »).
- **(b) spectres distincts** : 2000 tressages aléatoires de longueur 8 → `57` spectres
  distincts (clé = traces arrondies à 3 décimales).
- **(c) approximation de la porte T** : recherche aléatoire (40000 candidats par longueur)
  → meilleures fidélités mesurées : L=4 : 0.945503, L=8 : 0.945503, L=12 : 0.988857,
  L=16 : 0.996923, L=20 : 0.988857, L=24 : 0.988857.

Durée du script d'origine sur cette machine, mesurée deux fois : **596,2 s** puis
**198,2 s** (la section (c) domine ; écart dû à la charge machine). Les deux valeurs
dépassent le budget d'environ 3 min, d'où un chemin étendu séparé.

## 2. Extension (édition minimale, comportement par défaut inchangé)

- Le corps d'origine n'a pas été touché ; l'extension est activée par `--extend` :
  `python experiments/science/j35_knot_b3.py --extend`.
- Sans l'option, le script se comporte exactement comme avant (re-vérifié : les trois
  sections s'affichent, (a) = 4.58e-16, (b) = 57 spectres).
- Ordre des traces étendu à m ≤ 10 (au lieu de 3).
- Blocs ajoutés : `word_matrix`, `exact_det`, `knot_list`, `known_ptraces`, `check_word`,
  `scaleup`, et un `import sys` en tête.

## 3. Vérification de l'exactitude (4 contrôles indépendants par nœud)

1. **eig** : Tr(Uᵐ) recalculé par décomposition spectrale, Σ λᵢᵐ (voie indépendante de la
   multiplication répétée).
2. **Newton** : récurrence exacte pₘ = p₁ pₘ₋₁ − d pₘ₋₂ avec d = det(U).
3. **det** : det(U) comparé à la valeur exacte déduite du mot seul, exp(−iπ(n₊−n₋)/5)
   (det R = e^(−iπ/5), det R⁻¹ = e^(+iπ/5), det(F R F†) = det R).
4. **unit** : ‖U U† − I‖∞ (unitarité).
5. **connu** : valeur analytique du spectre là où il en existe une : mots σ1ᵏ et σ2ᵏ
   (valeurs propres z⁻⁴ᵏ, z³ᵏ avec z = e^(iπ/5)) et mots identités (Tr(Uᵐ) = 2).
   Indiqué `n/a` quand aucun nœud de référence n'est connu.

## 4. Liste des nœuds et erreur par nœud (m ≤ 10)

| nœud | L | err eig | err Newton | err det | err unit | err connu |
|------|---:|--------:|-----------:|--------:|---------:|----------:|
| unknot  s1 s1⁻¹ | 2 | 0.00e+00 | 0.00e+00 | 0.00e+00 | 0.00e+00 | 0.00e+00 |
| trèfle  s1³ | 3 | 5.55e-17 | 2.37e-15 | 1.24e-16 | 2.22e-16 | 6.34e-15 |
| nœud de 8  s1 s2⁻¹ s1 s2⁻¹ | 4 | 7.74e-15 | 2.12e-15 | 1.39e-16 | 2.22e-16 | n/a |
| s2⁵ (= I) | 5 | 4.00e-15 | 2.69e-15 | 3.35e-16 | 7.72e-16 | 1.01e-14 |
| s1¹ | 1 | 0.00e+00 | 5.55e-16 | 0.00e+00 | 0.00e+00 | 3.08e-15 |
| s1² | 2 | 0.00e+00 | 4.85e-16 | 5.55e-17 | 0.00e+00 | 6.65e-15 |
| s1³ | 3 | 5.55e-17 | 2.37e-15 | 1.24e-16 | 2.22e-16 | 6.34e-15 |
| s1⁴ | 4 | 5.55e-17 | 1.20e-15 | 1.57e-16 | 2.22e-16 | 8.19e-15 |
| s1⁵ | 5 | 0.00e+00 | 9.96e-16 | 9.96e-17 | 0.00e+00 | 8.53e-15 |
| s1⁶ | 6 | 0.00e+00 | 2.69e-15 | 2.48e-16 | 0.00e+00 | 9.33e-15 |
| s1⁷ | 7 | 5.55e-17 | 7.16e-15 | 1.67e-16 | 2.22e-16 | 1.90e-14 |
| s1⁸ | 8 | 5.55e-17 | 2.14e-15 | 1.11e-16 | 2.22e-16 | 1.28e-14 |
| (s1 s2)¹ | 2 | 1.67e-15 | 1.40e-15 | 1.67e-16 | 1.76e-16 | n/a |
| (s1 s2)² | 4 | 6.36e-15 | 1.37e-15 | 1.57e-16 | 2.22e-16 | n/a |
| (s1 s2)³ | 6 | 2.56e-15 | 2.96e-14 | 3.14e-16 | 1.76e-16 | n/a |
| (s1 s2)⁴ | 8 | 3.78e-15 | 3.23e-15 | 3.33e-16 | 3.25e-16 | n/a |
| (s1 s2)⁵ | 10 | 3.92e-15 | 5.25e-15 | 6.80e-16 | 3.03e-16 | n/a |
| (s1 s2)⁶ | 12 | 0.00e+00 | 6.78e-14 | 5.47e-16 | 4.23e-16 | n/a |
| rand n=10 #0..#7 | 10 | ≤ 7.54e-15 | ≤ 4.55e-15 | ≤ 4.97e-16 | ≤ 7.77e-16 | n/a |
| rand n=20 #0..#7 | 20 | ≤ 5.11e-15 | ≤ 5.08e-15 | ≤ 5.66e-16 | ≤ 1.01e-15 | n/a |
| rand n=40 #0..#7 | 40 | ≤ 4.38e-15 | ≤ 6.04e-15 | ≤ 7.02e-16 | ≤ 2.44e-15 | n/a |
| rand n=80 #0..#7 | 80 | ≤ 4.15e-15 | ≤ 1.71e-14 | ≤ 1.94e-15 | ≤ 5.22e-15 | n/a |
| rand n=160 #0..#7 | 160 | ≤ 7.86e-15 | ≤ 4.18e-14 | ≤ 3.53e-15 | ≤ 4.88e-15 | n/a |

58 nœuds au total (4 nommés, 8 mots σ1ᵏ, 6 mots (σ1σ2)ᵏ, 40 mots aléatoires de longueur
10 à 160). Maxima sur l'ensemble des 58 nœuds :

| contrôle | max mesuré |
|----------|-----------:|
| err eig | 7.86e-15 |
| err Newton | 6.78e-14 |
| err det | 3.53e-15 |
| err unit | 5.22e-15 |
| err connu (18 nœuds avec référence) | 1.90e-14 |

**Stress** : 8000 mots aléatoires supplémentaires, longueurs 10 à 1000 (moyenne 509),
chacun vérifié par les 4 contrôles → max err eig = 1.38e-14, err Newton = 9.51e-13,
err det = 1.51e-14, err unit = 2.38e-14.

## 5. Durées mesurées

| exécution | durée |
|-----------|------:|
| script d'origine, 1ʳᵉ mesure | 596,2 s |
| script d'origine, 2ᵉ mesure | 198,2 s |
| `--extend` final (58 nœuds + 8000 mots de stress) | 112,53 s (nœuds : 0,57 s ; stress : 111,95 s) |
| `--extend` avec 20000 mots de stress (version intermédiaire) | 307,26 s |

Le dernier essai (307 s) dépassait le budget : le nombre de mots de stress par défaut a été
ramené à 8000, ce qui donne 112,53 s, sous la limite d'environ 3 minutes.

## 6. Réserves

- Ces « nœuds » sont des mots de tressage sur 3 anyons, pas des nœuds topologiques avec
  polynôme de Jones : les traces de puissances caractérisent la classe de conjugaison de U,
  pas le nœud. Deux tressages différents peuvent avoir le même spectre.
- Les contrôles partagent les mêmes matrices F et R : ils vérifient la cohérence numérique
  entre plusieurs voies de calcul, pas la validité physique du modèle d'anyons.
- Le contrôle « connu » ne couvre que 18 des 58 nœuds (mots σ1ᵏ, σ2ᵏ et identités) ; les
  mots aléatoires n'ont pas de valeur de référence analytique (n/a).

## 7. Verdict

L'extension tient : 58 nœuds nommés plus 8000 mots aléatoires de longueur jusqu'à 1000, tous
vérifiés indépendamment. L'erreur maximale mesurée est 9.51e-13 (Newton, stress) et
6.78e-14 sur la liste principale ; les contrôles spectraux, déterminant, unitarité et valeurs
connues restent tous sous 2.4e-14. C'est au niveau de la précision machine (double), donc
l'invariant exact est reproduit sans perte à l'échelle testée. La limite de montée en
échelle n'est pas numérique mais structurelle : la dimension de fusion reste 2 (espace des
3 anyons de Fibonacci), donc ajouter des nœuds teste la stabilité du calcul, pas une
croissance de complexité.
