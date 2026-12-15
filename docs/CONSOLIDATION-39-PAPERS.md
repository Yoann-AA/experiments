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

- **R1 - conflit inter-rapports J-02** : le rerank a D=128 donne 16/16 dans
  `J02-int4-vs-int8.md:66` mais 4/16 dans `J02-root-cause.md:51` - meme flag, meme fichier de
  donnees, meme ck=2907. Seul un rerun trancherait ; les deux builds int8 sans rerank
  concordent (4/16).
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
