---
name: qcm-study-quiz
description: Create self-contained HTML study quizzes (QCM) from the user's course material, in the "Billet de Tanger" template v2, following the fixed method in SCHOOL/quiz/README.md. Use when the user says "fais-moi un quiz", "fais-moi un QCM", "QCM <sujet> <n> questions", exam-prep quiz, or asks to create/update a quiz file in the SCHOOL/quiz folder. Handles SQL, PHP, Réseaux or any subject — find the source docs, build questions with hints+explanations, balanced answer positions, and deliver a double-clickable single file.
---

# QCM Study Quiz — méthode imposée

La source de vérité est le fichier `C:\Users\HP\Documents\SCHOOL\quiz\README.md`.
En cas de conflit, le README gagne. Voici le workflow condensé :

## 1. Trouver le contenu d'abord

1. Chercher les PDF/cours du module dans `C:\Users\HP\Documents\SCHOOL\` (ex : `S1-DOCS\...\DATA\`, `Semestre-2\02-PHP-Web\`, `TP1 PHP\`).
2. Chercher les `.sql` et `.php` du TP : utiliser les VRAIES tables / lignes du TP dans les questions (ex : GSR25.sql → `equipements`, `Tanger`), ça ancre la mémoire.
3. Si le sujet est SQL DATA (LDD/LMD/LID/LCD) et que les PDF ne sont pas lisibles (modèle sans PDF), s'appuyer sur la section 4 du README qui contient déjà la matière.
4. Pas de nouveau sujet inventé : les questions portent sur ce qui a ÉTÉ étudié (ex : PHP s'arrête à PDO si l'utilisateur le dit).
5. Corrigés de prof, TD, CC : recalculer chaque réponse avant de l'utiliser. Une réponse officielle fausse ne devient jamais la « bonne » option ; un énoncé ambigu donne une question qui précise l'hypothèse (méthode d'audit : skill `visualiseit-pro`, étape 2).

## 2. Construire le fichier

Écrire les questions dans un module de données `qcm_<sujet>.py` (`META` + `Q`, format en tête de `scripts/build_qcm.py`), puis :

```
python scripts/build_qcm.py qcm_<sujet>.py [autres.py ...]
```

Le script part de `C:\Users\HP\Documents\SCHOOL\quiz\template-billet-tanger.html`, ne change QUE `<title>`, kicker, stamp, `<h1>`, `QUESTIONS`, `LS_KEY`, `resMsg` et la première ligne de `buildSummary`, équilibre les positions de réponse (graine `META["seed"]` fixe = reproductible) et écrit `C:\Users\HP\Documents\SCHOOL\quiz\<file>` (kebab-case). `LS_KEY` : unique par quiz, `sujet_soustopic_attempts_v1`. Garder le module de données à côté des sources du pack : c'est lui qu'on modifie, jamais le HTML.

## 3. Rédiger les questions (règles non négociables)

- Langue française, ton direct, exemples des TP réels (Tanger, GSR, EMP/DEPT…).
- Taille : « petit » = 20-25, normal = 30, gros = 40-46 ; défaut ~24 en ~15 min.
- 3 options par défaut, 4 si le piège le mérite.
- **Positions de la bonne réponse équilibrées ⅓ / ⅓ / ⅓** sur les 3 indices (fait par `build_qcm.py`).
- Chaque question a `hint` (question socratique, JAMAIS la réponse) et `exp` (règle + piège classique entre parenthèses).
- 4-8 topics stables, préfixe court : `"LDD · CREATE"`, `"PHP · PDO"`…
- Couvrir : définitions, rôles, syntaxe exacte, pièges du cours, 1-2 questions de code « quel ordre pour… ? » si pertinent.

## 4. Valider avant de livrer (checks réels, pas de promesses)

`build_qcm.py` refuse d'écrire un quiz cassé. Il vérifie : un seul bloc `<script>` et un JS qui parse (via Node), nombre de questions, `hint`/`exp` présents, `a < opts.length`, aucun `</script>` dans une string (écrire `<\/script>` : c'est déjà cassé une fois, le JS s'affichait en texte brut), options en double, `LS_KEY` unique dans le lot, barre de certitude 😎 Sûr / 🤔 Mitigé / 🎲 Deviné présente. Il **avertit** quand un indice contient la réponse ou quand le nombre de topics sort de 4–8.

Terminé quand chaque fichier sort en `OK` et que chaque `warn` est corrigé ou assumé. Ensuite : ouvrir le fichier (ou dire de double-cliquer) + rappeler `COPY` à la fin → coller le résumé ici → expliquer les sujets WEAK/SHAKY.

## 5. Après le résultat de l'utilisateur

Quand il colle le résumé COPY : expliquer chaque sujet SHAKY/WEAK une par une, en PRIORISANT les questions taguées `[deviné]` (connaissance fragile) et `[j'étais SÛR ⚠]` (mise à jour nécessaire — le cours ou la compréhension est fausse). Proposer `RETRY MISSED`. Ne pas refaire un nouveau quiz tant que les ratés ne sont pas retry.
