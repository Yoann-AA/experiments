# M-08 · J-03 : critère d'élagage par borne duale (XPv4 factorisé)

Machine : Windows, 2 cœurs, 16 Go. Python 3.10.4, numpy.
Script : `experiments/science/j03_xpv4_factorized.py` (T = 65536 clés groupées en 16
clusters, ordre BVH, d ∈ (8, 16, 64), B ∈ (8, 64), graine 0).

## 1. État de départ (script d'origine, exécuté tel quel)

```
python experiments/science/j03_xpv4_factorized.py
```

```
  d   B  bound valid  blocks opened   rel error
  8   8         True         100.0%    1.33e-14
  8  64         True         100.0%    1.33e-14
 16   8         True          96.7%    6.17e-07
 16  64         True         100.0%    1.62e-14
 64   8         True         100.0%    7.57e-15
 64  64         True         100.0%    7.57e-15
```

- **Critère actuel** : borne de Cauchy-Schwarz par bloc,
  `s_max <= (q·k̄ + ‖q‖·max_t‖k_t − k̄‖)/√d`, puis élagage si la masse majorée
  `exp(s_max − s_max global)·(B + ‖v_bloc‖₁) <= delta = 1e-4`.
- **Taux d'élagage** : quasi nul (0 à 3.3 %).
- **Exactitude** : la borne est vérifiée valide (`smax >= max score du bloc`, colonne
  `bound valid` = True partout) ; l'erreur relative reste ≤ 6.17e-07. Le script
  d'origine ne compte pas explicitement les faux négatifs, seulement la validité de la
  borne et l'erreur finale.

## 2. La borne duale dérivée

**Première tentative (rejetée)** : le dual LP de `max_{x∈conv(K_bloc)} q·x` est exact
pour un objectif linéaire sur l'enveloppe convexe ; il ne donne aucune marge de
relâchement utile. Ce n'est donc pas un vrai critère d'élagage plus serré.

**Borne retenue (norme duale / fonction support de l'ellipsoïde)**. Chaque bloc de clés
`K_b` est contenu dans l'ellipsoïde

```
E = { x : (x−c)ᵀ A⁻¹ (x−c) ≤ 1 },   c = centroïde du bloc,   A = Σ_t (k_t−c)(k_t−c)ᵀ
```

car `A − u uᵀ` est semi-définie positive pour chaque `u = k_t − c`, donc chaque clé est
dans E. La fonction support d'un ellipsoïde donne la borne de norme duale :

```
max_{x∈E} q·x = q·c + √(qᵀ A q) = q·c + ‖(K_b − c) q‖₂
```

d'où, en score : `s_max(bloc) <= (q·c + ‖(K_b − c) q‖₂) / √d`.

Propriétés : c'est une borne supérieure valide de `max_t q·k_t` (support function de tout
ensemble contenant les clés), elle est ≤ la borne de Cauchy-Schwarz sur les blocs
allongés (l'ellipsoïde ajuste l'orientation, la boule non), et elle se calcule en O(B·d)
par bloc, vectorisé sur tous les blocs.

## 3. Édition minimale

Seul fichier touché : `experiments/science/j03_xpv4_factorized.py`. Ajout de
`ellipsoid_bound`, de `run_ext` (mêmes données, même règle d'élagage, seule la borne
change) et d'un bloc `if os.environ.get("J03_EXT")`. **Défaut inchangé** : sans variable
d'environnement le script imprime exactement les 6 lignes du §1 (re-vérifié après
édition, sortie identique).

Commande d'extension :

```
$env:J03_EXT="1"; python experiments/science/j03_xpv4_factorized.py
```

## 4. Résultats mesurés

Vérification exhaustive : pour chaque bloc, la borne est comparée au maximum bruteforce
sur **toutes** ses clés (faux négatif = borne < max réel).

| d | B | critère | faux nég. | ouverts (delta=1e-4) | erreur rel. | temps s |
|---|---|---|---|---|---|---|
| 8 | 8 | balle | 0 | 100.0% | 1.33e-14 | 0.57 |
| 8 | 8 | ellipsoïde | 0 | 100.0% | 1.33e-14 | 0.43 |
| 8 | 64 | balle | 0 | 100.0% | 1.33e-14 | 0.32 |
| 8 | 64 | ellipsoïde | 0 | 100.0% | 1.33e-14 | 0.53 |
| 16 | 8 | balle | 0 | 96.7% | 6.17e-07 | 0.61 |
| 16 | 8 | ellipsoïde | 0 | 93.7% | 1.35e-06 | 0.61 |
| 16 | 64 | balle | 0 | 100.0% | 1.62e-14 | 0.61 |
| 16 | 64 | ellipsoïde | 0 | 100.0% | 1.62e-14 | 0.86 |
| 64 | 8 | balle | 0 | 100.0% | 7.57e-15 | 1.50 |
| 64 | 8 | ellipsoïde | 0 | 93.9% | 4.20e-07 | 0.94 |
| 64 | 64 | balle | 0 | 100.0% | 7.57e-15 | 0.84 |
| 64 | 64 | ellipsoïde | 0 | 100.0% | 7.57e-15 | 1.33 |

