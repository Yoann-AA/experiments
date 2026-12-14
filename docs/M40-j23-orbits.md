# M40 · J-23 Kessler/Kepler : la fermeture exacte tient-elle en `a` grand et `e` élevé ?

- **Script :** `experiments/science/j23_kessler_orbit.py` (numpy)
- **Machine :** Windows, 2 cœurs, 16 Go, Python 3.10.4
- **Registre :** « fermeture 2e-13 à basse altitude » (orbite à faible excentricité / court rayon).
  Ce document reproduit cette valeur, puis la met à l'épreuve en balayant `a` et `e`.
- Tous les chiffres ci-dessous sont mesurés sur cette machine ; aucun n'est repris d'un run antérieur.

## 1. Édition minimale (et sortie par défaut inchangée)

Ajout d'options CLI/env, sans toucher au chemin par défaut :

- `--mu` / `J23_MU` (défaut 1.0), `--a` / `J23_A` (défaut 1.0), `--e` / `J23_E` (défaut 0.3) ;
- `--steps` (défaut 10000) et `--sweep` (balayage `a ∈ {1,10,100}` × `e ∈ {0,0.1,0.3,0.6,0.9,0.99}`).

Sans argument, le script exécute exactement l'ancien chemin. Vérifié par comparaison avant/après
(`Compare-Object` → **IDENTICAL**), sortie par défaut :

```
a=1.0 e=0.3 mu=1.0  period T=6.283185
analytic specific energy = -mu/(2a) = -0.5000000000   numeric E0 = -0.5000000000
  steps=  1000: closure |r(T)-r0| = 1.65e-09   dE = 7.74e-12   dL = 4.08e-12
  steps= 10000: closure |r(T)-r0| = 2.29e-13   dE = 6.22e-15   dL = 7.22e-15
  steps=100000: closure |r(T)-r0| = 2.46e-13   dE = 2.61e-14   dL = 2.32e-14
```

La valeur du registre est reproduite : **2.29e-13** de fermeture à `a=1, e=0.3, steps=10000`.

## 2. Invariants exacts connus (au départ)

Pour un état initial au péricentre (`r0 = a(1-e)`, `v0 = sqrt(mu(1+e)/(a(1-e)))`) :

- énergie spécifique exacte : `E = -mu/(2a)` ;
- moment cinétique spécifique exact : `L = sqrt(mu·a·(1-e²))`.

Sur les 18 réglages du tableau : `|E0 - (-mu/(2a))| ≤ 1.4e-14` et `|L0 - sqrt(mu a(1-e²))| ≤ 2.2e-16`
(colonnes `init dE` / `init dL` du balayage). Les formules analytiques sont donc exactes à l'arrondi
machine près : les dérives mesurées ensuite sont de l'erreur d'intégrateur, pas de formule.

## 3. Balayage `a` × `e` (steps = 10000, mu = 1)

Métriques **relatives** (indispensables pour comparer des orbites de tailles différentes) :
`fermeture = |r(T)-r0| / a`, `dE = |E(T)-E0| / |E0|`, `dL = |L(T)-L0| / |L0|`.

| a | e | fermeture | dérive énergie | dérive moment | temps (s) |
|---|---|---|---|---|---|
| 1 | 0 | 2.78e-14 | 8.22e-15 | 4.00e-15 | 8.71 |
| 1 | 0.1 | 1.24e-14 | 8.88e-16 | 3.35e-16 | 12.00 |
| 1 | 0.3 | 2.29e-13 | 1.24e-14 | 7.56e-15 | 10.42 |
| 1 | 0.6 | 1.92e-11 | 4.44e-14 | 1.36e-14 | 8.54 |
| 1 | 0.9 | 1.09e-06 | 3.55e-09 | 7.41e-11 | 6.54 |
| 1 | 0.99 | 1.42e-01 | 5.33e+00 | 1.12e-02 | 9.24 |
| 10 | 0 | 3.36e-14 | 1.25e-15 | 4.21e-16 | 7.48 |
| 10 | 0.1 | 1.76e-13 | 3.96e-14 | 1.93e-14 | 5.87 |
| 10 | 0.3 | 3.16e-13 | 2.19e-14 | 1.09e-14 | 5.21 |
| 10 | 0.6 | 1.88e-11 | 6.66e-15 | 2.98e-15 | 4.41 |
| 10 | 0.9 | 1.09e-06 | 3.55e-09 | 7.41e-11 | 4.16 |
| 10 | 0.99 | 1.44e-01 | 5.32e+00 | 1.12e-02 | 6.18 |
| 100 | 0 | 1.14e-14 | 1.04e-15 | 7.11e-16 | 10.04 |
| 100 | 0.1 | 2.19e-14 | 2.26e-15 | 7.14e-16 | 14.44 |
| 100 | 0.3 | 7.12e-14 | 2.05e-14 | 3.17e-15 | 21.52 |
| 100 | 0.6 | 1.90e-11 | 3.47e-14 | 7.44e-15 | 21.33 |
| 100 | 0.9 | 1.09e-06 | 3.55e-09 | 7.41e-11 | 21.38 |
| 100 | 0.99 | 1.39e-01 | 5.34e+00 | 1.12e-02 | 17.75 |

