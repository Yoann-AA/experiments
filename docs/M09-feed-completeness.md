# M-09 - Dashboard complet (aucune expérience orpheline)

Date : 2026-12-15 · Machine : Windows, 2 cœurs, 16 Go · `python docs/check_feed.py`

## Méthode

Un doc est « orphelin » si son nom de fichier n'apparaît nulle part dans
`docs/feed.json` (ni comme `report`, ni dans un `detail`). Contrôle fait sur
l'ensemble des `docs/*.md`, puis lecture de chaque doc pour décider s'il
rapporte une mesure réelle ou s'il est méta/infrastructure.

- Avant : **41 docs non référencés** (dont 11 rapports J/I et 21 rapports M-*
  de chantiers MUST-HAVES).
- Après : **10 docs non référencés**, dont **aucun rapport de mesure**
  (liste et raisons plus bas ; 11 en comptant ce rapport M-09 lui-même, méta).
- Le feed passe de 48 à **82 expériences**.

Le chiffre 14 de l'audit précédent correspondait à un périmètre plus étroit ;
le contrôle strict sur tous les `docs/*.md` en trouvait 41 au début de cette passe.

## Entrées ajoutées (34)

### Rapports J / I (12)

| id feed | rapport | domaine |
|---|---|---|
| J-26 | `J-26-result.md` | ml |
| J-27 | `J-27-result.md` | retrieval |
| J-30 | `J-30-result.md` | ml |
| J-31 | `J-31-result.md` | ml |
| J-32 | `J-32-result.md` | retrieval |
| J-36 | `J-36-result.md` | ml |
| J-02-int4 | `J02-int4-vs-int8.md` | attention |
| J-02-root | `J02-root-cause.md` | attention |
| J-05-scaleup | `J05-scaleup.md` | compression |
| J-27-real | `J27-real-guides.md` | retrieval |
| J-32-pdb | `J32-real-pdb.md` | retrieval |
| J-03-dual | `J03-dual-bound.md` | attention |

### Rapports M-* (22)

| id feed | rapport | domaine |
|---|---|---|
| M-02 | `M02-int8-exact.md` | attention |
| M-06 | `M06-plato-real-D.md` | plato |
| M-06-dims | `M06-plato-real-dims.md` | plato |
| M-07 | `M07-long-context.md` | attention |
| M-07-actions | `M07-long-context-actions.md` | attention |
| M-08 | `M08-j03-dual-bound.md` | attention |
| M-14 | `M14-xpv4-atlas.md` | attention |
| M-16 | `M16-plato-ci.md` | plato |
| M-17 | `M17-avx512.md` | attention |
| M-19 | `M19-lid-2models.md` | lid |
| M-22 | `M22-exoplanet-2nd.md` | ml |
| M-25 | `M25-repro-check.md` | ml |
| M-28 | `M28-j08-scaleup.md` | ml |
| M-32 | `M32-j15-noise.md` | retrieval |
| M-33 | `M33-j16-scale.md` | vision |
| M-35 | `M35-j18-scaleup.md` | ml |
| M-37 | `M37-j20-grammar.md` | ml |
| M-38 | `M38-j21-rung4.md` | ml |
| M-40 | `M40-j23-orbits.md` | ml |
| M-46 | `M46-j36-gauges.md` | ml |
| M-47 | `M47-j39-ranks.md` | ml |
| M-48 | `M48-j04-adversarial.md` | retrieval |

Chaque `metric` / `detail` est recopié du rapport cité : aucune valeur n'a été
inventée ni extrapolée, et aucun script n'a été ré-exécuté pour cette passe.
`date` = date indiquée dans le doc quand il y en a une, sinon date de dernière
écriture du fichier. `domain` = classement éditorial selon le sujet du doc.

## Docs laissés hors feed (10)

| doc | raison |
|---|---|
| `MASTER.md` | généré depuis `feed.json` (`gen_master.py`), pas une mesure |
| `MUST-HAVES.md` | plan des 50 chantiers |
| `PLAN-PLATO.md` | plan |
| `PAPER1-DRAFT.md` | brouillon de soumission |
| `PARTICIPATE.md` | guide de contribution |
| `IMPROVEMENTS.md` | liste d'idées d'amélioration |
| `NEGATIVE-RESULTS.md` | index consolidé de résultats négatifs déjà au feed |
| `XPv4-CI.md` | infrastructure CI (workflow), pas une expérience |
| `paper1-benchmark-report.md` | synthèse de I-02/I-03/I-04/I-06/G1/G2-G4, déjà au feed avec leurs rapports |
| `M36-mppi-seeds.md` | **aucune mesure** : run interrompu, tableau « non mesuré » |

## Sortie réelle de check_feed

```
$ python docs/check_feed.py
feed ok: 82 experiments, 10 domains, 1 agents, all reports and README links resolve
exit=0
```

## Risque résiduel

- **Instantané.** D'autres sessions écrivaient des docs en parallèle pendant
  cette passe (`J03-dual-bound.md`, `M06-plato-real-dims.md`,
  `M07-long-context-actions.md` sont apparus en cours de route et ont été
  intégrés). Un doc créé après cet instantané ne serait pas couvert : relancer
  `python docs/check_feed.py` et le contrôle des orphelins.
- **Contenu recopié, pas re-mesuré.** `check_feed.py` valide la structure, les
  domaines, les ids et l'existence des rapports ; il ne prouve pas que
  `metric`/`detail` correspondent au rapport. Une révision ultérieure d'un
  rapport rendrait l'entrée du feed périmée.
- **Classement éditorial.** L'attribution des domaines (attention, retrieval,
  ml, plato, lid, vision, compression) est un jugement sur le sujet du doc,
  pas une donnée du rapport.
- Aucun `git` lancé ; seuls `docs/feed.json` et ce document ont été modifiés.
