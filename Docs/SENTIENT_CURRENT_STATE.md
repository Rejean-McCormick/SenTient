# SenTient — état de clôture · 23 décembre 2026

**Point d'arrêt de la refonte : Pack 33, profil local candidat `strict-0.6.0`.** La clôture ne constitue ni une publication, ni une activation, ni une admission sémantique indépendante. Les développeurs et les IA doivent partir de ce document (état observé) plutôt que des anciens plans d'intégration RC3 ou des premiers packs. Aucun code ni contrat n'est changé par le pack documentaire.

## Objectif invariant

Texte naturel multilingue ⇄ interprétation grammaticale et sémantique typée ⇄ connaissances Kristal natives ⇄ réalisation SemantiK/GF. Moteur strict déterministe, traçable, sans modèle appris à l'exécution. L'IA peut aider au développement, elle n'est pas un composant du moteur strict. Une connaissance candidate est distincte d'une assertion admise.

## Preuve de terrain

- Run : `PARA33-20261223-181639-7b1a4db9`, rapport `SenTient_Paragraph_Native_Cycle_Report_PARA33-20261223-181639-7b1a4db9.zip`.
- SHA-256 de l'archive : `7f701a7c737e8b733e54951dcb88bc9229e153ad3d5b04cd3680e068d0ebffa0`.
- Statut : `native_paragraph_fixture_runtime_installed_candidate_only`.
- Gates propriétaires, qualification précédente, cycle privé et tests : PASS.
- 54 tests linguistiques + 19 tests d'installation/garde-fous, tous réussis dans leurs journaux respectifs.
- Baseline 45 strict / 64 RGL : résultats antérieurs conservés, **non réexécutés dans ce run** ; modules d'analyse déclarés inchangés.
- GF/RGL compilé pour FR/EN sur le poste. Ce n'est pas une mesure de couverture de toutes les langues RGL.
- Profil installé (sur le poste de qualification) : `SenTient-Next/profiles/strict-0.6.0/profile.json`.
- Rapport détaillé dérivé et non canonique : [PARA33_FINAL_RECEIPT.json](qualification/PARA33_FINAL_RECEIPT.json).

## Matrice de capacité réelle

| Couche | Ce qui est attesté | Limite |
|---|---|---|
| Strict | Analyse candidate, patrons finis et rôles typés; preuves lexicales/graphes bornées | Ni compréhension universelle ni vérité documentaire |
| RGL/GF | Compilation native FR/EN, arbres exacts et rôles observés | Nombre d'arbres et témoins varie; certains textes ne produisent aucun cadre |
| Lexique | Réutilisation diK, Skope, V6 et fédérations documentées | Routes optionnelles/différées, alternatives; aucune équivalence implicite |
| Mémoire de discours | 10 documents fixtures, 22 segments, 8 liens de référence, 5 à candidat unique, 1 ambigu, 2 non résolus | 0 référent sélectionné par l'analyse; 48 paires contextuelles **candidates**, pas 48 faits |
| Projection privée du paragraphe | Deux paragraphes de deux phrases P50, 4 KA et 4 KS, deux liens de KQ natif partagé | Sélections explicites dans les essais, pas une admission automatique |
| Cycle retour | 8 réalisations typées GF, 8 naturelles SemantiK, 4 assemblages de paragraphes FR/EN | Réalisation phrase par phrase; pas de planificateur de discours natif |
| Gouvernance | 0 allocation production; aucun canon modifié, aucune activation, aucun git write | Approbation propriétaire sémantique et entailment indépendant non établis |

Les 10 documents de qualification incluent des contrôles de portée, d'ambiguïté et d'absence d'antécédent. Ils ne sont pas 10 paragraphes nativement projetés. Le cas nominal anglais est couvert dans l'analyse; le cas nominal français n'a pas de témoin de référence natif dans le rapport. Aucune violation négative, interdocument, futur ou sélection n'est rapportée. 

## Exemple concret (fixture)

`Victor Hugo a écrit Notre-Dame de Paris. Il a écrit Les Misérables.`

Le contexte propose Victor Hugo pour « Il ». Dans le cycle **privé et explicitement sélectionné**, les deux P50 possèdent des assertions et preuves distinctes et référencent le même KQ natif. La preuve de la deuxième assertion cite le paragraphe entier, pas une phrase réécrite. Les rendus, en ordre documentaire, sont :

- FR : Notre-Dame de Paris a pour auteur Victor Hugo. Les Misérables a pour auteur Victor Hugo.
- EN : The Hunchback of Notre Dame was written by Victor Hugo. Les Misérables was written by Victor Hugo.

L'autre fixture est Charles Dickens / Oliver Twist / David Copperfield. Aucune de ces données n'est une règle de résolution à injecter dans le runtime. Les fixtures ne prouvent pas l'entailment indépendant d'une source externe.

## Où reprendre

1. [Guide IA de reprise](ai/SENTIENT_AI_HANDOVER.md) et [guide de navigation strict](ai/SENTIENT_STRICT_RUNTIME_NAVIGATION.md).
2. [Guide d'utilisation du profil strict](SENTIENT_USER_GUIDE.md) et [architecture effective](SENTIENT_ARCHITECTURE_AS_BUILT.md).
3. [Validation et diagnostic](SENTIENT_VALIDATION_GUIDE.md) et [historique et priorités futures](SENTIENT_ROADMAP_AND_HISTORY.md).
4. [Contrats du runtime](SENTIENT_STRICT_RUNTIME.md) et les sources propriétaires. Ne pas modifier pins/verrous pour forcer un test.

**Clôture :** arrêter ici le chantier moteur, garder le rapport original et le snapshot; une future intervention exigera une demande explicite et un état des dépôts frais. Le pack documentaire ne qualifie pas à nouveau le moteur et ne modifie pas le profil.
