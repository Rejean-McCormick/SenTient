<!-- sentient-doc33-closeout:begin -->
> **Point d’arrêt documentaire — 23 décembre 2026.** Profil strict local candidat `0.6.0` (Pack 33) qualifié sur deux fixtures privées de deux phrases P50, sans activation ni admission canonique. Voir [l'état attesté](SENTIENT_CURRENT_STATE.md) et [le guide de reprise IA](ai/SENTIENT_AI_HANDOVER.md). Pour le chantier strict, ces deux points d'entrée actualisent les anciens états, dates et priorités de cette page; les consignes propriétaires, contrats et pins restent prioritaires. Les notes RC3 et les anciens gates (dont l'attente historique Pack 02/27.1) sont conservés comme historique, non comme état courant du moteur strict. Aucun nouveau développement n'est lancé par cette clôture.
<!-- sentient-doc33-closeout:end -->

<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Pack27 initial suspendu; Pack27.1 est un plan livré dont la qualification terrain reste à recevoir. La table name de Skope et idx_name_norm sont maintenant observés. Réutiliser diK et Skope, ne pas créer un dictionnaire parallèle. Lire [le guide du patrimoine lexical et des compléments](ai/REPRISE_PATRIMOINE_LEXICAL_2026-12-23.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

# SenTient — intégration du système linguistique kOA

**Statut : orientation candidate de reprise, 21 décembre 2026.** Cette page complète les documents existants; elle ne remplace ni les contrats propriétaires, ni les pins, ni les preuves et états historiques. Aucun nouveau runtime, contrat wire ou admission livré ici.

## Responsabilité

Compréhension linguistique et composition sémantique candidate; ne possède ni le dictionnaire ni le canon.

## État documenté

RC3 : prototype historique OpenRefine/OpenTapioca/Solr/Falcon/Java/DuckDB; `src/main.py` utilise des modèles appris. `src/candidate_export.py` exporte des observations non canoniques. Audit de refonte du 21 décembre présent. Pack 01 : 19 tests et 36 cas contrôlés rapportés; Pack 02 GF réel FR/EN non attesté dans ce snapshot.

## Travaux et frontière de consommation

Priorité U2b : exécuter le Pack 02 déjà préparé, en réutilisant GF 3.12 local si opérationnel; conserver les AST et toutes les analyses, indiquer limite/coupure. Pas de modèle appris dans le profil strict. Le prototype RC3 demeure documenté comme historique/compatibilité, pas comme dépendance obligatoire.

U3 : unification des AST GF et cadres WordNet/VerbNet (rôles, ordre sémantique, portée, polarité, temps, modalité, quantité, coréférence). Garder la structure intermédiaire neutre, les ambiguïtés et diagnostics. Ne pas transformer un nom inconnu en KQ. Les fonctions lexicales ne sont pas des QID; WN3.1 doit être explicitement distingué des offsets WN3.0 et des ILI.

U4 : consommer diK pour les formes/sens/candidats et Skope pour les données structurées nécessaires à la résolution. Le moteur ne reconstruit aucun index massif. U5 : sortie candidate typée adaptée au propriétaire, contrôles Kit/Framework, aller-retour avec SemantiK sur des comparaisons de sens (pas égalité de chaînes). U6 : qualification indépendante; U7 : exploitation. Pour une entrée hors grammaire, signaler non-couverture et conserver texte/spans, sans inventer une proposition.

## Invariants de reprise

- **Cap :** texte → interprétation sémantique candidate (SenTient) → validation par les propriétaires → Kristal → plan et réalisation (SemantiK Architect / GF). Le parcours direct Skope/Kristalizer et les voies EncyK assistées par IA restent distincts et valables. SenTient est facultatif pour une source déjà structurée.
- **Profil strict candidat :** aucune inférence par modèle entraîné à l'exécution (pas de LLM, embeddings, classifieur neuronal, classement appris). Ressources externes produites par des méthodes statistiques : observations avec provenance et politique explicite, jamais vérité ni sélection implicite; leur admission reste à décider. IA de développement et moteur d'exécution sont distincts.
- Une forme, un lexème, un sens, une fonction GF, un synset/ILI et un Q/P sont des identités distinctes. KQ/KP exige son namespace et le contrat autorisé; l'espace projeté `wikidata` ne crée aucune équivalence dans un autre namespace. KA/KS et valeurs demeurent sous autorité Framework/producteur. Aucun rapprochement par chiffres, similarité, score ou traduction seul.
- Ne pas masquer ambiguïtés, absence, recherche tronquée, déclarations non vérifiées, fallback affichage, modalité, négation, temporalité ou provenance. Un repli anglais de diK n'est pas une traduction grammaticale de la langue demandée.
- Réutiliser ressources et reçus existants. Ni appel réseau implicite, ni recompilation globale de diK, ni nouveau dump, ni activation RuntimeSet, ni écriture canonique, ni publication/push. Une action autorisée suit les contrats et tests du propriétaire.
- Ne jamais annoncer une capacité opérationnelle ou une certification depuis un plan, une fixture ou une sélection de langues. Conserver les anciens contrats, preuves, historiques et versions dans leur périmètre; toute évolution incompatible nécessite une décision du propriétaire.

## Consulter les autorités

- Vue d'ensemble : `kOA-Digital-Ecosystem : docs/2-Technical-Reference/40-integration/multilingual/SENTIENT_LINGUISTIC_ARCHITECTURE.md` (résoudre le dépôt via C0; ne pas supposer un chemin Git/branche).
- Navigation IA locale : [guide de reprise IA](ai/SENTIENT_LINGUISTIC_NAVIGATION.md).
- Dépôts partenaires : diK, GF_Wordbench, Skope, Kristalizer, SemantiK-Architect. Leurs guides `docs/SENTIENT_LINGUISTIC_INTEGRATION.md` (`Docs/` pour SenTient) décrivent leur propre frontière.

### Sources locales (documents existants, contrats propriétaires conservés)

- [SenTient_Audit_Upstream_et_Architecture_2.md](../SenTient_Audit_Upstream_et_Architecture_2.md)
- [Docs/00_ARCHITECTURE_BLUEPRINT.md](00_ARCHITECTURE_BLUEPRINT.md)
- [Docs/01_INGESTION_LAYER.md](01_INGESTION_LAYER.md)
- [Docs/02_SEMANTIC_LAYER.md](02_SEMANTIC_LAYER.md)
- [Docs/03_CORE_LAYER.md](03_CORE_LAYER.md)
- [Docs/04_DATA_DICTIONARY.md](04_DATA_DICTIONARY.md)
- [Docs/05_WIRING_AND_CONFIG.md](05_WIRING_AND_CONFIG.md)
- [Docs/06_API_AND_FRONTEND.md](06_API_AND_FRONTEND.md)
- [Docs/07_QA_AND_VALIDATION.md](07_QA_AND_VALIDATION.md)
- [Docs/08_BRANCH02_SEMANTIC_CANDIDATE_BOUNDARY.md](08_BRANCH02_SEMANTIC_CANDIDATE_BOUNDARY.md)
- [Docs/MULTILINGUE_ARCHITECTURE.md](MULTILINGUE_ARCHITECTURE.md)
- [Docs/CODE_A_METTRE_A_JOUR_MULTILINGUE.md](CODE_A_METTRE_A_JOUR_MULTILINGUE.md)

## Sonde locale de lecture bilingue du profil DefluensCore

`src/gf_review.py` utilise uniquement les liaisons Python `pgf` et deux artefacts locaux déjà compilés. Il ne lance aucun téléchargement ni compilation. Voir le profil de développement `SemantiK-Architect/profiles/defluens-core-1`, son README, la catégorie `Output` et les concrètes `DefluensCoreFre` et `DefluensCoreEng`. Utiliser Python 3.11 ou ultérieur et une liaison compatible avec les PGF de cette installation.

```sh
python -B src/gf_review.py --fr CHEMIN_FR/DefluensCore.pgf --en CHEMIN_EN/DefluensCore.pgf --limit 32
python -B -m unittest discover -s tests -p test_gf_review.py
```

Le rapport JSON sur la sortie standard conserve les empreintes PGF, le profil demandé, les langues observées, les expressions abstraites GF, les réalisations, les analyses concurrentes et la coupure éventuelle. Les trois contrôles par langue portent sur l'attribut positif, sa négation et une action transitive au passé. La réanalyse doit retrouver l'arbre source avec ses arguments. Les autres entrées explorent un rattachement ambigu, une négation quantifiée et une phrase hors domaine. Ce profil borné ne possède aucun argument de quantité. Le texte original et ses bornes Unicode sont conservés même en cas de non-couverture. Aucun sens n'est sélectionné.

Le code 0 indique la réussite des seuls allers-retours contrôlés sans coupure. Le code 1 signale une revue incomplète. Le code 2 indique une entrée invalide ou une indisponibilité technique. Aucune qualification linguistique, publication ou activation n'en découle. Cette sonde est distincte du Pack 02 attendu, des cadres sémantiques U3 et des sorties Spek. Le test d'intégration reste ignoré tant que ni `SENTIENT_PGF_FR` ni `SENTIENT_PGF_EN` n'est fourni. Configurer les deux chemins pour l'exécuter. Les autres tests emploient un double local.
