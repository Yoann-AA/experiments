# M38 — J-21 étendu : jusqu'où va l'échelle causale ?

Date : 2026-12-14 · Machine : Windows, 2 cœurs, 16 Go · Python 3.10.4, numpy 2.2.6

## Contexte et question

Le script `experiments/science/j21_causal_rung3.py` reproduit un SCM linéaire connu
`X=Nx, Z=2X+Nz, Y=3Z+X+Ny` et compare :

- **Rung-2** (interventionnel) : `E[Y | do(Z=z)] = 3z`
- **Rung-3** (contrefactuel) : abduction-action-prédiction `Y_{Z=z} = y + 3(z - z_obs)`

Le registre notait « **Rung-3 = Rung-2** ». À première vue on croit à un bug. Ce n'en est
pas un.

## Pourquoi Rung-3 = Rung-2 (théorème, pas un bug)

Pour la **moyenne sur la population**, le contrefactuel inconditionnel égale toujours
l'interventionnel, par la loi de l'espérance totale :

```
E[Y_z] = Σ_u P(u) · Y_z(u) = E[Y | do(Z=z)]      (identité exacte)
```

Les deux niveaux ne peuvent donc **jamais** se séparer au niveau de la moyenne non
conditionnelle. Ils se séparent seulement :

1. **conditionnellement à une preuve observée** : `E[Y_z | Z=z_obs] ≠ E[Y | do(Z=z)]`,
2. **au niveau unité / de la distribution** (quand il y a une variable latente ou du
   confounding non observé).

C'est exactement ce que l'extension mesure.

## « Rung 4 » ?

L'échelle de Pearl n'a **que trois barreaux** (association, intervention, contrefactuel) :
il n'existe pas de « rung 4 ». Le « niveau suivant » au sens utile est donc **un SCM plus
riche + le contrefactuel _conditionnel_** (le régime où le barreau 3 fait ce que le barreau 2
ne peut pas faire). Je l'appelle **R3c**.

## Édition minimale du script

