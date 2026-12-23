<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Pack27 initial suspendu; Pack27.1 est un plan livré dont la qualification terrain reste à recevoir. La table name de Skope et idx_name_norm sont maintenant observés. Réutiliser diK et Skope, ne pas créer un dictionnaire parallèle. Lire [l’actualisation et les instructions de reprise](ai/REPRISE_PATRIMOINE_LEXICAL_2026-12-23.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Compréhension linguistique et composition sémantique candidate; ne possède ni le dictionnaire ni le canon. Consulter [l’intégration et l’état réel](SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](ai/SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Le contenu RC3 ci-dessous reste une référence d’implémentation historique; la cible stricte est l’analyse texte→connaissance candidate sans modèles entraînés à l’exécution. Le test GF réel du Pack 02 reste à obtenir.
<!-- koa-sentient-linguistic-20261221:end -->

# Ingestion and fast entity tagging

**Snapshot reviewed:** October 27, 2026  
**Scope:** Solr/OpenTapioca candidate discovery, not semantic disambiguation.

## Design

The proposed fast path identifies matching labels and aliases and passes candidate IDs to the core for further judgment. The repository contains a Solr core (`server/solr/sentient-tapioca/`), a separate OpenTapioca source tree (`opentapioca/`), and a Java request to the Solr tagging endpoint.

`SenTientOrchestrator.callLayer1Solr` constructs an HTTP request using `sentient.layer1.solr.url` and appends:

```text
/tag?overlaps=NO_SUB&tagsLimit=10&fl=id,label,popularity_score,types
```

The code sends the cell's text as `text/plain` and defaults to a **500 ms** per-request timeout from `sentient.layer1.timeout_ms`. An older document specified `tagsLimit=5000`; that is not the value in this Java call.

## Current implementation limits

- The method `parseSolrResponse(String jsonBody)` creates a JSON object but contains a TODO-style placeholder and returns an **empty candidate list**. Consequently, the Java reconciliation funnel cannot be claimed functional as delivered.
- The design document described a particular OpenRefine fingerprinting algorithm and Redis deduplication, but the observed Java orchestrator does not execute that algorithm; `Cell.fingerprint` exists as a field. Treat deduplication/cache behavior as **intended**, not demonstrated.
- Solr schemas and the included OpenTapioca project are not evidence that a Wikidata index with millions of aliases has been built or populated.
- There is no measured evidence for the older **under-50-ms** latency claim.

## Configuration and verification

- Review `docker-compose.yml`, `server/solr/sentient-tapioca/`, and `config/solr/tapioca_schema.xml` for the actual development core layout.
- Confirm the `solr-precreate` step succeeds, populate the index with test data, and probe the tag endpoint directly.
- Implement and test the Solr JSON response mapping to `ReconCandidate` before enabling any end-to-end status claims.
- Check the exact Solr URL and request timeout assigned to the Java core at runtime; they are not safely inferred from the conceptual topology.

See [Architecture](00_ARCHITECTURE_BLUEPRINT.md) and [QA](07_QA_AND_VALIDATION.md).
