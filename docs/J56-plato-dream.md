# J-56 XENO-PLATO-DREAM - exclusion contrefactuelle A - B sur la requete seule, 0 rebuild KV

**Date:** 2026-12-15 · **Script:** `science/j56_plato_dream.py` · **Run local** (numpy, 2 coeurs).

## Methode

Un retriever gele A est piege par un cluster de leurres (10 000 cles dominees par une direction u : `25u + 0.2 bruit`) parmi 400 cles normales. La correction B estime le sous-espace piege **depuis ce que A a deja recupere** (moyenne normalisee des 8 premiers voisins - aucune re-indexation, aucune cle touchee) et orthogonalise la requete : `q' = q - (q.u_hat) u_hat`. Les requetes sont un melange : `0.8 k_cible/||k|| + 2 u + 0.1 bruit` - un vrai signal plus une composante piege.

## Resultats mesures (stdout)

| cas | piege avant | recupere apres | cos(q, k_cible) avant -> apres |
|---|---|---|---|
| avec piege | **8/8** | **8/8** | +0.3096 -> **+0.5377** |
| controle (sans piege) | 0/8 (vacuux) | 0/8 | +0.3096 -> +0.0733 |

`|u_hat . u| = 0.999343` - la direction piege est estimee a partir de 8 cles recuperees seulement.

## Claims TRUE / FALSE

- **TRUE (mesure)** : avec le piege, les 8 requetes basculent du leurre a la vraie cible apres une projection rang-1, sans toucher les cles (le KV n'est pas reconstruit : seule la requete change).
- **TRUE (mesure)** : `u` est retrouve a 0.9993 pres sans etre donne - la moyenne des cles recuperees suffit (le piege vit dans la moyenne, pas la variance : une SVD centree donne 0.0115, mesuree).
- **FALSE** : « la correction est sans cout quand il n'y a pas de piege » - au controle, cos(q, k_cible) chute de +0.31 a +0.07 : la projection retire aussi du vrai signal. Elle ne doit s'appliquer que si un piege est detecte.
- **Limite** : 1 instance, D=128, requetes construites ; la detection du piege n'est pas modelisee (on suppose qu'il y en a un).

## Comparaison au monographe

Le monographe (XENO-PLATO-DREAM) revendique 8/8 pieges -> 8/8 succes, cos 0.0459 -> 0.999613, en 3.59 ms, 0 rebuild KV. Ici : meme forme de resultat (8/8 -> 8/8, 0 rebuild), cos plus modeste (0.31 -> 0.54) car la cible est une cle parmi 10 400 en D=128 sans modele entraine - l'exclusion est prouvee, pas l'ampleur.

**Preuve CI** (run 49630568295, docs/bench/actions/j56_plato_dream.txt) : chiffres identiques au local (8/8 -> 8/8, cos 0.3096 -> 0.5377, |u_hat.u| = 0.999343, PASS) en 0.11 s de wall.
