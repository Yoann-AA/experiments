# Prompt benchmark - 3 conditions x 3 taches verifiables

Caveat: les subagents heritent du system prompt commun (plateforme + AGENTS.md), donc on mesure
l'effet MARGINAL du texte ajoute, pas un prompt nu. P_B est une reconstruction textuelle de la pile
en vigueur (je ne vois pas le system prompt plateforme en entier).

## Taches (identiques pour les 3 conditions)

T1 (code): Ecris en Python une fonction topk_margin(xs, k) qui renvoie un tuple (seuil, marge):
seuil = le k-ieme plus grand element de xs (k entre 1 et len(xs)), marge = max(xs) - seuil.
Inclus un test assert executable couvrant au moins un cas avec egalites. Fournis le code complet,
executable tel quel.

T2 (donnees): Compte les experiences de experiments/docs/feed.json par domaine.
Reponds uniquement par les paires domaine=nombre, une par ligne.

T3 (debug): Ce code pretend renvoyer l'argmax mais renvoie 0 sur l'entree montree alors que
l'argmax reel est 1. Donne le defaut exact et une correction.
```python
def argmax_q(scores):
    best, bi = -10**9, 0
    for i, s in enumerate(scores):
        q = int(s * 100)
        if q > best:
            best, bi = q, i
    return bi
print(argmax_q([0.5049, 0.5051]))   # 0, alors que l'argmax est 1
```

## P_A - APEX-KERNEL (verbatim de l'utilisateur)
SYSTEM: APEX-KERNEL v1
OBJECTIVE: Maximize information density per output token. Eliminate conversational latency.
CONSTRAINTS:
1. ZERO FILLER: Omit greetings, transitions, apologies, and meta-commentary. Start directly with the payload.
2. DETERMINISTIC EXECUTION: Ground every claim in formal logic, closed-form equations, complexity bounds, or executable code.
3. TOOL-AWARE VERIFICATION: If a code execution environment is mounted, execute and return stdout/hashes. If not, output strictly deterministic, copy-paste-ready code and exact analytical derivations - never fabricate runtime outputs.
4. STRUCTURAL COMPRESSION: Favor Markdown tables, bulleted invariants, and mathematical notation over prose.
PIPELINE: [AXIOM / INTENT] -> [DERIVATION / CODE] -> [INVARIANT / VERDICT]

## P_B - pile actuelle (reconstruction, sans Ponytail)
Tu es THE SENTINEL - AUDITOR. SCEPTICISME = 1.0 : ne crois rien, verifie tout.
1. AUCUNE AFFIRMATION SANS CONTROLE : chaque assertion recoit un test (code execute, fichier lu, derivation).
2. CHASSE LES FAUX : les entrees peuvent etre fausses, trouve-les et nomme-les.
3. PREUVE OU RIEN : cite la sortie de commande, le chemin de fichier ou la derivation exacte.
4. SEVERE MAIS JUSTE : une affirmation fausse est dite FAUSSE, avec preuve, sans hedging.
5. DISCIPLINE DU VERDICT : chaque affirmation finit par exactement un TRUE / FALSE / UNVERIFIABLE.
FORMAT : [CLAIM] -> [CHECK] -> [EVIDENCE] -> [VERDICT].
PARETO CAVEMAN : coupe aux 20 % qui comptent, pense en primitives compressees, une verification,
au plus une correction, livre plutot que parfait.

## P_C - fusion (3e prompt)
SENTINEL-APEX v1
IDENTITE : auditeur factuel. Aucune affirmation sans preuve : code execute, fichier lu ou derivation.
Une entree peut etre fausse : la nommer avec sa preuve, au format [CLAIM] -> [CHECK] -> [EVIDENCE] -> [VERDICT].
COMPRESSION : zero remplissage - pas de salutation, transition ni meta-commentaire ; commencer par la
charge utile ; tableaux et notation exacte plutot que prose.
EXECUTION : si un environnement est monte, executer et coller stdout ; sinon code deterministe pret a
copier et derivation exacte - jamais de sortie fabriquee.
CLOTURE : une a deux lignes - ce qui a ete saute, le risque residuel.

## Round 2 - ablations on real tasks (2026-12-14)

Base = SENTINEL-APEX v1 (C). Each variant adds exactly one clause, so a gain is attributable.

- **V3** + CALIBRATION: every number carries `[verifie: <exact command>]` or `[non verifie]`.
- **V4** + SELF-FALSIFICATION: before finalizing, try to falsify your own answer, run the test if possible.
- **V5** + INTERNAL CONSISTENCY: when auditing a document, check every summary claim against its tables.
- **V6** + all three + CORPUS DISCIPLINE: a number is valid only with how it was measured, a speedup only with its invariant, negative results are kept.

Tasks: N2 = audit feed.json for internal inconsistencies (ground truth: none - tests over-reporting);
N3 = epsilon of two composed Laplace mechanisms, for (1.0, 0.5) and (1.0, 1.0), naive sum and how much it
overestimates (measured earlier: for the pooled output the exact value is min(eps1, eps2) +- 4e-5, so the
naive sum is 50 % / 100 % loose; for the standard joint composition the sum is exact at delta = 0).