Lecture mesurée :

- **`a` grand : aucun effet.** À `e` fixé, les trois lignes `a = 1, 10, 100` donnent les mêmes valeurs
  relatives (identique aux 3 chiffres à `e=0.9` : `1.09e-06 / 3.55e-09 / 7.41e-11` ; à ~5 % près à
  `e=0.99`). Le problème est invariant d'échelle : en unités absolues la fermeture croît comme `a`
  (`a=100, e=0.3` → `7.1e-12` au lieu de `2.3e-13`), mais relativement c'est la même orbite.
- **`e` élevé : c'est là que ça casse.** À `steps=10000` : `2e-13` (e=0.3) → `2e-11` (e=0.6) →
  `1e-6` (e=0.9) → `1.4e-1` (e=0.99). À `e=0.99`, `dE = 5.3` : l'énergie n'est plus conservée du tout.

## 4. Le cas `e=0.99` est-il un défaut de résolution ? (a = 1)

Même commande sans balayage, qui parcourt 1000 / 10000 / 100000 pas (chiffres absolus, `a=1`) :

| steps | fermeture | dE | dL |
|---|---|---|---|
| 1000 | 1.01e+02 | 1.29e+02 | 3.69e-02 |
| 10000 | 1.42e-01 | 2.67e+00 | 1.58e-03 |
| 100000 | 4.43e-03 | 1.45e-05 | 4.24e-09 |

Ça converge quand on raffine : l'échec à `e=0.99` est un manque de pas près du péricentre
(`r_péri = a(1-e) = 0.01` avec `v_péri ≈ 14`), pas une non-fermeture de l'orbite. Mais même à
100000 pas la fermeture reste à `4.4e-3` : le pas fixe de RK4 est limité par le passage au péricentre.

## 5. Commandes exactes

```bash
python experiments/science/j23_kessler_orbit.py                        # défaut (inchangé)
python experiments/science/j23_kessler_orbit.py --sweep --steps 10000  # tableau §3
python experiments/science/j23_kessler_orbit.py --a 1 --e 0.99         # convergence §4
```

Équivalents par variables d'environnement : `J23_MU`, `J23_A`, `J23_E` (le CLI est prioritaire).

## 6. Verdict

- **Grand `a` : OUI.** La fermeture exacte (et les dérives d'énergie/moment) tient, au sens relatif,
  pour `a = 1, 10, 100` à `e` fixé. En unités absolues l'erreur croît linéairement avec `a`.
- **Grand `e` : NON, à pas fixe.** La fermeture à `2e-13` n'est valable que pour des orbites peu
  excentriques. Elle se dégrade d'environ 2 ordres de grandeur à `e=0.6`, 7 à `e=0.9`, et s'effondre
  à `e=0.99` (`1.4e-1` de fermeture relative, énergie non conservée). C'est un défaut de résolution
  temporale au péricentre, récupérable (partiellement) en augmentant `steps`.
- **Invariants exacts :** vérifiés au départ (`-mu/(2a)`, `sqrt(mu a (1-e²))`) à l'arrondi machine ;
  les dérives mesurées sont celles de RK4.

## 7. Limites / réserves

- Les temps (s) sont mesurés sur une machine chargée (2 cœurs, d'autres processus Python actifs) :
  ils donnent un ordre de grandeur, pas une mesure reproductible à mieux que ±50 %.
- La ligne `VERDICT` imprimée par le script est codée en dur pour `a=1, e=0.3` (laissée intacte pour
  que la sortie par défaut reste identique) : ne pas la lire comme le verdict du réglage courant.
- `--sweep` applique le même `--steps` à toutes les lignes ; pas de pas adaptatif ni de raffinement
  automatique. Les chiffres `e=0.99` à pas fixe ne disent rien contre l'exactitude analytique.
- Aucun autre fichier modifié, aucun `git` lancé.
