# Consolidation des 39 papers (J-*)

**Date:** 2026-12-15 · **Scope:** 43 entrees feed J-* (39 papers + 6 variantes scale-up/reel),
~28 rapports sous `docs/`.

## Regle d'audit (par entree)

Pour chaque entree J-* de `docs/feed.json` :
1. **Chiffre -> rapport** : chaque nombre de `metric` et `detail` doit apparaitre dans le rapport
   cite (ou etre une somme/agregation exacte de nombres qui y sont). Sinon : DEFAUT.
2. **Rapport -> lui-meme** : le resume du rapport contredit-il une de ses sections de correction
   posterieure (pattern I-09 : cause retiree mais encore affirmee) ? Sinon : DEFAUT.
3. **Pointeur** : le rapport cite contient-il bien les chiffres cites ? Sinon : DEFAUT.
4. **Obsolescence** : une section plus recente du rapport invalide-t-elle l'entree feed sans
   que l'entree le dise ? Sinon : DEFAUT.
5. Verdict par claim : TRUE / FALSE / UNVERIFIABLE, avec fichier:ligne.

## Repartition du swarm (6 parts, non chevauchantes)

- part A : J-51, J-15, J-14, J-18, J-12, J-13, J-19
- part B : J-17, J-39, J-04, J-05, J-35, J-07, J-11
- part C : J-08, J-22, J-23, J-24, J-20, J-21, J-06
- part D : J-38, J-37, J-25, J-09, J-33, J-34, J-16
- part E : J-28, J-29, J-10, J-26, J-27, J-30, J-31
- part F : J-32, J-36, J-02-int4, J-02-root, J-05-scaleup, J-27-real, J-32-pdb, J-03-dual

Chaque subagent ecrit son fragment dans `docs/consolidation/J-part<X>.md` (pas de git, pas
d'edition de `docs/feed.json`). Le parent fusionne les fragments dans
`docs/CONSOLIDATION-39-PAPERS.md`, corrige les derives constatees dans le feed, et garde le
reste comme residus documentes.

## Critere de fin

Chaque entree a un verdict ; chaque DEFAUT est soit corrige dans le feed, soit documente avec
sa preuve ; la synthese liste les papers without defect et les residus.
