# M37 · J-20 synthèse de programme : sur quoi tient le « 54 candidats exacts » ?

- **Script :** `experiments/science/j20_program_synth.py` (principal), `j20b_synth_grammar.py`, `j20c_synth_repair.py`
- **Machine :** Windows, 2 cœurs, 16 Go
- **Contexte registre :** `experiments/docs/ws/W4.md` (J-20, « M (54 candidats, exact) »),
  `experiments/docs/MUST-HAVES.md` (M-37), `experiments/docs/J-batch6-fmm-synth.md` (§ J-20).
- Tous les chiffres ci-dessous sont mesurés sur cette machine ; aucun n'est repris d'un run antérieur
  (le registre était sur ubuntu-latest).

## 1. Ce que fait le script (lu et exécuté tel quel)

**Grammaire.** Expression à deux entrées `a`, `b`, feuilles `{a, b, 0, 1}`, opérateurs binaires `{+,-,*}`,
profondeur maximale 3 (boucle `range(1, 4)`), cible cachée `a*a + b`.

**Recherche.** Énumération par profondeur : à chaque niveau on combine toutes les paires d'expressions
déjà gardées × chaque opérateur.

**Élagage = dédoublonnage sémantique.** Une expression n'est gardée que si sa *signature* (le vecteur
de ses valeurs sur les 25 exemples `a,b ∈ 0..4`) est nouvelle. Deux programmes qui donnent les mêmes
sorties sur les exemples sont fusionnés en un seul représentant : c'est là que passe tout le travail.
`explored` = taille du pool final de signatures uniques.

**Vérification de l'exactitude.** Une expression est « exacte » si sa signature égale la cible
sur les 25 exemples ; le programme trouvé est ensuite ré-exécuté par `eval` sur les 25 exemples
(`matches all examples: True`). Limite : c'est un ajustement sur exemples finis, pas une preuve
d'équivalence (J-20b et J-20c montrent d'ailleurs que plusieurs programmes distincts s'ajustent,
et J-20c ajoute une vérification de généralisation sur grille non vue).

### Résultats de la re-exécution (identiques au registre)

| script | sortie mesurée |
|---|---|
| J-20 | `unique candidate programs explored: 54`, `synthesized: (b + (a * a))`, `matches all examples: True` |
| J-20b | dedup 3.0x (52 706 bruts → 17 610 gardés), `+(min(a, b), max(*(a, a), *(b, b)))`, `matches all examples: True` |
| J-20c | 49 tests, `+(max(a, 0), max(b, 0))`, `fits all tests: True  generalizes to 121 unseen points: True` |

### Sur quoi exactement tient le 54 ?

Ventilation mesurée (à `J20_OPS=+,-,*`, `J20_MAXDEPTH=3`, mode non exhaustif) :

| étape | brut | signatures nouvelles | pool cumulé | exacts |
|---|---|---|---|---|
| graines `{a,b,0,1}` | – | 4 | 4 | 0 |
| profondeur 1 | 48 | 18 | 22 | 0 |
| profondeur 2 | 82 | 32 | **54** | 1 |

- 54 = 4 graines + 18 (profondeur 1) + 32 (profondeur 2). Le pool est déjà **saturé** à la profondeur 2 :
  sur les 22 expressions disponibles, 22 × 22 × 3 = 1 452 combinaisons brutes (dont 82 calculées avant
  le premier succès) se réduisent à 32 nouvelles signatures.
- Le premier succès arrive à la profondeur 2 (`(b + (a * a))`), donc la profondeur 3 n'est jamais atteinte
  par défaut. En mode exhaustif (comptage complet) à profondeur 2 : **1 seule expression exacte** pour
  `{+,-,*}`.
- Le nombre 54 est donc un petit chiffre : le pool entier tient en 54 signatures sur 25 exemples.
  Ce n'est pas une mesure de « difficulté » mais la taille d'un espace de valeurs déjà effondré par dedup.

## 2. Grammaire plus difficile

