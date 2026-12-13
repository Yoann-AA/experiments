# Prompt benchmark: APEX-KERNEL vs pile actuelle vs fusion

Date: 2026-12-13. 3 conditions x 3 taches verifiables, 9 executions independantes
(subagents), puis notation objective par l'assistant.

## Conditions

- **P_A** APEX-KERNEL v1 (texte verbatim de l'utilisateur).
- **P_B** pile actuelle reconstruite: Auditor (verdicts TRUE/FALSE/UNVERIFIABLE) + Pareto Caveman.
  Ponytail a ete desactive par l'utilisateur avant le lancement, il n'est pas dans P_B.
- **P_C** fusion (3e prompt): Sentinel-APEX v1 = identite d'auditeur verifiable + compression
  structurale + execution honnete + cloture en 2 lignes. Texte complet dans `PROMPTS.md`.

## Taches

T1 code (`topk_margin` + asserts), T2 comptage de domaines dans `feed.json`, T3 diagnostic d'un
`argmax` quantifie qui masque le vrai gagnant.

## Resultats mesures

| Condition | T1 cas caches | T1 asserts fournis | T1 lignes de code | T2 (10 domaines) | T3 defaut principal | T3 defauts extra | T3 verifie par execution |
|---|---|---|---|---|---|---|---|
| P_A APEX | 7/7 | passent | 31 | exact | oui | note `round()` | non (le dit honnetement) |
| P_B pile | 7/7 | passent | 23 | exact | oui | note `-inf` vs `-1e9` | oui (affirme, voir limite) |
| P_C fusion | 7/7 | passent | 13 | exact | oui | 2e defaut: troncature `int()` sur negatifs | oui (affirme, voir limite) |

Details verifiables:

- T1: le harnais `t1_score.py` teste 7 cas jamais montres (egalites, k=1, k=len, flottants, un seul
  element): les trois implementations passent 7/7. La difference est la taille: 31 / 23 / 13 lignes.
- T2: les trois reponses donnent les 10 domaines exacts (attention=3, compression=7, control=2,
  finance=2, generative=3, lid=2, ml=19, plato=3, retrieval=4, vision=2), verifies par script.
- T3: les trois identifient le coeur (quantification entiere + `>` strict -> egalite -> premier index).
  P_C ajoute un defaut secondaire vrai (int() tronque vers zero: `argmax_q([-0.004,-0.003])` renvoie 0).
  P_A declare ne pas avoir execute; P_B et P_C affirment avoir execute et citent `[50, 50]` (coherent).

## Verdict

TRUE: sur ces taches, la justesse est au plafond pour les trois (9/9 cellules correctes); aucune
condition ne se distingue par la justesse.

Differences mesurees: P_C produit la meme justesse avec le moins de code (13 lignes vs 23 vs 31)
et le plus de defauts trouves; P_A est la plus verbose en code et la seule a ne pas executer.

FALSE: aucune des trois n'est "meilleure" au sens statistique - n=1 par cellule, 3 taches, et les
subagents heritent du system prompt de base commun. Ceci mesure l'effet marginal du texte, pas un
prompt nu.
