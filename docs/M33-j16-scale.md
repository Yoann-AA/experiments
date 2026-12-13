# M33 - J-16 radiance : extension a l'echelle (chunks ouverts)

Machine : Windows, 2 coeurs, 16 Go. Script : `experiments/science/j16_radiance.py` (numpy).
Date : 2026-12-13.

## 1. Experience de depart (telle quelle, defauts)

Scene : N=4096 surfels en 3D (1024 sur un anneau de rayon 0.75 + 3072 en fond uniforme
[-1.5, 1.5]^3), beta=400 (sigma=0.05), 64 blocs de 64 surfels tries par code de Morton.

Mesures :
- **% ouvert** = `keep.mean()` : fraction des blocs non elagues par la borne certifiee
  (`bound[blk] < best - 28`), moyennee sur les requetes. Le resultat du registre
  "48 %" est celui de la requete `ring`, mesure ici a **48.4 %** (CONFIRME).
- **Gain** (elagage) = 1 - % ouvert. Le script ne chronometre rien par defaut et ne
  compare pas le nombre de surfels evalues : le "gain" se lit donc uniquement comme
  la fraction de blocs evites, pas en temps.
- Erreur exacte : L (RGB) et lnZ du chemin elague compares au chemin exhaustif
  (`gather(q, prune=False)`).

Sortie :

```
N=4096 surfels (1024 ring + 3072 background), beta=400.0 (sigma=0.05), 64 blocks of 64
    query  RGB max err   lnZ err  opened  cert gap        lnZ
     ring     2.22e-16  0.00e+00   48.4%    -72.12      2.815
       bg     4.44e-16  2.22e-16   31.2%    -63.05      0.000
 interior     0.00e+00  0.00e+00   54.7%    -46.91     -5.861

determinism: two runs bit-identical = True
ring lnZ 2.815 vs background lnZ 0.000 -> ring denser: True
PASS criterion (RGB err < 1e-9 and <25% opened on ring): False
```

Le critere PASS du script (< 25 % ouvert) **echoue** a la taille de depart.

## 2. Edition minimale

Ajout de `argparse` (`--n`, `--nring`, `--nblk`, `--sigma`, `--seed`) et d'un chronometre
sur la boucle de requetes. Les valeurs par defaut reproduisent exactement le comportement
d'origine : meme sortie, ligne par ligne, y compris apres l'edition (re-verifie ci-dessus,
25.3 ms ajoutees en ligne de temps seulement).

## 3. Tableau (taille | % ouvert ring | temps)

Temps = boucle complete des 3 requetes (chemin elague + reference exhaustif), mesure par
le chronometre ajoute. `--nring` = N/4 partout, comme a la taille de depart.

| N surfels | blocs x taille | % ouvert (ring) | temps |
|-----------|----------------|-----------------|-------|
| 4096      | 64 x 64        | 48.4 %          | 25 ms |
| 16384     | 128 x 128      | 32.8 %          | 922 ms |
| 65536     | 256 x 256      | 24.2 %          | 2606 ms |
| 16384     | 64 x 256       | 50.0 %          | 361 ms |
| 65536     | 64 x 1024      | 57.8 %          | 462 ms |

Toutes les executions sont sous 3 minutes (la plus lente : 2.6 s).

## 4. Verifications

- **Radiance exacte** : a chaque taille, `RGB max err <= 2.22e-16` et `lnZ err <= 2.22e-16`
  entre chemin elague et exhaustif ; `cert gap` toujours < -28 (elagage certifie).
  Calcul naif independant a la taille de depart (requete ring) :
  `naive lnZ ring = 2.815222576841972`, identique au lnZ elague affiche (2.815).

  [CLAIM] lnZ elague = lnZ naif -> [CHECK] script naif separe, meme generateur -> [EVIDENCE] 2.815222576841972 vs 2.815 -> [VERDICT] TRUE

- **% ouvert a chaque taille** : mesure ci-dessus. Il n'est pas stable, il depend de la
  taille des blocs :
  - a taille de bloc croissante (64 -> 128 -> 256), le % ouvert **baisse** (48.4 -> 32.8 -> 24.2 %) :
    des blocs plus gros sont mieux tries et la borne par boule est plus vite sous le seuil ;
  - a bloc de 64 fixe, quand N augmente, le % ouvert **monte** (48.4 -> 50.0 -> 57.8 %) :
    plus de voisins sur l'anneau tombent dans le seuil de 28 nats.

## 5. Verdict

- Le "48 %" du registre est **CONFIRME** pour la requete ring a la configuration par defaut (48.4 %).
- La radiance est **exacte** a toutes les tailles (erreur <= 2.2e-16).
- Le % ouvert **n'est pas une constante de l'experience** : il baisse avec la taille des
  blocs et monte avec N a bloc fixe. Le critere PASS (< 25 %) n'est atteint qu'avec
  256 blocs de 256 (N=65536, 24.2 %) -- la borne par boule autour du centroide reste
  lache pour de petits blocs.
- Limite : 3 requetes seulement par taille, et une seule graine ; pas de mesure du temps
  par requete seule.

## 6. Commandes exactes

```
python experiments\science\j16_radiance.py
python experiments\science\j16_radiance.py --n 16384 --nring 4096 --nblk 128
python experiments\science\j16_radiance.py --n 65536 --nring 16384 --nblk 256
python experiments\science\j16_radiance.py --n 16384 --nring 4096 --nblk 64
python experiments\science\j16_radiance.py --n 65536 --nring 16384 --nblk 64
```

## 7. Risque residuel

- Le temps mesure inclut le chemin exhaustif (reference) : il ne represente pas le seul
  gain de l'elagage.
- Une seule graine (`--seed 0`) : le % ouvert peut varier de quelques points avec une autre
  distribution.
