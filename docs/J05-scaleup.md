# J-05 / XENO-SHANNON-RD — montée en échelle

Date : 2026-12-13 · Machine : 2 cœurs, 16 Go · Script : `experiments/science/j05_shannon_rd.py` (numpy uniquement)

## 1. Ce que le script vérifie

Source gaussienne de variance σ², erreur quadratique. Pour un quantifieur à `2^b` niveaux (k-means 1-D / style
Lloyd-Max, 25 itérations), le script mesure :

- `D_emp` : distorsion quadratique moyenne atteinte ;
- `H(rate)` : entropie empirique de l'indice de quantification, c'est-à-dire le débit réel après codage
  entropique (pas simplement `b` bits) ;
- `R(D) = 0.5 · log2(σ²/D)` : la borne exacte de Shannon (courbe taux-distorsion gaussienne).

Test de violation : un point est compté sous la borne si `H < R(D) − 1e-6`. Le résultat attendu est
**0 point sous Shannon** ; l'écart moyen `H − R(D)` en bits est également rapporté.

Résultat de référence (registre) : « 0 point sous Shannon, +0.845 bit ». Reproduit ici : **+0.8446 bit**.

## 2. Modification apportée (paramétrage minimal)

Seul le fichier `j05_shannon_rd.py` a été modifié : ajout de trois arguments `argparse`, **avec les mêmes
valeurs par défaut** que les constantes d'origine :

| argument | défaut | ancienne constante |
|---|---|---|
| `--N` | `400000` | `N = 400000` |
| `--bits` | `"1,2,3,4,5,6,8"` | `for b in [1, 2, 3, 4, 5, 6, 8]` |
| `--iters` | `25` | `for _ in range(25)` |

Sans argument, la sortie est identique ligne à ligne à celle d'avant la modification (vérifié).

## 3. Commandes exactes

```powershell
# référence (défauts, inchangés)
python experiments/science/j05_shannon_rd.py

# grille de bits étendue et échantillon plus grand
python experiments/science/j05_shannon_rd.py --N 800000 --bits 1,2,3,4,5,6,7,8

# échantillon plus grand
python experiments/science/j05_shannon_rd.py --N 2000000
```

Temps et mémoire mesurés en PowerShell : `Start-Process` + `Stopwatch`, et échantillonnage du
`WorkingSet64` (via `$p.Refresh()`) toutes les 100 ms pour le pic de mémoire. La mémoire n'est donc pas
un pic exact au bit près, mais un pic observé.

## 4. Résultats mesurés

| config | points | points sous Shannon | écart bits | temps | mémoire |
|---|---|---|---|---|---|
| défaut : `N=400000`, b = 1..6,8 (registre) | 7 | 0 | +0.8446 (moyen) | 147.6 s (mesures de la même config : 51.9 s / 122.5 s / 147.6 s) | 43.6 Mo |
| `--N 800000 --bits 1,2,3,4,5,6,7,8` | 8 | 0 | +0.9470 (moyen) | 272.6 s (205.3 s à la 1re mesure) | 58.7 Mo |
| `--N 2000000` | 7 | 0 | +0.8472 (moyen) | 423.6 s | 104.6 Mo |

Détail par point (H en bits, D_emp, écart H − R(D)) :

**N = 400000, b = 1..6,8** (σ̂² = 1.0028)
| b | 1 | 2 | 3 | 4 | 5 | 6 | 8 |
|---|---|---|---|---|---|---|---|
| D_emp | 0.3638 | 0.1179 | 0.0347 | 0.0105 | 0.0039 | 0.0015 | 0.0003 |
| H | 1.0000 | 1.9112 | 2.8359 | 3.8835 | 4.9370 | 5.9668 | 7.9906 |
| écart | +0.2686 | +0.3668 | +0.4090 | +0.5926 | +0.9261 | +1.2873 | +2.0622 |

**N = 800000, b = 1..8** (σ̂² = 1.0009)
| b | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| D_emp | 0.3635 | 0.1177 | 0.0346 | 0.0105 | 0.0039 | 0.0015 | 0.0006 | 0.0003 |
| H | 1.0000 | 1.9113 | 2.8333 | 3.8839 | 4.9375 | 5.9668 | 6.9825 | 7.9908 |
| écart | +0.2694 | +0.3672 | +0.4070 | +0.5944 | +0.9290 | +1.2864 | +1.6689 | +2.0539 |

**N = 2000000, b = 1..6,8** (σ̂² = 0.9997)
| b | 1 | 2 | 3 | 4 | 5 | 6 | 8 |
|---|---|---|---|---|---|---|---|
| D_emp | 0.3635 | 0.1177 | 0.0346 | 0.0105 | 0.0039 | 0.0015 | 0.0003 |
| H | 1.0000 | 1.9105 | 2.8337 | 3.8840 | 4.9381 | 5.9671 | 7.9909 |
| écart | +0.2702 | +0.3672 | +0.4065 | +0.5948 | +0.9303 | +1.2938 | +2.0678 |

Contrôle indépendant : le minimum des écarts vaut 0.2686 / 0.2694 / 0.2702 bit selon la config, très
au-dessus de la marge 1e-6 : aucune violation n'est « juste à la limite ». La borne elle-même a été
vérifiée à la main sur un point (b=1, N=400000) : 0.5·log2(1.0028/0.3638) = 0.7314, conforme à la valeur
imprimée.

## 5. Verdict honnête

- **La borne est respectée à toutes les échelles testées** : 0 point sous Shannon sur 7, 8 et 7 points.
  C'est le seul point que le script prétend vérifier, et il passe.
- **L'écart n'est pas une mesure de précision de la borne mais de la sous-optimalité du quantifieur.** Il
  croît mécaniquement avec `b` (jusqu'à ~2.07 bits à b=8) et l'écart moyen augmente dès qu'on ajoute un
  point haut débit (0.8446 → 0.9470 avec b=7). Un quantifieur scalaire optimal à codage entropique est
  connu pour être à ~0.25 bit de R(D) en régime asymptotique pour une gaussienne : l'écart mesuré ici est
  donc bien supérieur, ce qui suggère que 25 itérations de Lloyd ne convergent pas (ou que la solution
  fixe-taux trouvée n'est pas optimale en entropie). **Hypothèse non vérifiée** : `--iters` est maintenant
  réglable, mais je n'ai pas mesuré l'effet d'un nombre d'itérations plus grand.
- **Le temps est le facteur limitant, pas la mémoire** : ≤ 104.6 Mo au pire (budget 8 Go). Le coût est
  ~O(N · 2^b · iters).
- **Attention aux temps** : ils sont très variables selon la charge de la machine (la même config par
  défaut a été mesurée à 51.9 s, 122.5 s puis 147.6 s). Sous la charge observée en fin de session,
  `N=2000000` dépasse le budget de 5 min (423.6 s) ; `--N 800000 --bits 1..8` reste sous le budget
  (272.6 s au pire). Une extrapolation (non mesurée) indique que la config N=2M passerait sous 5 min sur
  une machine au repos.
- **Config recommandée pour la montée en échelle** : `--N 800000 --bits 1,2,3,4,5,6,7,8` — 8 points,
  0 violation, 59 Mo, sous le budget même chargé.

Non vérifié : convergence de Lloyd-Max selon `--iters`, optimalité du quantifieur, comportement à b ≥ 9
(codage entropique non uniforme), et le temps exact sur une machine au repos.