- Ajout de `argparse` + un drapeau `--scm {base,extended}` (défaut `base`, surchargé par
  l'env `J21_SCM`), `--n`, `--seeds`. Le chemin `base` est le code d'origine, déplacé dans
  `run_base()` sans changement de logique ni de tirages aléatoires.
- **Défaut re-vérifié identique** : la sortie de `python ...j21_causal_rung3.py` avant et
  après édition est byte-identique (diff : `IDENTICAL (9 lignes)`).

## Commandes exactes

```
# défaut (inchangé, Rung 2/3 sur le SCM linéaire d'origine)
python experiments\science\j21_causal_rung3.py

# extension (SCM non linéaire + variable en plus, 8 seeds de Monte Carlo)
python experiments\science\j21_causal_rung3.py --scm extended --seeds 8
```

## SCM v2 (terme non linéaire + une variable de plus)

```
X = Nx,   Z = 2X + Nz,   W = Z + Nw,   Y = W^2 + X + Ny       (tout ~ N(0,1) iid)
```

Ici `W` est la variable supplémentaire et `W^2` le terme non linéaire. Comme
`var(Z)=5`, `cov(X,Z)=2`, la conditionnement gaussienne donne `E[X|Z=z] = 0.4 z`.

### Analytique exact à chaque niveau

| niveau | quantité | dérivation | valeur exacte |
|--------|----------|-----------|---------------|
| **R1** association | `E[Y|Z=z]` | `E[W²|Z=z]+E[X|Z=z]+E[Ny] = (z²+1)+0.4z` | `z² + 1 + 0.4 z` |
| **R2** intervention | `E[Y|do(Z=z)]` | `E[(z+Nw)²]+E[X]+E[Ny]` | `z² + 1` |
| **R3** contrefactuel | `E[Y_z]` | `(z+Nw)²+X+Ny` moyenné, `Nw=W-Z` abducté | `z² + 1` (= R2) |
| **R3c** contrefactuel conditionnel | `E[Y_z|Z=z_obs]` | `(z²+1)+0.4 z_obs` car `Nw ⟂ Z` | `z² + 1 + 0.4 z_obs` |

Cohérence : en `z = z_obs`, R3c se réduit à R1 (un contrefactuel « à soi-même » est
l'observation). Le signal propre au barreau 3 est `R3c − R2 = 0.4 z_obs`, indépendant de `z`.

## Résultats mesurés (Monte Carlo, 8 seeds, n = 2 000 000 par seed)

`eps = 0.05` pour les espérances conditionnelles (R1, R3c), biais de binning attendu `O(eps²) < 0.001`.

| z | niveau | estimé (moy ± σ sur 8 seeds) | analytique | écart | temps (ms/seed) |
|---|--------|------------------------------|-----------|-------|-----------------|
| -1.0 | R1 | 1.59824 ± 0.01190 | 1.6000 | 0.00176 | 577.6 |
| -1.0 | R2 | 2.00009 ± 0.00290 | 2.0000 | 0.00009 | 4227.7 |
| -1.0 | R3 | 2.00012 ± 0.00164 | 2.0000 | 0.00012 | 1243.4 |
| 0.0 | R1 | 1.00239 ± 0.00970 | 1.0000 | 0.00239 | 577.6 |
| 0.0 | R2 | 1.00007 ± 0.00191 | 1.0000 | 0.00007 | 4227.7 |
| 0.0 | R3 | 1.00030 ± 0.00148 | 1.0000 | 0.00030 | 1243.4 |
| 1.0 | R1 | 2.39764 ± 0.01267 | 2.4000 | 0.00236 | 577.6 |
| 1.0 | R2 | 1.99984 ± 0.00280 | 2.0000 | 0.00016 | 4227.7 |
| 1.0 | R3 | 2.00048 ± 0.00165 | 2.0000 | 0.00048 | 1243.4 |
| 2.0 | R1 | 5.79621 ± 0.02358 | 5.8000 | 0.00379 | 577.6 |
| 2.0 | R2 | 5.00095 ± 0.00294 | 5.0000 | 0.00095 | 4227.7 |
| 2.0 | R3 | 5.00066 ± 0.00207 | 5.0000 | 0.00066 | 1243.4 |
| 1.0 (z_obs) | **R3c** (`z'=2`) | **5.39498 ± 0.01705** | **5.4000** | **0.00502** | 364.6 |

> Le temps R1/R2/R3 est la moyenne par seed sur les 4 valeurs de z ; R3c est évalué une
> fois par seed. `R2` domine le coût (3 tirages gaussiens de taille n par évaluation).

### Contrastes clés

```
R3 − R2  (z=1)        : +0.00064            identité -> ~0 dans le bruit (σ ≈ 0.003)
R3c − R2 (z'=2,zo=1)   : +0.39403 ± 0.01705  analytique 0.4·z_obs = +0.4000
```

## Verdict

**TRUE** — tous les chiffres sont mesurés et concordent avec l'analytique exact à moins
de ~0.3 σ :

- R1, R2, R3, R3c tombent sur leur valeur analytique (écarts ≤ 0.005).
- **R3 = R2** en moyenne : écart `+0.00064`, compatible avec zéro. C'est l'identité
  théorique, pas une erreur du script.
- **R3c ≠ R2** : écart `+0.394 ± 0.017` contre `0.4` attendu. Le contrefactuel conditionnel
  ajoute une information que l'interventionnel ne contient pas (`0.4 z_obs`, la moyenne
  a posteriori de la partie corrélée à l'observation).

### Réponse à « jusqu'où ? »

- Barreau 1→2 : l'association est biaisée par le conditionnement (`+0.4 z`), l'intervention
  le corrige.
- Barreau 2→3 (moyenne) : **aucun gain**, ils sont identiques par théorème.
- Barreau 3 (conditionnel, R3c) : seul endroit où le contrefactuel apporte du neuf,
  mesuré à `0.4 z_obs`.

## Limites / risques

- R1 et R3c sont conditionnels par binning (`eps=0.05`) : petit biais `O(eps²)`, englobé
  dans le σ mais pas nul.
- Le SCM v2 est entièrement spécifié et sans variable latente ; pour que barreau 3 et
  barreau 2 diffèrent aussi **en distribution** (pas seulement en conditionnel), il
  faudrait un confounding non observé. Non traité ici.
- Chiffres sur 8 seeds : σ indiqués, mais un seed supplémentaire affinerait les écarts
  les plus petits.
