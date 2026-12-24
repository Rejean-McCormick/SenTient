# Validation, preuves et diagnostic — arrêt Pack 33

## Rapport de référence

`SenTient_Paragraph_Native_Cycle_Report_PARA33-20261223-181639-7b1a4db9.zip` — SHA-256 `7f701a7c737e8b733e54951dcb88bc9229e153ad3d5b04cd3680e068d0ebffa0`.
Conserver l'archive originale en local; cette documentation est une synthèse et ne la remplace pas. Les données de preuve internes privées ne sont pas nécessaires dans un dépôt public. Le [reçu réduit](qualification/PARA33_FINAL_RECEIPT.json) exclut les sélections privées, identités privées, chemins machine et profils.

| Question | Fichier du rapport |
|---|---|
| Le cycle a-t-il réussi? Quels gates? | `SUMMARY.json` |
| Tests code et installateur | `tests.log`, `upgrade_tests.log` |
| Intégrité propriétaire | `OWNER_CHECK_START.json`, `OWNER_CHECK_PREWRITE.json`, `OWNER_CHECK_END.json`, `UPGRADE_PLAN.json` |
| Contrôles discourse | `private_paragraph/DISCOURSE_QUALIFICATION.json`, `private_paragraph/analysis/SUMMARY.json` |
| Preuve du contexte et de l'observation | `private_paragraph/PARAGRAPH_TRIAL_SELECTION_RECEIPT.json`, `analysis/DISCOURSE_CANDIDATES.json` (sous private_paragraph) |
| Projection / preuve native | `private_paragraph/NATIVE_INPUT_BATCH.json`, `PRIVATE_NATIVE_BATCH.json`, `NATIVE_DOCUMENTARY_RESULT.json` (même dossier) |
| Identité partagée réelle | `private_paragraph/PARAGRAPH_NATIVE_LINKS.json` |
| Retour GF et SemantiK | `private_paragraph/FULL_TYPED_GF_ROUNDTRIPS.json`, `NATIVE_SEMANTIK_ROUNDTRIPS.json`, `PARAGRAPH_REALIZATIONS.json` |

## Régression future — plan, non exécuté par la clôture documentaire

1. Identifier version et ressources effectivement utilisées, bases/sidecars, source et SHA, profil, propriétaires. Refaire audit des pins séparés analyse/privé.
2. Exécuter les tests du propriétaire avec son accord; identifier le rapport et les versions. Comparer strict 45 et RGL 64 aux résultats historiques et préciser nouveau/repris/différé. Ne pas considérer des résultats conservés comme un nouveau run.
3. Mesurer les cas indépendants et positifs, mais aussi absence d'antécédent, ambiguïté, négation, question, portée, référence future, interdocument, texte hors couverture, limites de budget.
4. Vérifier exactitude du texte et des spans, des arbres GF, des alternatives, des identités externes candidates, de l'arête observée, de la preuve native, des KA/KS distinctes, du KQ commun.
5. Roundtrip typé et naturel : comparer la signification et la provenance aux assertions, et conserver la portée/qualificatifs non projetés. Une concaténation de phrases ne prouve pas un inverse de paragraphe.
6. Rapporter PASS/FAIL/NOT RUN avec receipts. Ne jamais lever un verrou, remplacer une preuve, effacer une ambiguïté ni reconstruire un index pour obtenir un PASS.

## Échecs fréquents et conduite

| Symptôme | Action permise |
|---|---|
| Drift propriétaire / hash incompatible | Stopper, obtenir nouveau snapshot, revue explicite; pas de mise à jour automatique du pin |
| Normaliseur non unique | Lire le contrat propriétaire et normaliseur Skope partagé; ne pas deviner |
| Aucune analyse native ou aucun cadre | Conserver le résultat zéro; étudier grammaire/lexique autorisés |
| Résolution ambiguë ou non résolue | Conserver toutes les alternatives ou absence; ne pas sélectionner par score |
| Sélection ne reproduit pas une arête ou preuve | Refuser avant projection |
| Roundtrip incomplet | Rapporter partiel; ne pas masquer de perte |
| Échec installation/rollback | Garder rapport et sauvegarde; ne pas relancer sans diagnostic |

## Frontière de qualification

Qualification technique sur fixtures autorisées (4 KA, 4 KS en espace privé, 0 allocation production), pas vérification documentaire indépendante. Le statut `installed_candidate_only` n'est pas une activation. L'approbation propriétaire sémantique, l'activation, la publication et toute admission production sont des décisions séparées.
