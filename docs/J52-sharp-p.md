# J-52 SHARP-P - fonction de partition #P exacte d'un verre de spin, puis toute la thermodynamique

**Date:** 2026-12-15 · **Script:** `science/j52_dos_spinglass.py` · **Preuves:** run local 24q, run Actions `49549142698` (30q) dans `docs/bench/actions/j52_dos_spinglass.txt`.

## Idee

Le corpus mesurait E_min (J-33) et lnZ a un beta fixe par force brute. Une seule enumeration complete suffit a tout : avec des couplages dans {-1, -0.5, 0.5, 1} (et un champ local discret), toute energie est un multiple de 0.25, donc l'histogramme exact g(E) est sans perte. De g(E) :

- `Z(beta) = sum_E g(E) exp(-beta E)` - pour tout beta, sans re-run ;
- `F = -lnZ/beta`, `<E>`, `S = lnZ + beta<E>`, `Cv = beta^2 Var(E)`, `Omega_GS = g(Emin)`, aimantations `<sigma_i>`.

La matrice d'energie (2^nA x 2^nB) n'est jamais materialisee : elle est accumulee par blocs de lignes, donc 30 qubits (2^30 etats) tiennent en quelques Mo.

## Resultats mesures (stdout)

| grandeur | 24 qubits (local) | 30 qubits (Actions) |
|---|---|---|
| energies distinctes | 101 | 138 |
| temps d'enumeration | 4.4 s | 29.5 s |
| Emin | -49.0000 | -75.0000 |
| Omega_GS | 1 | 1 |
| Z(DOS) vs Z(direct) | 4.94e-16 | **6.00e-16** |
| S(beta=0) vs N ln2 | 16.635532 = 24 ln2 | 20.794415 = 30 ln2 |
| F <= Emin (tout beta) | TRUE | TRUE |
| S >= 0 (tout beta) | TRUE | TRUE |
| max_i abs(m_i - s_GS,i) a beta=8 | 1.34e-03 | 1.34e-03 |
| pic de Cv | 9.885 a beta*=0.477 | 12.162 a beta*=0.338 |

## Claims

- **TRUE (mesure)** : Z calculee par l'histogramme et Z calculee directement sur les poids coincident a 6e-16 - la DOS est exacte (multiple de 0.25 exact par construction, verifie par assertion).
- **TRUE (mesure)** : la borne variationnelle F <= Emin tient a tout beta teste, l'entropie est >= 0, et S(beta=0) = N ln 2 exactement.
- **TRUE (mesure)** : les aimantations tendent vers les signes du fondamental unique (1.34e-03 a beta=8). A beta=0 elles sont exactement nulles.
- **FALSE** : « le 30 qubits du monographe est inatteignable ici » - 2^30 etats enumeres en 29.5 s sur un runner Actions avec quelques Mo de memoire.
- **Limite** : couplages discrets {+-1, +-0.5} (la grille 0.25 en depend) ; un fondamental unique grace au champ local - le cas degenere (sans champ) donne m_i = 0 par symetrie exacte, verifie aussi.

## Comparaison au monographe

Le monographe (XENO-SHARP-P-30Q) revendique Z, Omega_GS et les aimantations a 30 qubits a precision machine (1.78e-15). Ici : Z croisee par deux voies a 6e-16, Omega_GS exact, aimantations exactes - meme contenu, verifie independamment, a la meme echelle de 1.07e9 etats.