Édition minimale : options par variables d'environnement dans `j20_program_synth.py` (`J20_GRID`,
`J20_OPS`, `J20_CONSTS`, `J20_MAXDEPTH`, `J20_EXHAUSTIVE`, `J20_MAXPOOL`). **Défaut inchangé et
re-vérifié** : sans variable d'environnement, la sortie est exactement `54` et `(b + (a * a))`,
comme l'original ; avec les valeurs par défaut passées explicitement (`J20_GRID=5 J20_OPS=+,-,*
J20_MAXDEPTH=3`), même sortie `54`.

- « exacts » = nombre d'expressions **distinctes** dont la signature égale la cible (mode
  `J20_EXHAUSTIVE=1`, qui parcourt tout au lieu de s'arrêter au premier succès). En mode par défaut,
  « exacts » vaut 1 par construction (premier trouvé), donc seul le mode exhaustif mesure.
- « explorés » = taille du pool de signatures uniques (même définition que le 54).
- Les lignes non exhaustives s'arrêtent au premier succès : pas de comptage d'exacts exhaustif.

| grammaire (env) | exacts | explorés | temps |
|---|---|---|---|
| **défaut** `{+,-,*}`, profondeur ≤3, non exhaustif | 1 (premier trouvé) | **54** | < 0,01 s |
| `{+,-,*}`, grille 8 (64 exemples), profondeur ≤3 | 1 (premier trouvé) | 54 | 0,03 s |
| `{+,-,*}`, constantes `{2,3,-1}` ajoutées, profondeur ≤3 | 1 (premier trouvé) | 120 | < 0,01 s |
| `{+,-,*,max,min}`, exhaustif, profondeur ≤2 | **3** | 957 | 0,22 s |
| `{+,-,*,max,min,%}`, exhaustif, profondeur ≤2 | **3** | 1 707 | 0,17 s |
| `{+,-,*,max,min}`, constantes `{2,-1}`, grille 7 (49 exemples), exhaustif, profondeur ≤2 | **3** | 2 279 | 1,00 s |
| `{+,-,*,max,min}`, grille 3 (9 exemples), exhaustif, profondeur ≤3 | **1 151** | 391 203 | 87,22 s |
| `{+,-,*,max,min}`, exhaustif, profondeur ≤3 | non mesuré | non mesuré | > 170 s, tué |

Commandes exactes (PowerShell) :

```powershell
python experiments/science/j20_program_synth.py
$env:J20_GRID="8"; python experiments/science/j20_program_synth.py; Remove-Item Env:J20_GRID
$env:J20_CONSTS="2,3,-1"; python experiments/science/j20_program_synth.py; Remove-Item Env:J20_CONSTS
$env:J20_OPS="+,-,*,max,min"; $env:J20_EXHAUSTIVE="1"; $env:J20_MAXDEPTH="2"; python experiments/science/j20_program_synth.py; Remove-Item Env:J20_OPS,Env:J20_EXHAUSTIVE,Env:J20_MAXDEPTH
$env:J20_OPS="+,-,*,max,min,%,"; $env:J20_EXHAUSTIVE="1"; $env:J20_MAXDEPTH="2"; python experiments/science/j20_program_synth.py; Remove-Item Env:J20_OPS,Env:J20_EXHAUSTIVE,Env:J20_MAXDEPTH
$env:J20_OPS="+,-,*,max,min"; $env:J20_EXHAUSTIVE="1"; $env:J20_MAXDEPTH="2"; $env:J20_CONSTS="2,-1"; $env:J20_GRID="7"; python experiments/science/j20_program_synth.py; Remove-Item Env:J20_OPS,Env:J20_EXHAUSTIVE,Env:J20_MAXDEPTH,Env:J20_CONSTS,Env:J20_GRID
$env:J20_OPS="+,-,*,max,min"; $env:J20_EXHAUSTIVE="1"; $env:J20_GRID="3"; python experiments/science/j20_program_synth.py; Remove-Item Env:J20_OPS,Env:J20_EXHAUSTIVE,Env:J20_GRID
```

## 3. Vérification des programmes « exacts »

- Le mécanisme d'exactitude du script est vérifié : chaque signature est comparée à la cible sur tous
  les exemples, puis le programme trouvé est ré-exécuté (`eval` / callable) sur ces exemples
  (`matches all examples: True` dans tous les runs ci-dessus).
- J-20b est le cas instructif : le programme synthétisé `+(min(a, b), max(*(a, a), *(b, b)))` est
  **différent** de la cible `max(a*a+b, a+b*b)` mais satisfait les 16 exemples ; c'est l'ambiguïté
  classique de la synthèse par exemples. J-20c la traite en vérifiant la généralisation sur
  une grille non vue (121 points) contre la spécification : `True`.
- Chaque « exact » mesuré en mode exhaustif (3 pour `{+,-,*,max,min}`) est une expression dont la
  signature égale la cible sur les 25 exemples ; le compteur n'a pas été validé indépendamment
  expression par expression.

## 4. Verdict

- **Le 54 est VRAI et reproductible** sur cette machine (`54`, `(b + (a * a))`), et il se décompose
  exactement en 4 + 18 + 32 ; le pool sature à la profondeur 2, où 1 452 combinaisons brutes
  se réduisent à 32 signatures.
- **Le 54 ne mesure pas la difficulté de la tâche.** En durcissant la grammaire sans quitter le budget :
  - avec `{max,min}` (2 opérateurs de plus), le nombre d'expressions exactes monte de 1 à 3 ;
  - avec `%` de plus, il reste 3 (1 707 explorés) ;
  - avec constantes et 49 exemples, il reste 3 (2 279 explorés, 1,00 s) ;
  - en profondeur 3 exhaustive sur 9 exemples seulement, il explose à **1 151 exacts** pour
    391 203 explorés en 87 s : sur peu d'exemples, presque tout programme « exact » l'est par
    coïncidence, donc l'exactitude sur exemples finis ne discrimine presque rien.
- **Non mesuré :** la profondeur 3 exhaustive à 25 exemples et 5 opérateurs dépasse 170 s sur
  2 cœurs (processus tué) ; le comptage exhaustif complet de cette configuration n'a donc pas été
  obtenu.
- Le mécanisme qui fait vraiment le travail est le **dédoublonnage sémantique** (2,9–4,3x par
  niveau dans J-20b), pas la taille de la grammaire.
