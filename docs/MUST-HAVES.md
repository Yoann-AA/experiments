# MUST-HAVES - les 50 chantiers prioritaires

Objectif : ce qui rend ce projet précurseur, classé en trois paliers (TOP 10, TOP 25,
TOP 50), calibré pour cette machine : 2 cœurs, 16 Go, pas de GPU, plus GitHub Actions
(gratuit sur les dépôts publics). Règle : un item n'est « fait » que mesuré - un chiffre,
une commande, une preuve. Jamais déclaré.

Légende faisabilité : **L** local · **A** Actions CI · **D** dataset · **C** compute · **S** spec à lire.
Effort : ⚡ < 1 h · ⏱ une demi-journée · 🐘 plusieurs jours.

## TOP 10 - maintenant (le socle)

| # | Chantier | Pourquoi c'est précurseur | Fais. | Effort | Fini quand |
|---|---|---|---|---|---|
| M-01 | Racine du 4/16 de l'argmax XPv4 | L'écart synthétique→réel est LE résultat du Paper 2 ; sans la cause, pas de claim | L | ⚡ | verdict A/B/C prouvé avec chiffres (`docs/bench/J02-root-cause.md`) |
| M-02 | Probe int8 exacte à coût int8 (correction du biais de quantification) | Un argmax exact sans payer le FP32 : c'est l'innovation du kernel | L | ⏱ | hits int8 = hits FP32 à B=16, et speedup mesuré ≥ int8 actuel |
| M-03 | Garde-fou anti-donnée-périmée | Le `.bin` T=4096 avait été écrasé par T=8960 : tout run était faux sans erreur | L | ⚡ | un script vérifie le hash du `.bin` contre le npz avant chaque run |
| M-04 | Baseline zstd (I-05) + rapport Paper 1 final | Ferme le dernier trou du Paper 1 : XENO vs zstd vs lzma vs ZipNN sur le même checkpoint | L | ⏱ | ratios + MB/s des 4 codecs sur Qwen2.5-0.5B, roundtrip bit-exact |
| M-05 | CI comme banc principal (bench.yml) | Toute l'inférence et les benchmarks tournent là-bas, gratuitement, sans bloquer | A | ⚡ | workflow dispatchable, résultats re-committés, badge dans le README |
| M-06 | Plato sur vrais hidden states à D≠128 | Croise les deux axes jamais croisés : généralisation en D ET données réelles | L | ⏱ | s et R retrouvés sur Qwen pour D=64/128/256, cos > 0.99 |
| M-07 | XPv4 à contexte long sur la CI (T=8960, puis plus) | La courbe hits/speedup vs T est le vrai argument de rétention | A | ⏱ | courbe mesurée à T = 4096 / 8960 / au-delà |
| M-08 | J-03 : critère d'élagage alternatif (borne duale) | Le paper promet de l'élagage exact ; on n'a pas reproduit le leur | L | ⏱ | critère prouvé 0 faux négatif + taux d'élagage mesuré |
| M-09 | Dashboard complet (aucune expérience orpheline) | La crédibilité du projet tient à la traçabilité de chaque chiffre | A | ⚡ | chaque mesure a une entrée de feed + rapport, `check_feed` vert |
| M-10 | Brouillon de soumission Paper 1 (XENO) | Transforme les mesures en livrable publiable | S | 🐘 | draft avec uniquement des claims mesurés + table de résultats |

## TOP 25 - ensuite (les approfondissements)

