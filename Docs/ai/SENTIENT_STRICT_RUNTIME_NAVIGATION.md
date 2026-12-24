<!-- sentient-doc33-closeout:begin -->
> **Point d’arrêt documentaire — 23 décembre 2026.** Profil strict local candidat `0.6.0` (Pack 33) qualifié sur deux fixtures privées de deux phrases P50, sans activation ni admission canonique. Voir [l'état attesté](../SENTIENT_CURRENT_STATE.md) et [le guide de reprise IA](SENTIENT_AI_HANDOVER.md). Pour le chantier strict, ces deux points d'entrée actualisent les anciens états, dates et priorités de cette page; les consignes propriétaires, contrats et pins restent prioritaires. Les notes RC3 et les anciens gates (dont l'attente historique Pack 02/27.1) sont conservés comme historique, non comme état courant du moteur strict. Aucun nouveau développement n'est lancé par cette clôture.
<!-- sentient-doc33-closeout:end -->

# Entrée IA : SenTient strict

1. Lire les instructions racine AGENTS.md et les index Docs/ai existants. Ce document est un complément, pas un remplacement.
2. Lire Docs/SENTIENT_STRICT_RUNTIME.md. Le but invariant: texte ↔ Kristal, sans LLM au runtime; préserver autorités, provenance et alternatives.
3. Code: src/sentient_linguistic/__main__.py (CLI); contracts.py (preuve exacte); syntax.py (familles finies + témoin GF); resources.py + normalizer.py (Skope indexé, diK V6); engine.py (assemblage); private_cycle.py (projection isolée explicite); native_builder.py, realization.py, transport.py (contrats natifs portés des essais 25/27.5).
4. Tests: tests/test_linguistic_strict.py. Rapport STRICT28 dans SenTient-Next/runs. Vérifier SUMMARY.json et analysis/CANDIDATES.json; ne jamais confondre status "strict_profile_installed_candidate_only" et activation.
5. BATCH275: 4 documents, 4 témoins GF, 2 cycles privés P50, 4/4 réalisations FR/EN. DOC274: cycle privé P37 antérieur. Ne pas extrapoler à l'ensemble du langage. Italien (langue romane) différé faute d'arête; Petit Prince: distinguer œuvre Q25338, édition Q15942359 et production théâtrale Q112186324. Les descriptions guident la revue, pas l'equivalence. Toute sélection privée doit être explicite et reproduite en analyse fraîche.
6. Prochaine priorité: fédérer dans ce point d'entrée les adaptateurs existants RGL/WordNet et V5.7/R4/lexèmes (FED272). Mesurer couverture indépendante, alternatives, coût des appels sur index existants; aucune reconstruction, aucune prétention d'intégralité.
7. Aucun changement git, publication, activation, admission diK, ou écriture canonique implicite. Pas de Falcon/transformers dans ce profil. Les versions RC3 et strict coexistent.

**Pack28.2** : lire DEPENDENCY_AUDIT.json et SUMMARY.json. Ne jamais traiter une dérive Kit comme une dérive du moteur GF/Skope/diK. Le contrat analysis_plus_private/1 garde les pins historiques; la projection privée vérifie l'ensemble avant tout appel au code natif. La qualification de l'analyse seule ne prouve pas la production de Kristal ni la réalisation bilingue.

**Pack28.3** : le rapport STRICT282 a montré deux écarts seulement. C0 est vérifié par les quatre liens identité–racine utilisés; le delta Kit fsync est reconnu uniquement si les octets observés et leur inverse retrouvent les SHA historiques. Lire DEPENDENCY_AUDIT et KIT_CLI_REVIEW_RECEIPT. Ne pas confondre le delta revu avec une activation ou une nouvelle version propriétaire.

**Pack29** : partir du profil strict-0.2.0 et lire SUMMARY.json,
REGRESSION_COMPARISON.json, analysis/CANDIDATES.json,
analysis/LEXICAL_FEDERATION.json et analysis/WORDNET_SUPPLY.json.
Dans le code, lire resources.Indexed.reverse/match_point/join, federation.federate
et wordnet_supply.observe. mul est neutre, les UID V5.7 ne sont pas des QIDs,
les liens de sens R4 et lexèmes sont des candidats, jamais des équivalences.
Ne pas injecter les QIDs Notre-Dame/Les Misérables/Victor Hugo depuis un rapport.
Le moteur n'auto-sélectionne aucune identité; les tests de régression exigent
la conservation des huit paires STRICT283 et aucun positif des contrôles négatifs.
Garder les limites, les collisions, les routes différées et la source de preuve.
Le raccordement GF-WordNet n'élargit pas encore les 19 constructions strictes.

**Pack30** : profils strict-0.3.0; lire rgl_bridge.py, rgl_native.py,
rgl_parse.py et rgl_semantics.py. Lire RGL_ANALYSIS.json, les registres
actifs et les compilations sous analysis/RGL, puis REGRESSION_COMPARISON.json.
Séparer strict et RGL : un résultat RGL est un candidat à revoir, jamais
un mandat d'utiliser private-cycle ni une preuve documentaire. Le moteur
préserve 45 paires FED29, exige au moins une entrée indépendante RGL seule,
et interdit tout positif des contrôles négatifs. Pour usage rapide strict,
analyze --strict-only. Les QIDs de tests ne doivent jamais être injectés dans
la résolution. Conserver la multiplicité des éditions, sens et ambiguïtés.

**Pack31** : lire rgl_projection.py, private_cycle.py et native_builder.py.
private-selection/2 exige route rgl, witness_id, source_scope, Q/P/Q
et scope private_only; l'analyse doit être fraîche. Ne pas injecter de QID
depuis les cas historiques. CANDIDATES.rgl_receipt lie les preuves RGL
à l'entrée et au profil. Lire TRIAL_SOURCE_RECEIPTS, PRIVATE_TRIAL_PLAN,
PRIVATE_SCOPE, PRIVATE_NATIVE_BATCH, FULL_TYPED_GF_ROUNDTRIPS et
NATIVE_SEMANTIK_ROUNDTRIPS. La fixture authored_test_fixture est une
qualification technique distincte avec URN; ne jamais la traiter
comme document externe. Le strict historique reste indépendant.
Le projet n'est pas encore en production; aucune auto-admission.

**Pack32** — read discourse.py, rgl_semantics.py, rgl_parse.py and
the optional document-mode branch of rgl_bridge.py. The RGL31 report is
qualified: both private cycles, 45/45 strict and 64/64 RGL candidates
retained. Profile 0.5.0 is only installed after its own qualification.
Read DISCOURSE_QUALIFICATION.json, documents/DOCUMENT_SEGMENTS.json,
documents/sentence_analysis/RGL_ANALYSIS.json,
documents/DISCOURSE_CANDIDATES.json and REGRESSION_COMPARISON.json.
The new CLI analyze-document is independent of private-cycle; original
reference and antecedent spans remain distinct, and contextual lookup
does not authorize documentary projection. All 10 qualification
paragraphs are authored fixtures. Native pronoun/nominal witnesses
are separate from opaque PN probes. Preserve ambiguity, unknown gender,
scope, bounds, source receipts and prior-versus-current external
candidate continuity. Never inject the expected names/QIDs from the
installer into runtime; never claim documentary entailment or general
discourse comprehension based on this bounded corpus.

For a resumed qualification, inspect `RESUME_RECEIPT.json` and
`sealed_DISC321/` before interpreting the native evidence. Inspect
`documents/DISCOURSE_COMPOSED_UNGROUNDED.json` separately from
`documents/DISCOURSE_CANDIDATES.json`: the first is pre-lookup memory,
the second carries fresh indexed context. The normalizer is shared via
`normalizer.skope_normalizer`; never substitute a guessed function name,
replace the Skope owner file, or build a new index to bypass a lock.

**Pack33** — `paragraph_cycle.py` is a separate, authorized, authored
two-sentence fixture path. Inspect `PARAGRAPH_TRIAL_SELECTION_RECEIPT.json`,
`NATIVE_INPUT_BATCH.json`, `PRIVATE_NATIVE_BATCH.json`,
`PARAGRAPH_NATIVE_LINKS.json`, `FULL_TYPED_GF_ROUNDTRIPS.json`,
`NATIVE_SEMANTIK_ROUNDTRIPS.json` and `PARAGRAPH_REALIZATIONS.json`
inside `private_paragraph/`. The contextual source quote is the whole
paragraph, not a fabricated sentence with a substituted subject. Selections
are test parameters only; do not insert them into the ordinary analyzer.
Do not claim natural output is a native multi-statement discourse planner.