Même tableau à delta = 1e-2 (tolérance plus lâche, là où l'élagage se voit) :

| d | B | critère | faux nég. | ouverts | élagué | erreur rel. | temps s |
|---|---|---|---|---|---|---|---|
| 8 | 8 | balle | 0 | 82.7% | 17.3% | 4.34e-04 | 0.24 |
| 8 | 8 | ellipsoïde | 0 | 75.2% | 24.8% | 8.28e-04 | 0.26 |
| 8 | 64 | balle | 0 | 100.0% | 0.0% | 1.33e-14 | 0.20 |
| 8 | 64 | ellipsoïde | 0 | 100.0% | 0.0% | 1.33e-14 | 0.26 |
| 16 | 8 | balle | 0 | 93.0% | 7.0% | 4.77e-05 | 0.35 |
| 16 | 8 | ellipsoïde | 0 | 76.1% | 23.9% | 5.96e-04 | 0.33 |
| 16 | 64 | balle | 0 | 93.8% | 6.2% | 1.32e-06 | 0.26 |
| 16 | 64 | ellipsoïde | 0 | 98.2% | 1.8% | 5.26e-07 | 0.27 |
| 64 | 8 | balle | 0 | 93.9% | 6.1% | 4.24e-07 | 1.18 |
| 64 | 8 | ellipsoïde | 0 | 68.3% | 31.7% | 6.04e-04 | 1.61 |
| 64 | 64 | balle | 0 | 100.0% | 0.0% | 7.57e-15 | 1.02 |
| 64 | 64 | ellipsoïde | 0 | 97.2% | 2.8% | 2.96e-07 | 1.01 |

Marge médiane `borne − max réel` et taux où l'ellipsoïde bat la balle (tous blocs) :

| d | B | marge balle | marge ellipsoïde | ellipsoïde < balle |
|---|---|---|---|---|
| 8 | 8 | 1.38 | 0.71 | 91.1% |
| 8 | 64 | 1.40 | 3.65 | 0.5% |
| 16 | 8 | 2.96 | 1.00 | 99.7% |
| 16 | 64 | 3.04 | 5.11 | 1.4% |
| 64 | 8 | 6.38 | 0.99 | 100.0% |
| 64 | 64 | 6.66 | 5.06 | 98.4% |

Les temps sont ceux d'un run (bruit de ±0.2 s entre runs) : la borne ellipsoïde est
vectorisée et n'ajoute pas de coût mesurable par rapport au calcul de la balle.

## 5. Verdict

- **Exactitude : oui, 0 faux négatif** sur 12 configurations × 2 tolérances et sur la
  vérification exhaustive de tous les blocs contre le max bruteforce. La borne est
  mathématiquement valide et empiriquement jamais violée.
- **Élagage : gain réel mais modeste à delta = 1e-2** (ex. d=64, B=8 : 6.1 % → 31.7 %
  élagué ; d=16, B=8 : 7.0 % → 23.9 %) au prix d'une erreur relative plus grande
  (6e-04 au lieu de 4e-07), ce qui reste dans l'ordre de grandeur de la tolérance
  `delta`. À delta = 1e-4, l'élagage reste quasi nul, comme avant.
- **B=64 : l'ellipsoïde est moins serré que la balle** (0.5 % et 1.4 % de blocs où il
  gagne) : sur un gros bloc la distribution des clés n'est plus allongée, l'ellipsoïde
  englobe trop. Le gain se concentre sur les petits blocs, où l'ellipsoïde capte
  l'orientation.
- **Limite honnête** : le papier promet un élagage exact *utilisable* ; ici l'exactitude
  est tenue (borne valide, erreur bornée par la masse abandonnée) mais le taux d'élagage
  reste loin d'un régime de gain de vitesse, sur cette donnée synthétique groupée et à
  cette échelle seulement.

## 6. Non vérifié / risque résiduel

- Graine 0 seulement, T = 65536, 16 clusters : pas de balayage de graines ni d'échelle.
- Seule la règle d'élagage « budget » (masse majorée ≤ delta, garantie d'erreur) est
  testée ; le critère « score cutoff » du rapport J03-improve reste rejeté (erreur
  10-70 même avec borne oracle).
- Pas de gain de vitesse mesuré : le calcul de la borne est O(blocs·B·d) et l'élagage
  n'est pas matérialisé dans un noyau ; un vrai kernel devrait sauter les blocs fermés.
- L'erreur relative rapportée est l'erreur L2 de la sortie ; la garantie de la borne
  porte sur la masse softmax abandonnée : les deux vont dans le même sens, sans être
  la même quantité.
