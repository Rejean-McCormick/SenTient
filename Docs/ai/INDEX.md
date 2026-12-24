<!-- sentient-doc33-closeout:begin -->
> **Point d’arrêt documentaire — 23 décembre 2026.** Profil strict local candidat `0.6.0` (Pack 33) qualifié sur deux fixtures privées de deux phrases P50, sans activation ni admission canonique. Voir [l'état attesté](../SENTIENT_CURRENT_STATE.md) et [le guide de reprise IA](SENTIENT_AI_HANDOVER.md). Pour le chantier strict, ces deux points d'entrée actualisent les anciens états, dates et priorités de cette page; les consignes propriétaires, contrats et pins restent prioritaires. Les notes RC3 et les anciens gates (dont l'attente historique Pack 02/27.1) sont conservés comme historique, non comme état courant du moteur strict. Aucun nouveau développement n'est lancé par cette clôture.
<!-- sentient-doc33-closeout:end -->

<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Compréhension linguistique et composition sémantique candidate; ne possède ni le dictionnaire ni le canon. Consulter [l’intégration et l’état réel](../SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Le contenu RC3 ci-dessous reste une référence d’implémentation historique; la cible stricte est l’analyse texte→connaissance candidate sans modèles entraînés à l’exécution. Le test GF réel du Pack 02 reste à obtenir.
<!-- koa-sentient-linguistic-20261221:end -->

<!-- kOA Doc Server · Docs IA · lot 02 · rédaction dérivée d’une capture, à valider par le propriétaire -->
# Navigation IA — SenTient

**Rôle observé :** Prototype hybride de découverte et de rapprochement d'entités avec couches Solr, Falcon, OpenRefine et DuckDB.

**Autorité :** SenTient produit des candidats contextualisés; les consommateurs décident leur admission.

**Provenance :** `SmartDump_20261120_221507.zip` → `SenTient_Code_snapshot.zip` (20 novembre 2026). Cette capture ne prouve ni la présence actuelle du dossier Windows, ni un déploiement, ni une qualification.

## Ordre de lecture fondé sur les sources

1. [`README.md`](../../README.md) — source propriétaire présente dans le snapshot.
2. [`Docs/00_ARCHITECTURE_BLUEPRINT.md`](../../Docs/00_ARCHITECTURE_BLUEPRINT.md) — source propriétaire présente dans le snapshot.
3. [`Docs/07_QA_AND_VALIDATION.md`](../../Docs/07_QA_AND_VALIDATION.md) — source propriétaire présente dans le snapshot.
4. [`Docs/01_INGESTION_LAYER.md`](../../Docs/01_INGESTION_LAYER.md) — source propriétaire présente dans le snapshot.
5. [`Docs/02_SEMANTIC_LAYER.md`](../../Docs/02_SEMANTIC_LAYER.md) — source propriétaire présente dans le snapshot.
6. [`Docs/03_CORE_LAYER.md`](../../Docs/03_CORE_LAYER.md) — source propriétaire présente dans le snapshot.
7. [`Docs/04_DATA_DICTIONARY.md`](../../Docs/04_DATA_DICTIONARY.md) — source propriétaire présente dans le snapshot.
8. [`Docs/05_WIRING_AND_CONFIG.md`](../../Docs/05_WIRING_AND_CONFIG.md) — source propriétaire présente dans le snapshot.

## Pour une intervention IA

1. Définir le changement envisagé et relire les documents propriétaires ci-dessus.
2. Consulter le blueprint, lancer uniquement des fixtures locales, relire les sorties et la sécurité de chaque couche.
3. Identifier les tests de la révision locale et préserver les traces avant de proposer une modification.
4. Présenter les limites de couverture et demander l’accord du propriétaire avant une opération à effet.

## Limites à ne pas perdre

- Aucune libération automatique de données externes; intégration de production de bout en bout non attestée.
- L’overlay ne certifie pas le produit et n’autorise pas une écriture distante.
- Les contrats et `AGENTS.md` propriétaires priment sur cet index dérivé.
- Le Framework Kristal v11 est une cible documentaire facultative; toute adoption exige un profil explicitement épinglé.

## Aides complémentaires

- [`AI_CONTEXT.md`](AI_CONTEXT.md) — workflow et frontières de confiance propres au dépôt.
- `PROFIL_INGENIERIE.md` — facultatif, mesuré par RepoSurveyor sur le checkout local avec confirmation.