| # | Chantier | Pourquoi | Fais. | Effort | Fini quand |
|---|---|---|---|---|---|
| M-11 | J-09 retrieval à 16M/64M sur la CI | La mémoire est le seul obstacle (runner 16 Go) | A | ⏱ | recall exact + % ouvert à 16M |
| M-12 | J-10 à 2^23 sur la CI | Pousse la queue de la courbe sous-linéaire | A | ⏱ | exactitude maintenue, temps mesuré |
| M-13 | J-33 spin-glass 28-32 qubits | La frontière exacte vs heuristique se déplace avec n | L | ⏱ | Emin exact à n plus grand, % élagué, temps |
| M-14 | Atlas XPv4 par couche/tête sur Qwen | Où l'argmax int8 casse : couche 0 seulement ou partout ? | L | ⏱ | table hits par couche |
| M-15 | XPv4 int4 vs int8 : erreur par D | Rend la dégradation quantifiée, pas anecdotique | L | ⚡ | table D × précision |
| M-16 | Plato D=1024 sur la CI | Le coût cubique passe mieux là-bas | A | ⚡ | RESULT: PASS à D=1024, temps |
| M-17 | Validation AVX-512 vs AVX2 (entiers identiques) | Un invariant silencieux s'il casse | L | ⚡ | égalité bit à bit sur bancs aléatoires |
| M-18 | J-05 Shannon RD à D plus grand | La frontière exacte tient-elle en grande dimension ? | L | ⏱ | 0 point sous Shannon, écart mesuré |
| M-19 | J-13 LID sur un 2e modèle | Le LID 809→2.5 est-il un artefact du modèle ? | L | ⏱ | même forme de courbe ou non |
| M-20 | J-25 Heston : biais non résolu | Le seul chiffre du corpus avec un biais explicite | L | ⏱ | biais < 1 SE ou biais documenté quantifié |
| M-21 | J-31 LES : 3 sous-grilles comparées | La convergence grille était « non concluante » | L | ⏱ | erreur sous-grille vs DNS par résolution |
| M-22 | J-30 exoplanet : 2e molécule | Le mask dans 1σ sur CH4 mais pas Teq : généralise ? | L | ⏱ | posterior vs MCMC sur 2e espèce |
| M-23 | XENO vs ZipNN sur Llama-3 | Un seul modèle réel ne fait pas une généralité | D | ⏱ | ratios sur un 2e checkpoint |
| M-24 | NEGATIVE-RESULTS consolidé | Les négatifs sont un actif, s'ils sont indexés | L | ⚡ | `docs/NEGATIVE-RESULTS.md` + entrée feed |
| M-25 | Repro checker local vs CI | Le CI devient la référence, le local le vérifie | A | ⚡ | `tools/repro_check.py` compare stdout hors timings |

## TOP 50 - la suite (la couverture)

| # | Chantier | Pourquoi | Fais. | Effort |
|---|---|---|---|---|
| M-26 | J-06 FMM à D=32/48 : la courbe du curse | 5.6x @D=2 → 1.0x @D=64 : où exactement ? | L | ⚡ |
| M-27 | J-07 TT à rangs plus élevés | La borne exacte tient-elle hors du faible rang ? | L | ⚡ |
| M-28 | J-08 marginalisation à 2^21 | Le 3257x était à échelle réduite | L | ⏱ |
| M-29 | J-11 CP : init multiple | Le résultat « monotone, suboptimal » mérite un contre-exemple | L | ⚡ |
| M-30 | J-12 flow : courbe de convergence en pas | Le « convergé à ~50 pas » est un point, pas une courbe | L | ⚡ |
| M-31 | J-14 repulsive : température | La KL vs référence dépend du réglage | L | ⚡ |
| M-32 | J-15 blind isometry : bruit croissant | La récupération de R tient-elle avec du bruit ? | L | ⚡ |
| M-33 | J-16 radiance : scène plus grande | 48 % de chunks ouverts : à confirmer | L | ⚡ |
| M-34 | J-17 RFF : ratio OMP vs N | 3.03x : à quelle taille ? | L | ⚡ |
| M-35 | J-18 KRR : D plus grand | Le MLP 10x meilleur : à tout réglage ? | L | ⏱ |
| M-36 | J-19 MPPI : seeds sur la CI | Le K-sweep non monotone mérite des seeds | A | ⚡ |
| M-37 | J-20 synth : grammaire plus difficile | 54 candidats exacts : sur quoi ? | L | ⏱ |
| M-38 | J-21 causal : rung 4 | Rung-3 = Rung-2 : jusqu'où ? | L | ⏱ |
| M-39 | J-22 DP : composition | e^eps exact pour une mécanisme, composé ? | L | ⚡ |
| M-40 | J-23 Kessler : orbites hautes | Fermeture 2e-13 à basse altitude | L | ⚡ |
| M-41 | J-27 CRISPR : guides réels | BVH exact mais plus lent que la brute : sur données réelles ? | D | ⏱ |
| M-42 | J-28 acoustique : hétérogénéité | 52 % de chunks : sur un milieu plus dur ? | L | ⏱ |
| M-43 | J-29 hypocenter : stations réelles | Le piège stations mortes est démontré : généralisation ? | D | ⏱ |
| M-44 | J-32 protéine : PDB réel | Le gain est prouvé sur manifold synthétique seulement | D | 🐘 |
| M-45 | J-34 forensics : autres graphes | AUC 22.4 vs 0.27 : un seul graphe | D | ⏱ |
| M-46 | J-36 audio : jauges multiples | Jauge partielle, E 1.32 vs 0.89 | L | ⏱ |
| M-47 | J-39 LoRA : rangs plus élevés | 9.7x en 8D, 1.2x plein rang : la frontière | L | ⏱ |
| M-48 | J-04 dual bounds : adversarial plus dur | 0 faux négatif : sur des cas construits pour casser ? | L | ⏱ |
| M-49 | J-35 knot : autres nœuds | Power-trace 4.6e-16 : invariant pour toute la table ? | L | ⚡ |
| M-50 | XENO sur un 3e modèle (opt-125m) | La généralité du codec se prouve par la diversité | D | ⏱ |

