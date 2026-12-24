<!-- sentient-doc33-closeout:begin -->
> **Point d’arrêt documentaire — 23 décembre 2026.** Profil strict local candidat `0.6.0` (Pack 33) qualifié sur deux fixtures privées de deux phrases P50, sans activation ni admission canonique. Voir [l'état attesté](SENTIENT_CURRENT_STATE.md) et [le guide de reprise IA](ai/SENTIENT_AI_HANDOVER.md). Pour le chantier strict, ces deux points d'entrée actualisent les anciens états, dates et priorités de cette page; les consignes propriétaires, contrats et pins restent prioritaires. Les notes RC3 et les anciens gates (dont l'attente historique Pack 02/27.1) sont conservés comme historique, non comme état courant du moteur strict. Aucun nouveau développement n'est lancé par cette clôture.
<!-- sentient-doc33-closeout:end -->

# SenTient strict — candidat local 0.1.0 (Pack 28)

## Objectif directeur

Transformer du langage naturel en connaissances Kristal traçables, puis les connaissances en langage naturel, **sans modèle appris au runtime**. GF porte la construction grammaticale; les identités et relations proviennent des observations du patrimoine existant. SenTient ne devient ni propriétaire de diK, ni de Skope, ni du canon. Kristalizer et Kit construisent les artefacts natifs; SemantiK réalise les assertions. L'ambiguïté n'est jamais une admission.

Ce module est **additif**. RC3 et son point d'entrée historique restent inchangés. Aucun service n'est lancé, aucun package n'est téléchargé, aucun index n'est créé, aucun Git commit/push.

## Exécution locale

Depuis `C:\mycode\SenTient\SenTient` (Python 3.14 et GF 3.12 qualifiés sur le poste par les essais antérieurs) :

    py -3 -B -m src.sentient_linguistic analyze --profile <profile.json> --input <input.json> --out <nouveau-dossier-hors-proprietaires>

Le manifeste local est fourni par l'installateur. Le rapport d'installation contient le chemin exact (`installed_profile`). Le profil comporte des chemins locaux: ne pas le commettre dans un dépôt public. Les SHA des sources, l'inventaire diK, la taille et mtime des bases, et l'absence de sidecar SQLite sont vérifiés. Il ne s'agit pas d'un hachage complet des 134 Go.

Entrée JSON UTF-8 :

    {"format":"sentient.linguistic.input/1","rows":[{"id":"essai","language":"fr","text":"Victor Hugo a écrit Les Misérables."}]}

Une entrée documentaire ajoute `source` avec `path`, `sha256`, `revision_url`, `source_id`, `start`, `end` (indices de caractères Unicode; fin exclusive), `markup` = `plain` ou `wikitext`. La phrase doit être exactement le texte de cet extrait après retrait du balisage limité supporté. Un hash local n'authentifie pas à lui seul la provenance réseau ni l'entailment.

Sorties: SUMMARY.json, CANDIDATES.json, grammaire GF et journaux. Chaque relation conserve les candidats concurrents, les lectures indexées, les limites, les descriptions et les témoins GF. Le retour par adjacence autorise un rôle absent des premiers hits uniquement après lecture ponctuelle du nom exact ou alias indexé. Une absence est partielle, jamais une preuve de non-existence.

## Projection privée explicite

    py -3 -B -m src.sentient_linguistic private-cycle --profile <profile.json> --input <input.json> --selection <selection.json> --out <nouveau-dossier> --authorize-private-projection

Selection JSON:

    {"format":"sentient.linguistic.private-selection/1","row_id":"essai","subject_qid":"Q180736","property":"P50","object_qid":"Q535","scope":"private_only"}

La sélection n'est valable que si la nouvelle analyse reproduit la paire exacte, une construction GF et une preuve documentaire locale. Un simple texte saisi sans source ne peut pas construire de KA/KS. Le module appelle l'interface documentaire native de Kristalizer, valide la projection avec Kit, puis réalise et reparse en FR/EN via SemantiK et GF. Les identités sont provisoires et les mappings candidats, dans un namespace isolé. Un échec de réalisation est partiel, pas un succès du cycle. Les termes V6 absents ne sont pas inventés; pour P50 un titre/nom peut être transporté littéralement comme candidat documentaire, marqué non traduit.

## Portée et travail restant

- 19 familles de constructions contrôlées FR/EN, slots de surface dérivés du texte. Ce n'est pas une grammaire RGL/WordNet exhaustive ni une désambiguïsation générale. P31/P279 restent alternatives pour la copule générique.
- Skope compact: index `idx_name_norm`, arêtes calibrées P31/P279/P37/P50, accès indexés et bornés. Le normaliseur consommateur Skope est connu; le normaliseur producteur n'est pas établi. Aucune couverture globale garantie.
- diK V6: accès natif direct Q/P vers labels et descriptions FR/EN, non reverse intégral. Le profil garde le contrat de source V6.
- WordNet, GF-RGL, CILI, Cygnet, diK V5.7/V5.8, R4/R5/R6/R7, lexèmes Wikidata et les ressources EncyKlopedia restent documentés par les packs 21–27.5 et les documents existants. Ils ne sont pas tous raccordés à ce point d'entrée permanent. Ne pas créer de nouvelle base pour les intégrer; connecter les routes déjà qualifiées avec les preuves/versions exactes.
- La projection privée de ce profil ne traite que les entités et relations simples non qualifiées. Se référer au Pack 25 pour le transport natif des assertions existantes avec littéraux/qualificatifs. Pas de perte silencieuse: les contextes textuels non projetés restent dans les preuves.
- Admission propriétaire, couverture sur texte indépendant, intégration RGL/WordNet et federation lexicale complète restent nécessaires avant une mise en production.

## Correctif Pack 28.2 — qualifications séparées

Le profil strict candidat 0.1.1 sépare les ressources d'analyse (GF, Skope, diK, leurs sources, les snapshots SQLite) des dépendances de projection privée (Kristalizer, Kit, Framework, Arketype, SemantiK).
Les empreintes historiques ne sont pas remplacées. La consultation linguistique ne charge aucun code Kit/Kristalizer/SemantiK. Si une dépendance privée a dérivé, le moteur d'analyse peut être installé après qualification de ses propres dépendances; `private-cycle` refuse toute exécution du code propriétaire privé tant que son contrat n'est pas revérifié. Un résultat `strict_analysis_installed_private_deferred` n'est pas une qualification du cycle natif.
Le rapport DEPENDENCY_AUDIT.json inventorie tous les verrous en un passage, avec état partagé/privé, et des diffs bornés contre les blobs historiques Git lorsqu'ils sont localement disponibles. Exception étroite : conversion exacte LF/CRLF du seul point d'entrée Kit tools/kristal.py acceptée si les octets historiques peuvent être reproduits intégralement, et si les octets observés sont verrouillés séparément. Ni réécriture de fichier ni changement d'empreinte historique.

## Pack 28.3 — contrats propriétaires revus après STRICT282

Le registre C0 est une ressource de découverte, pas un fichier de code ni une base linguistique. Vérifier à chaque lecture exactement les quatre identités/racines historiques (diK, Skope, EncyKlopedia, SenTient). Une entrée manquante, dupliquée ou déplacée bloque; une actualisation indépendante du registre ne bloque pas les ressources déjà verrouillées. L'empreinte historique du registre est conservée, l'empreinte observée figure au reçu.

Le fichier Kit `tools/kristal.py` observé dans STRICT282 est un delta exact et revu: paramètre `sync=False` de write_json et appel `sync=True` dans cmd_activate_v9 (correction fsync Windows). La reconstruction à partir du blob Git historique donne exactement les octets observés. La vérification inverse doit reproduire intégralement l'empreinte historique, en plus de l'empreinte exacte du fichier courant. Ce delta ne vaut que comme candidat d'essai privé, pas comme qualification indépendante du Kit. L'activation reste interdite dans native_builder. Toute autre dérive continue de bloquer la projection.

## Pack29 — 0.2.0 candidat, fédération lexicale permanente

La commande analyze conserve les constructions strictes finies, ajoute un traitement neutre
mul à la recherche idx_name_norm et à la lecture ponctuelle des voisins.
mul n'est jamais un libellé attesté FR/EN. Les candidats et leurs autres
preuves sont conservés, et un lien de sens lexical n'est pas une équivalence.
L'arête Skope calibrée doit être effectivement trouvée. Aucun QID historique
n'est injecté dans le moteur. Les QIDs du corpus de contrôle restent exclusivement
dans l'installateur de qualification.

federation.py consulte les shards V5.7 FR et EN (lemme/forme, UID non-QID),
le magasin Wikidata lexèmes FR/EN/SQ (liens de sens candidats) et le
service natif diK R4 en lecture seule. Le profil configure les empreintes
de fichiers et le manifeste R4 observés dans FED272. Aucune auto-actualisation
des pins. En cas de dérive ou de budget dépassé, les routes facultatives
restent différées et leur portée est déclarée; les autres routes restent utilisables.
wordnet_supply.py lit les blobs GF-WordNet de RGL21, groupe les expressions
identiques et conserve les sens concurrents. C'est une alimentation lexicale
diagnostique, pas une nouvelle grammaire GF/RGL générale.

Profil : C:\mycode\SenTient-Research\SenTient-Next\profiles\strict-0.2.0\profile.json.
Le contrat private-cycle reste inchangé; ses vérifications sont toujours
obligatoires. Aucun cycle privé supplémentaire n'est exécuté lors de cette mise à jour.
Le précédent cycle Petit Prince privé est référencé comme succès de STRICT283,
pas comme preuve d'une admission de production.

Prochain verrou : généraliser l'analyse syntaxique RGL avec alimentation
lexicale attestée, puis mesurer les portées, la liaison de rôles et la
projection sur un corpus indépendant. Les valeurs typées/qualificatifs
doivent emprunter les contrats natifs déjà éprouvés au Pack25. Ne pas
construire de nouvelle base ni imposer une nouvelle autorité sémantique.

## Pack30 — 0.3.0 candidat, route RGL native intégrée

La CLI analyze lance les deux voies du moteur. Le résultat CANDIDATES.json
conserve le contrat strict (frame, native_witness, relations, status)
et expose rgl_hypotheses, overall_candidate_status; une hypothèse RGL contient
ses offsets source, identifiant de témoin, alternatives P/Q et preuves de
relation. RGL_ANALYSIS.json relie le témoin aux arbres, aux opérateurs et
aux registres lexicaux. Une hypothèse RGL n'est pas une validation documentaire,
ni une identité choisie ni une projection privée autorisée.

Le moteur exporte le commit exact GF-RGL dans un espace temporaire, vérifie
l'inventaire historique, compile LangFre/LangEng enrichis de groupes GF-WordNet
et de sondes de noms fondées sur les spans observés. Les sondes ne sont pas des
entrées lexicales approuvées. Les règles sémantiques travaillent sur
constructeurs RGL, rôles et polarité; une arête Skope ne remplace jamais les
preuves de rôle. Les analyses limitées sont explicites. Les formes source
et les sens concurrents sont conservés. P31/P279, P37 et P50 restent les
seules relations calibrées; les autres phénomènes syntaxiques sont
diagnostiques. Aucune garantie de compréhension exhaustive.

Le profil strict-0.3.0 est distinct des profils historiques. analyze --strict-only
évite la compilation RGL. private-cycle conserve exclusivement la voie
strict jusqu'à qualification documentaire explicite de la nouvelle voie.
La compilation native par lot est une étape mesurable; un futur cache de
grammaires devrait être scellé par commit, compilateur, inventaire des entrées
et empreinte PGF, sans toucher aux dépôts propriétaires.

La suite : qualification documentaire RGL -> projection native -> réalisation,
puis récupération des contrats valeurs typées et qualificatifs Pack25.

## Pack31 — profil 0.4.0 candidat : RGL vers Kristal natif

Le contrat private-selection/1 reste la voie strict historique.
Le profil private_rgl_contract = sentient.linguistic.private-selection/2
autorise une voie RGL privée explicite. Exemple de sélection (remplacer
l'identifiant par le témoin réellement observé dans l'analyse fraîche) :

    {"format":"sentient.linguistic.private-selection/2","row_id":"essai","route":"rgl","witness_id":"rgl-...","subject_qid":"Q38","property":"P37","object_qid":"Q652","scope":"private_only","source_scope":"documentary"}

Avec la commande private-cycle et --authorize-private-projection,
le moteur exécute une analyse fraîche RGL. Il vérifie le reçu de preuve
et le SHA du fichier RGL_ANALYSIS.json, reconstruit l'hypothèse structurelle,
vérifie les spans, la polarité, le témoin de retour en surface, le couple
Q/P/Q explicitement sélectionné et l'arête Skope, puis les octets et
offsets exacts de la source. Aucune utilisation d'un couple historique
en remplacement de l'analyse fraîche. Les lectures V6 de la route RGL
fournissent les libellés; les alternatives sont conservées. La construction
native Kristalizer/Kit et la réalisation SemantiK-GF reprennent les
contrats déjà qualifiés. Les opérateurs temporels et autres éléments
non projetés restent dans la preuve, pas dans des qualificatifs inventés.

Source documentaire : source_scope documentary (défaut du contrat antérieur).
Un document fourni localement avec une citation exacte n'est pas à lui seul
une preuve d'entailment ou d'authenticité indépendante. Un texte de test
peut entrer dans un cycle privé distinct uniquement si source_scope =
authored_test_fixture, source URL urn:sentient:qualification:..., markup plain,
et --authorize-test-fixture en plus de --authorize-private-projection.
La sélection v1 refuse ce type. Le namespace de fixture, sa source URN
et les reçus explicites restent distincts de toute projection documentaire.
Le graphe natif garde les identités provisoires et les mappings candidats.

Les deux essais Pack31 ciblent le vrai extrait Italy/Italian et le texte de
qualification RGL-only Margaret Mitchell/Gone with the Wind. Même si tous
deux réussissent, le second n'est pas une preuve documentaire réelle;
ne pas l'admettre ni l'utiliser comme source de connaissance canonique.
Aucune projection implicite des autres candidats.

Suite : rendre le contrat valeurs typées/qualificatifs natifs (Pack25)
accessible depuis une analyse source avec conservation des portées,
puis qualifier le cache RGL et les usages opérationnels.

## Pack32 — native document discourse, proposed candidate profile 0.5.0

Pack31's RGL31 report attests strict 45/45 and RGL 64/64 retained, plus
two distinct private native cycles (documentary Italy and authored
Mitchell fixture). Pack32 preserves the private contract; no new private
KA/KS is allocated. The next engine layer is document-local discourse
memory, not a new canonical graph store.

New CLI:

    python -B -m src.sentient_linguistic analyze-document --profile PROFILE --input DOCUMENT_JSON --out NEW_OUTPUT_DIR

Profile marker: document_contract = sentient.linguistic.document/1.
Example (authored qualification):

    {"format":"sentient.linguistic.document/1","documents":[{"id":"example","language":"en","qualification_fixture":true,"text":"Jane Austen wrote Emma. She wrote Pride and Prejudice."}]}

Ordinary user text omits qualification_fixture. An optional source
requires path, sha256 and revision_url and must reproduce exact UTF-8
document text; a fixture cannot claim documentary provenance. All input
is bounded (1–12 documents, 24 sentences total, FR/EN, 500 characters
per segment). Punctuation-based segmentation retains exact character
offsets and paragraph boundaries; abbreviations and complex boundaries
remain limitations. No interpretation of a whole document is implied
merely by passing a batch of sentences.

The optional document-mode native analysis records UsePron and
singular demonstrative/definite DetCN witnesses separately. It prevents
reference-shaped surface probes and strict slots from masquerading as
named entities. Existing analyze/private-cycle behavior is unchanged.
discourse.py creates local candidate referents from native affirmative
roles and limited predicative lexical hints, retains prior mentions in a
bounded six-sentence window, and produces links only to earlier mentions
in the same document. Identical observed surface and role grouping is
hypothetical, not identity equivalence. No gender, number/personhood or
specific subtype approval is inferred. No learned model, hardcoded QID
or prior historical selection at runtime.

A contextual lookup frame is separate from the source frame: e.g. an
observed "She" reference and an observed antecedent "Jane Austen" have
distinct exact spans. The contextual query may test author relations using
the antecedent's surface; it must not replace the original text or claim
a new GF source witness. Each external pair states whether the external
candidate was also observed in an earlier role within the current window.
Other candidates and no-prior-evidence cases remain visible. Neither a
single compatible candidate nor graph support selects an identity.

Output: DOCUMENT_SEGMENTS.json, sentence_analysis/RGL_ANALYSIS.json,
DISCOURSE_CANDIDATES.json, CONTEXT_LEXICAL_FEDERATION.json, SUMMARY.json.
The installer writes DISCOURSE_QUALIFICATION.json and retains the
baseline sentence regression comparison and prior private receipts.
Qualification inputs are authored fixtures, not documentary entailment.
Required fresh gates: EN and FR shared external candidate continuity;
explicit ambiguous and unbound-reference controls; no positive
negative/question or cross-document/future links. Other coverage may be
partial. No document projection/private-cycle authorization in this
format; no native assertion may be built from contextual substitutions.

Next: strengthen type, gender/number, event and operator semantics from
attested resources; extend discourse to literals and qualifiers using
existing native Pack25 contracts; qualify actual documentary paragraphs
and cross-sentence projection with multi-span native evidence.

### Discourse qualification resume (Pack 32.2)

The sentence and document routes share the same pinned Skope `_norm`
normalizer. A sealed qualification replay may reuse previously completed
native analyses only after checking the source archive, input and profile
receipts and current resource snapshot. It records that native evidence
was reused; contextual joins are performed anew. Ordinary
`analyze-document` calls perform fresh native sentence analysis, not
a replay of the qualification corpus. No contextual candidate is an
admitted native Kristal or a selected antecedent.

### Private paragraph fixture qualification (Pack 33)

Profile 0.6.0 adds a separate, explicitly authorized
`private-paragraph-fixture` candidate route. It does not modify ordinary
sentence or document analysis. For an exact authored test paragraph of
two sentences (maximum 500 characters), a manifest selects two observed
P50 triples, one native direct witness and one native contextual link.
Both assertions must share the same observed author candidate. The
second proof quotes the entire paragraph, so the source contains both
the antecedent and the pronoun. A single native private batch is built
and checked for distinct KA/KS and a shared native KQ. No new owner
identity, identity-selection rule or documentary approval is inferred.

Usage (only after the private qualification passes):
`
python -B -m src.sentient_linguistic private-paragraph-fixture --profile PROFILE --input DOCUMENT_JSON --selection SELECTION_JSON --out NEW_OUTPUT --authorize-private-paragraph-fixture
`

The action requires an explicit selection with exact paragraph SHA and
native witness/link/context IDs; it fails closed on a missing or
ambiguous link. This is not arbitrary document admission. The generated
paragraph surfaces are ordered concatenations of individually checked
native SemantiK sentences, not a native discourse planner and not a
general paragraph inverse. All fixtures remain isolated and provisional.
