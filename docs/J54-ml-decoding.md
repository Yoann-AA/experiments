# J-54 XENO-HOLOGRAPHIC-CRYPT - decodage MAP exact et postérieurs soft-LLR a la limite de Shannon

**Date:** 2026-12-15 · **Script:** `science/j54_ml_decoding.py` · **Run local** (numpy, 2 coeurs) et **run Actions `49552317343`** (`docs/bench/actions/j54_ml_decoding.txt`, valeurs identiques au local - script deterministe).

## Methode

Code lineaire binaire aleatoire [20,10] (1024 mots de code, distance minimale mesuree 4), canal BSC(p). Chaque mot de code est enumere, donc le decodage ML est exact (distance de Hamming minimale), le posterior par bit est exact et le LLR `L_i = log P(c_i=0|y)/P(c_i=1|y)` est une sortie douce exacte. 2000 essais par p.

Trois controles au-dela de la courbe d'erreur :
1. **calibration** : parmi les bits de |LLR| donne, la probabilite d'erreur predite `1/(1+e^|LLR|)` doit egaler le taux d'erreur observe (vrai seulement si le posterior est exact) ;
2. **optimalite ML** : le taux d'erreur bloc du ML exact <= celui d'un decodeur syndrome (table de coset leaders) ;
3. **Shannon** : le seuil mesure est compare a la capacite `C(p) = R`.

## Resultats mesures (stdout)

| p | C(p) | R<C ? | err bloc ML | err bloc syndrome | BER ML |
|---|---|---|---|---|---|
| 0.02 | 0.859 | oui | 0.0065 | 0.0075 | 0.0014 |
| 0.05 | 0.714 | oui | 0.0475 | 0.0505 | 0.0123 |
| 0.08 | 0.598 | oui | 0.1560 | 0.1570 | 0.0427 |
| 0.10 | 0.531 | oui | 0.2080 | 0.2215 | 0.0603 |
| 0.11 | 0.500 | oui (limite) | 0.2930 | 0.2855 | 0.0848 |
| 0.12 | 0.471 | non | 0.3260 | 0.3225 | 0.0964 |
| 0.15 | 0.390 | non | 0.4805 | 0.4735 | 0.1475 |

Limite de Shannon pour R=0.50 : **p* = 0.111**. Egalites de distance : 2651 mots sur 14000 (19 %).

Calibration (bin de |LLR|) : 6 bins sur 7 concordent avec la prediction dans le bruit d'echantillonnage ; le bin le plus bas (929 bits) donne 0.418 observe contre 0.383 predit (+2.2 sigma, non significatif sur 7 bins).

## Claims

- **TRUE (mesure)** : le decodeur ML exact et le decodeur syndrome sont egaux dans le bruit a 2000 essais - les deux decodeurs du plus proche mot de code, seules les egalites de distance les departagent.
- **TRUE (mesure)** : les postérieurs exacts sont calibres : pour un mot recu **sans egalite**, la probabilite d'erreur predite par le LLR egale l'erreur observee (0.399 vs 0.403 au bin le plus bas) ; l'ecart residuel vient du departage des egalites, pas du posterior (un departage par la decision de Bayes du bit le reduit a ~2 sigma).
- **FALSE** : « a n=20, le decodage ML est proche de la limite de Shannon ». A p=0.11 (la limite), l'erreur bloc est encore 29 % ; il faut descendre a p=0.02 pour 0.65 %. C'est le trou de longueur finie - n=20 avec dmin=4 est tres loin de la capacite asymptotique.
- **Limite** : un seul code tire, un canal (BSC), pas d'AWGN ni de mots de code non lineaires (Bent) du monographe.

## Comparaison au monographe

Le monographe (XENO-HOLOGRAPHIC-CRYPT) revendique le decodage MAP exact sous brouillage 17.2 % contre une borne de Shannon 18.3 %. Ici : MAP exact verifie, postérieurs calibres, et un ecart fini a la capacite mesure a n=20 - la structure est la meme, l'echelle tres reduite.
