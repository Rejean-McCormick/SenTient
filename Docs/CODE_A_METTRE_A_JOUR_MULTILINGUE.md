<!-- sentient-doc33-closeout:begin -->
> **Point d’arrêt documentaire — 23 décembre 2026.** Profil strict local candidat `0.6.0` (Pack 33) qualifié sur deux fixtures privées de deux phrases P50, sans activation ni admission canonique. Voir [l'état attesté](SENTIENT_CURRENT_STATE.md) et [le guide de reprise IA](ai/SENTIENT_AI_HANDOVER.md). Pour le chantier strict, ces deux points d'entrée actualisent les anciens états, dates et priorités de cette page; les consignes propriétaires, contrats et pins restent prioritaires. Les notes RC3 et les anciens gates (dont l'attente historique Pack 02/27.1) sont conservés comme historique, non comme état courant du moteur strict. Aucun nouveau développement n'est lancé par cette clôture.
<!-- sentient-doc33-closeout:end -->

<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Compréhension linguistique et composition sémantique candidate; ne possède ni le dictionnaire ni le canon. Consulter [l’intégration et l’état réel](SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](ai/SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Le contenu RC3 ci-dessous reste une référence d’implémentation historique; la cible stricte est l’analyse texte→connaissance candidate sans modèles entraînés à l’exécution. Le test GF réel du Pack 02 reste à obtenir.
<!-- koa-sentient-linguistic-20261221:end -->

# SenTient — code et intégrations à mettre à jour

**Registre de développement séparé de l’architecture cible.** Source : export documentaire kOA du 30 novembre 2026 UTC (partiel). Aucun audit exhaustif des exécutables : les constats ci-dessous sont documentaires; les adaptations restent à confirmer par inspection du code et tests. Les chemins cités sont des documents d’entrée, pas des fichiers de code supposés défaillants.

| ID | Priorité | État | Travail |
|---|---|---|---|
| ML-SENTIENT-01 | P1 | À vérifier / adapter | Prototype documenté; vérifier connecteurs et sortie de candidats vers diK/Kit, aucune promotion canonique implicite. |
| ML-SENTIENT-02 | P1 | À vérifier | Cartographier les points de consommation linguistique et les champs de langue/ID/révision; réutiliser le contrat propriétaire et l’adaptateur diK là où il y a des concepts, sans dépendance diK artificielle. |
| ML-SENTIENT-03 | P1 | À qualifier | Tester alias multilingues, homographes, conflits et même identité Q/P. |

## Conditions de réalisation

1. Inspecter les implémentations réelles, tests et schémas propriétaires; préciser chemins et fonctions, identifier ce qui est déjà conforme. Pour un dépôt de contenu ou de spécification, adapter les métadonnées et outils propriétaires en amont plutôt que créer du code local inutile.
2. Si un contrat doit évoluer, préparer la révision propriétaire et ses fixtures; ne pas changer un pin, un lock, une autorisation, une publication ou une identité implicitement.
3. Implémenter uniquement l’écart confirmé; tester les profils supportés et au moins une langue hors profil quand le produit est extensible, sans déclarer 80 langues grammaticalement validées.
4. Enregistrer preuves, versions, résultats et périmètre. Fermer une tâche uniquement après vérification; aucun statut de release automatique.

## Sources documentaires à vérifier

- `AGENTS.md`
- `README.md`
