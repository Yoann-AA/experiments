# M22 - J-30 retrieval exoplanetaire : 2e espece (H2O) au lieu de CH4

Question : le mask actif est dans 1 sigma sur la molecule mais pas sur Teq (cas CH4,
`docs/goal/J-30-result.md`). Ce comportement est-il general a une autre espece, ou
propre au CH4 ?

## Setup (meme modele jouet, meme echelle reduite)

- `d = 32` bandes, 0.60-5.30 um, `sigma = 0.05`, grille 64x64 sur l'abondance [-4,0]
  x Teq [500,2000] K, verite `(-2.1, 1250 K)`, meme graine (`12345`) donc
  **meme realisation de bruit** dans les deux cas (premier tirage du RNG).
- CH4 : `logH2O` fixe a -3.0, mask = 4 canaux autour de 2.3 um -> indices [9,10,11,12]
  (1.965-2.419 um).
- H2O : `logCH4` fixe a -3.0, mask = 4 canaux autour de 1.4 um (1.1, 1.25, 1.4, 1.55)
  -> indices [3,4,5,6] (1.055-1.510 um). Meme 4/32 = 12.5 % masque.
- Reference MCMC : Metropolis 1e5 pas (1e4 de burn-in), meme posterior (dims actives).

## Commande exacte

Depuis `C:\Users\Yuri\Documents\papersclean` :

```
python experiments\science\j30_exoplanet_retrieval.py
python experiments\science\j30_exoplanet_retrieval.py --m22
```

`--m22` est l'ajout minimal (bloc optionnel en fin de script) ; sans le drapeau la
sortie par defaut est **identique, verifiee** a celle du registre (meme texte, memes
nombres).

## Tableau 1 - posterior mask (grille exacte, dims actives) vs MCMC

ecart sigma = (moyenne mask - moyenne MCMC) / ecart-type MCMC.

| espece | param | mask (moyenne +/- ecart-type) | MCMC (moyenne +/- ecart-type) | ecart sigma |
|---|---|---|---|---|
| CH4 | logCH4 | -2.479 +/- 0.738 | -2.457 +/- 0.734 | -0.03 |
| CH4 | Teq | 1086.6 +/- 408.7 K | 1112.9 +/- 411.7 K | -0.06 |
| H2O | logH2O | -2.578 +/- 0.725 | -2.555 +/- 0.722 | -0.03 |
| H2O | Teq | 1099.6 +/- 411.6 K | 1131.5 +/- 413.2 K | -0.08 |

Les deux posteriors mask concordent avec leur MCMC a < 0.1 sigma : le posterior
n'est pas biaise par le mask, dans les deux cas.

## Tableau 2 - estimateur ponctuel B (argmin mask actif) vs MCMC

ecart sigma = (B - moyenne MCMC) / ecart-type MCMC ; couverture 1 sigma calculee
comme dans le script contre l'ecart-type du posterior mask.

| espece | param | mask B (argmin) | MCMC moyenne | ecart sigma | dans 1 sigma |
|---|---|---|---|---|---|
| CH4 | logCH4 | -1.778 | -2.457 | +0.93 | oui (0.95) |
| CH4 | Teq | 500.0 K | 1112.9 K | -1.49 | non (1.44) |
| H2O | logH2O | -1.841 | -2.555 | +0.99 | non (1.02) |
| H2O | Teq | 500.0 K | 1131.5 K | -1.53 | non (1.46) |

(MCMC accepte 86 % pour CH4, 87 % pour H2O.)

## Verdict

**Le comportement se generalise, qualitativement.** Pour les deux especes :

- la molecule est a ~1 sigma de la moyenne MCMC (0.93 pour CH4, 0.99 pour H2O) -
  c'est borderline dans les deux cas, et strictement hors 1 sigma pour H2O ;
- **Teq est a ~1.5 sigma dans les deux cas** (1.49 CH4, 1.53 H2O), jamais dans
  1 sigma, et l'argmin tombe exactement sur la borne basse de la grille (500 K) ;
- le posterior lui-meme concorde avec le MCMC (< 0.1 sigma) : l'ecart sur Teq vient
  de l'estimateur ponctuel bloque sur la borne, pas d'un biais du mask.

Donc "mask dans 1 sigma sur la molecule mais pas sur Teq" n'est pas propre au CH4 :
la partie "molecule OK / Teq non" se reproduit avec H2O. Seul le "dans 1 sigma" de
la molecule est marginal, pas franc.

## Limites (non testees)

- Un seul cas par espece : un seul mask, une seule graine, modele jouet 3-Gaussiennes.
- Le mask H2O (1.06-1.51 um) est a l'extremite courte ou le terme Teq en (0.6/lam)^4
  est le plus fort : l'echec sur Teq pourrait venir de la position du mask autant que
  de l'espece. Un controle (H2O retrieve avec le mask du CH4) n'a pas ete lance.
- Rien de la vraie donnee JWST, du vrai transfert radiatif ni de la grille 2^20.
