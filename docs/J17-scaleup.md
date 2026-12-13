# J-17 / montée en échelle : erreur d'approximation du noyau selon le nombre de neurones

Date : 2026-12-13 · Machine : 2 cœurs, 16 Go · Script : `experiments/science/j17_rff_omp.py` (numpy seul)

## 1. Le script tel quel

Résultat par défaut, reproduit à l'identique (aucune modification du chemin par défaut) :

```
candidates 20000, selected 12 neurons, D=8 (4 active)
OMP-grafted : Train MSE 0.86844  Test MSE 1.20565
random-12  : Train MSE 2.93903  Test MSE 3.64883

generalization gain: 3.03x lower test error from selection vs random
```

- **Noyau visé** : gaussien `k(x,x') = exp(-||x-x'||²/2)`. C'est bien celui que visent les
  features `phi_j(x) = cos(w_j.x + b_j)` car pour `w ~ N(0, I)` et `b ~ U(0, 2pi)`,
  `E[cos(w.d + b)] = exp(-||d||²/2)` (D = 8, échelle 1).
- **Nombre de features** : `C = 20000` neurones candidats, `STEPS = 12` sélectionnés.
- **Sélection OMP** : gloutonne sur le résidu (`corr = P.T @ resid`, candidats déjà pris
  remis à zéro, `argmax |corr|`), puis régression ridge exacte (`lam = 1e-3`) refaite à
  chaque étape ; base de comparaison = 12 neurones tirés au hasard sans remise.
- **Vérification d'erreur existante** : MSE d'entraînement (600 points) et de test
  (256 points). Le script **ne comparait pas** ses features au noyau exact ; c'est ce
  que le balayage ci-dessous ajoute.

Temps mesuré de ce run par défaut : 38 s.

## 2. Balayage (mode `--sweep`, ajouté, chemin par défaut inchangé)

Commande exacte :

```
cd C:\Users\Yuri\Documents\papersclean
python experiments\science\j17_rff_omp.py --sweep
```

Mesure, pour chaque taille `m`, sur **5 essais** (graines 100..104 : nouveau pool de 20000
candidats, nouvelle sélection OMP, nouveau tirage aléatoire), de l'erreur relative de
Frobenius entre le noyau approché et le noyau exact :

- `K_hat = (2/m) P P^T` (le facteur 2 compense `E[cos²] = 1/2`), `P` = features sur les 256 points de test ;
- `erreur = ||K_hat - K_exact||_F / ||K_exact||_F` ;
- **tous les couples de points** (matrice 256×256 complète, 65 536 paires), aucun sous-échantillonnage ;
- `ratio = erreur aléatoire / erreur OMP` (même convention que le registre : > 1 = OMP meilleur).

| n features | erreur OMP | erreur aléatoire | ratio | temps (s) |
|-----------:|-----------:|-----------------:|------:|----------:|
| 3          | 8,9103     | 7,8998           | 0,89x | 21,64     |
| 6          | 6,9284     | 5,5366           | 0,80x | 23,93     |
| 12         | 4,8521     | 3,9319           | 0,81x | 20,15     |
| 24         | 3,3022     | 2,7687           | 0,84x | 39,56     |

Somme mesurée des quatre lignes : 105 s pour le balayage (le run par défaut en 38 s
s'exécute en plus : l'invocation complète a été chronométrée à 183 s par `Measure-Command`,
sur cette machine qui varie entre les runs).

**Calibration de la métrique** (même commande) : 5000 features purement aléatoires donnent
une erreur de **0,1955**, très inférieure aux valeurs du tableau. L'erreur décroît donc bien
quand le nombre de features augmente, et tend vers 0 : la métrique est correctement
normalisée et l'échelle du noyau exact est la bonne (une échelle fausse ferait plafonner
l'erreur au lieu de décroître).

## 3. Verdict

**L'avantage OMP ne se transporte pas à l'approximation du noyau.** Le gain de 3,03x du run
par défaut porte sur l'erreur de prédiction pour la cible `f` ; sur le noyau lui-même, à
nombre de features égal, la sélection OMP est **systématiquement moins bonne** que le
tirage aléatoire (ratio 0,80x à 0,89x, soit 12 à 25 % d'erreur relative en plus, sur les
4 tailles et 5 essais par taille).

Interprétation : OMP choisit les neurones qui corrèlent avec le résidu de `f`, pas ceux qui
couvrent le mieux le noyau ; il concentre la sélection sur quelques directions utiles à `f`
et laisse des trous ailleurs, ce que le noyau exact, lui, pénalise. Les deux critères ne
mesurent donc pas la même chose, et le chiffre du registre (« OMP 3,03x vs aléatoire ») ne
doit pas être lu comme une meilleure représentation du noyau.

## 4. Ce qui a été vérifié, et le risque résiduel

- Vérifié : sortie par défaut identique ligne à ligne ; erreur calculée contre le noyau
  exact sur toutes les paires ; moyenne sur 5 essais par taille ; calibration à 5000 features.
- Non vérifié : une seule famille de noyau (gaussien, échelle 1, D = 8), un seul `lam`,
  `C = 20000` fixe, pas d'intervalle de confiance sur les moyennes (5 essais seulement).
  L'écart OMP/aléatoire est cohérent sur les 4 tailles, mais son amplitude exacte reste
  bruitée ; un noyau de longueur d'échelle différente pourrait changer l'ordre.
