# Consolidation des 39 papers (J-*) - synthese

**Date:** 2026-12-15 · **Methode:** swarm de 6 parts non chevauchantes (A-F), 43 entrees
J-* du feed, ~28 rapports · **Plan et regle d'audit:** `docs/consolidation/PLAN.md` ·
**Fragments:** `docs/consolidation/J-part{A..F}.md`

## Bilan

| part | entrees | defauts feed | notes |
|---|---|---|---|
| A | 7 | 3 | J-51 x2 (signe du 3e brut, cause rang-128 non etablie), J-19 (attribution du sweep 5 graines) |
| B | 7 | 3 | J-35 (« 58 named » faux), J-07 (plage stockage), J-11 (hypothese presentee comme fait) |
| C | 7 | 2 | J-22 (pointeur round-2), J-24 (precision 1e-13 vs 5.95e-13) |
| D | 7 | 1 | J-37 (7e-7 = T4, pas CPU) ; 2 incoherences internes aux rapports |
| E | 7 | 0 | - |
| F | 8 | 0 | 1 conflit inter-rapports non resolu (voir residus) |
| **total** | **43** | **9** | **tous corriges dans `docs/feed.json`** (commit `5911f5a`) |

9 defauts sur 43 entrees (21 %) ; aucun nombre fabrique ni faux sur les ~350 claims
verifiees : les defauts sont des attributions, des libelles et des causes non etablies,
pas des mesures inventees.

## Residus documentes (non corriges, avec preuve)

- **R1 - conflit inter-rapports J-02 : RESOLU par la CI** (run `49544958838`, 2026-12-15) : le
  rerank FP32 a T=4096, D=128 redonne 16/16 a B=16 (`docs/bench/actions/xpv4_rerank_T4096.txt`,
  cos 1.000000) - `J02-int4-vs-int8.md:66` a raison, le 4/16 de `J02-root-cause.md:51` est perime.
- **J-18 « best KRR »** : 0.0910 (controle gamma) vs 2.2452 (meilleur du sweep k x lambda)
  selon le rapport lu - les deux rapports se contredisent.
- **Arrondis non verbatim** (non bloquants, listes par part) : ex. 1.8e-15 pour 1.78e-15.
- **J-31** : « patches » dans le feed, « cells » dans le rapport.
- **J-batch2-rff-synapse.md** (J-39) n'est pas marque obsolete alors que J-batch8 le remplace.

## Ce qui n'a pas ete verifie

- Aucun script n'a ete re-execute : les nombre des rapports sont pris comme imprimes.
- Les rapports compagnons non cites par les entrees (M28, M40, M37, M38) n'ont pas ete
  audites dans cette passe.
- Les claims GPU/T4 n'ont pas ete re-mesures (machine sans GPU) : verifies contre le rapport T4.

---

# Couche 2 : specs originales (Desktop/PROMPTS) vs resultats livres

**Methode:** 5 parts non chevauchantes, 40 specs, chaque claim de tete de la spec confrontee a la valeur mesuree du rapport.
Verdicts : CIBLE ATTEINTE / ECART DOCUMENTE (le rapport le dit) / ECART NON DOCUMENTE (le chiffre differe sans commentaire) / NON TESTE.
Fragments : docs/consolidation/SPEC-part{1..5}.md

| groupe | claims | atteinte | ecart doc. | ecart NON doc. | non teste |
|---|---|---|---|---|---|
| 1 | 47 | 13 | 11 | 0 | 23 |
| 2 | 35 | 0 | 2 | **5** | 28 |
| 3 | 54 | 8 | 33 | 0 | 13 |
| 4 | 53 | 17 | 15 | 0 | 21 |
| 5 (+3 META, 6 NON LIVRE) | 44 | 4 | 6 | **1** | 24 |
| **total** | **233** | **42** | **67** | **6** | **109** |

## Lecture

- **TRUE :** les mecanismes d'exactitude se reproduisent (Dinkelbach exact, BVH = brute 5.3e-16, 0/20 oracle acoustique, invariants J-37 tous exacts, DP/Laplace, integration conservante).
- **TRUE :** les chiffres de tete (latences, speedups, echelles 1M/2^20/40 qubits, memoire GPU) ne se reproduisent pas - 109 non testes et 67 ecarts, presque tous a echelle reduite.
- **FALSE :** << tout ecart est documente >> - 6 claims sur 233 (2.6 %) sont des ecarts silencieux, concentres dans le groupe 2 : Kessler/3-body/Heston/DP-oracle mesurent une propriete voisine mais pas la cible numerique de la spec (ex. Heston : call europeen au lieu des exotiques/Greeks), et J-17 change N, D et le temps sans commentaire. Groupe 5 : la substitution d'estimateur Ricci (Levina-Bickel LID) est marquee TRUE sans reserve.
- **Limite :** les specs sont des objectifs pleine echelle ; les runs sont a echelle reduite sur 2 coeurs. Le comptage depend de la policy << nomme l'ecart >> ; les valeurs citees, elles, sont exactes et verifiables.
- **Pas de paper :** MIRACULUS (4 moteurs), BEYONDSOTA et BASEFORRESEARCHPROMPT sont des fichiers meta/idees sans livrable.