## Ordre d'exécution

1. Les ⚡ faisables en parallèle (subagents), en commençant par ceux du TOP 10.
2. Les ⏱ sur la CI quand le GPU n'est pas requis, en local sinon.
3. Les 🐘 en dernier, un seul à la fois.

Chaque item terminé : chiffre mesuré, rapport, entrée de feed, puis commit + push.

## État mesuré (2026-12-13)

Fait, avec le chiffre mesuré (détails dans `docs/` du dépôt) :

- **M-01** racine du 4/16 : verdict B - l'élection finale partait du `m_best` int8 surestimé (`J02-root-cause.md`).
- **M-02** (partiel) : correctif d'élection - 16/16 hits exacts avec rerank, 5.6x vs FP32 ; int8 pur 4/16.
- **M-03** : `check_i08_bin.py` vérifie le hash du `.bin` T=4096 contre le npz.
- **M-04** : I-05 clos - XENO 0.6664 vs zstd-19 0.7714 vs lzma-9 0.7078, roundtrip bit-exact.
- **M-05** : `bench.yml` dispatchable, 35 scripts en 289.8 s sur Actions, 35/35 sans échec, badges ajoutés.
- **M-09** : audit - 14 docs non référencés par le feed, dont 6 rapports J-xx-result (écart noté).
- **M-13** : J-33 exact à 28 qubits (6.1 Go de pic) ; 30q ne tient pas.
- **M-15** : int4 vs int8 par D - avec rerank exact, int4 ne dégrade rien (16/16) ; sans rerank, D=128 4/16 → 0/16.
- **M-18** : J-05 à N=800k, b=1..8 - 0 point sous Shannon, écart +0.947 (défaut +0.845).
- **M-24** : `docs/NEGATIVE-RESULTS.md` consolidé (23 sections + table récap).
- **M-26** : J-06 - le gain FMM disparaît déjà à D=8 (5.6x seulement à D=2).
- **M-27** : J-07 à tous les rangs - exactitude tenue (<=2.4e-13 jusqu'à r=16), vitesse TT > dense seulement à r=1 (1.48x) ; le vrai gain est le stockage (7-1024x).
- **M-29** : J-11 multi-init - aucun gain (meilleur moyenne -0.38 %, ~10x plus petit que l'écart entre seeds) ; le trou est l'ALS.
- **M-31** : J-14 beta 10-80 - ratio NN 1.55-1.82x, logZ -2.13 a -33.65, saturation a 50-80.
- **M-34** : J-17 a nombre de features egal - OMP approche pire le noyau que l'aleatoire (0.80-0.89x).
- **M-39** : J-22 composition - eps exact de deux Laplace (sortie agregee) = min(eps1,eps2) (+-4e-5), la somme est 50-83 % trop lache ; pour la composition jointe standard la somme est exacte a delta=0.
- **M-49** : J-35 - 58 noeuds + 8000 mots de stress, erreur max 9.5e-13 par 4 voies independantes.
- **M-11** : J-09 sur Actions a N=16M - argmax exact sur les deux jeux (9.91 % de blocs ouverts en clustered, 16.57 % en uniforme), logZ err 0, 68.9 s, mais 15.6 Go de pic : 16M est la limite du runner, pas 64M.
- **M-12** : J-10 sur Actions a 2^23 - exact (lnZ err 1.78e-15 vs 1.63e-13 du paper), top-1 100 %, O1+O2 = 0.09x du brute, 155.8 s, 12.76 Go.
- **M-16** : Plato D=1024 - PASS local en 811.7 s (s=1.85001 vs 1.85, orth_err 2.6e-10, 0 violation de bornes) ; workflow `plato.yml` pret, le temps sur runner reste a mesurer.
- **M-25** : `tools/repro_check.py` - compare le stdout local et CI (retrait en-tete/timings, tolerance) ; j22 IDENTIQUE, j07 differe de 1e-14 puis IDENTIQUE avec --atol 1e-12.
- **M-30** : J-12 (r4) sur Actions avec la courbe - minimum ~0.005 a 110-120 pas (0.0068 a 50), 0.0057 final vs 0.2360 pour le bruit (97.6 % plus pres) en 18 s.

- **M-10** : abandonne sur demande (2026-12-14) - la soumission Paper 1 (XENO) est retiree du focus ; le brouillon docs/PAPER1-DRAFT.md reste dans le repo.

## TOP 10 clos le 2026-12-15

- **M-02** : probe int8 exacte - shortlist int8 top-K=16 + rescore exact FP32 des <=64 candidats : 16/16 hits a B=16 (contre 4/16 pur), mais le critere de vitesse n'est pas rempli (jamais plus rapide que l'int8, +0-12 % median) ; exactitude empirique (rang pire 10-11), pas une preuve pire-cas (`M02-int8-probe.md`).
- **M-06** : Plato sur vrais hidden states Qwen - PASS a D=64/128/256 (cos 0.99999, s a 2e-4 de 1.85, 0 borne violee ; `M06-plato-real-dims.md`).
- **M-07** : courbe XPv4 vs T sur Actions (2048/4096/8192/8960) - hits et cos invariants, speedup 1.0x -> 3.0x quand les checks plafonnent a 2907 (`M07-long-context-actions.md`).
- **M-08** : borne duale J-03 - 0 faux negatif sur 108 runs, 82.6 % de blocs ouverts vs 93.7 % (balle) a delta=1e-2, pas uniformement plus serree, pas de gain de vitesse (`J03-dual-bound.md`).
- **M-09** : dashboard complet - 34 entrees feed ajoutees (48 -> 84 experiences), check_feed vert, aucun rapport de mesure orphelin (`M09-feed-completeness.md`).
- **M-23** : XENO vs ZipNN sur LFM3-1.7B (Llama-3 substitue, licence HF) - XENO 0.6651 meilleur des 4 codecs (lzma 0.7043, ZipNN 0.7125, zstd 0.7720), bit-exact, 2x plus rapide que ZipNN (`LFM3-xeno-vs-zipnn.md`).
- **M-20** : biais Heston - a 400 pas le +1.77 SE du registre est le bruit d'une graine (+0.06 SE sur 4 autres graines, signes melanges) ; a 100 pas un biais de discretisation systematique existe (+4.0 SE, +0.0077), coherent avec O(dt) (`M20-heston-bias.md`).
- **M-21** : J-31 LES 3 sous-grilles vs reference fine - pas de convergence monotone (n=64 pire que n=32 a graine 0, ordre Richardson change de signe entre graines) ; resultat negatif honnete, la reference n=256 n'est pas un DNS converge (`M21-les-subgrids.md`).
- **M-41** : J-27 guides TP53 reels - Z exact, 21/2497 feuilles, BVH 28x plus lent que la brute (`J27-real-guides.md`).
- **M-42** : J-28 acoustique heterogene - le bruit fait chuter l'elagage 51.8 % -> 26.1 %, suppression 4.9x -> 14.9x, 0 mismatch oracle /20 (`J28-hetero.md`).
- **M-43** : J-29 stations Parkfield reelles - exact a 3.6e-14 km, residu 0.00, ecart demix 6.28 km, elagage degrade a 41.41 % (`J29-real-stations.md`).
- **M-44** : J-32 ensemble NMR PDB 1D3Z - noyau 0.077 A contre R1 0.089, 66 % d'elagage (`J32-real-pdb.md`).
- **M-45** : J-34 graphes reels - precision top-8 0.52 -> 0.00/0.16, ratio N_eff toujours 367/19 (`J34-real-graphs.md`).