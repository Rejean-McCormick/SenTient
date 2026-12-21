# SenTient — audit des sources amont et architecture candidate 2.0

Date : 21 décembre 2026. Statut : audit statique ciblé et proposition de refonte, non normative. Aucun changement du code, du canon, des contrats, des données ou des dépôts de kOA. Les neuf archives source fournies sont des snapshots SmartDumper ; elles ne contiennent pas nécessairement tous les fichiers Git ni les artefacts de compilation. Les conclusions concernent les révisions capturées, pas tous les développements historiques ou futurs.

## 1. Décision majeure

SenTient doit conserver son ADN hybride, mais déplacer le centre de gravité de la réconciliation d'entités vers l'analyse linguistique et la formalisation propositionnelle. GF WordNet apporte un pont existant et potentiellement très substantiel entre syntaxe abstraite GF, sens lexical, cadres de VerbNet, rôles et représentations logiques. Falcon original apporte des stratégies symboliques de reconnaissance de relations ; OpenTapioca apporte le rapprochement structuré et la cohérence de graphe ; Ninai et Udiron apportent des modèles d'organisation du sens et de la syntaxe ; OpenRefine et WDTK apportent des patterns de révision, de validation et de préservation des données.

Le profil SenTient strict proposé n'utilise aucun modèle appris à l'exécution. Les ressources lexicales historiquement alignées statistiquement peuvent être consultées comme observations avec provenance et statut explicite, si le propriétaire l'autorise ; elles ne doivent pas être promues par ce fait en certitudes. Une politique plus stricte peut exclure même ces observations. Ne pas utiliser silencieusement un classifieur appris, des embeddings, un POS tagger neuronal ou des probabilités entraînées pour trancher. Les méthodes de développement et les ressources d'origine sont à distinguer du runtime.

## 2. Périmètre des archives

Les comptages ci-dessous correspondent à file_count des index fournis, hors index interne ajouté dans chaque ZIP. Les préfixes de commit sont ceux affichés par le terminal transmis ; le manifeste complet UPSTREAM_MANIFEST.json n'est pas présent parmi les pièces reçues. Ne pas traiter un préfixe tronqué ou l'empreinte du ZIP comme la preuve du commit Git complet.

| Projet | Fichiers indexés | Révision (préfixe observé) | Version de source indiquée |
|---|---:|---|---|
| Falcon2 | 24 | 2560d0de4bd2 | 2.0 |
| GF-Core | 878 | 4ffebc771ea0 | 3.12.0 |
| GF-RGL | 3321 | de191df9dc00 | branche master ; vérifier le manifeste |
| GF-WordNet | 504 | 937d431dffe9 | package Python 0.0.17 |
| Ninai | 109 | 116314001697 | branche main en refonte |
| OpenRefine | 2170 | 6b9044f2e86e | 3.10-SNAPSHOT |
| OpenTapioca | 91 | 977a4f0409f0 | package 0.1.2 |
| Udiron | 63 | 96fdbfa32c72 | branche main en refonte |
| Wikidata-Toolkit | 475 | 20fbf99981fb | 0.18.1-SNAPSHOT |

L'ancienne archive SenTient (RC3 déclaré) et l'export documentaire kOA partiel du 21 décembre ont été relus pour les frontières et la comparaison. Aucun service distant, modèle appris, serveur de recherche ou téléchargement de grammaire lancé. Le runtime GF/PGF et Daison ne sont pas présents dans l'environnement d'audit. Tous les constats d'algorithmes ci-dessous sont fondés sur les sources, pas sur des benchmarks d'exécution.

## 3. GF WordNet : priorité absolue, avant de réécrire les règles

### 3.1 Ce qui est déjà là

GF-WordNet/Parse.gf combine les modules grammaticaux (Noun, Verb, Adjective, Sentence, Question, Relative, Conjunction, Tense, ParseExtend, etc.) et le lexique abstrait WordNet. ParseFre.gf instancie la grammaire française à l'aide de RGL ; ParseEng.gf instancie l'anglais. Ces fichiers sont des sources de grammaire, pas des artefacts PGF testés.

WordNet.gf associe des fonctions abstraites à des sens, catégories et annotations (PWN 3.1). Les concrètes WordNetXXX.gf portent des linéarisations et des paradigmes morphologiques. Les fonctions lexicales ne sont pas à elles seules des KQ, des QID ou des synsets interchangeables. Les correspondances doivent conserver versions, provenance et statut.

Le module Python (python/wordnet/_semantics.py) offre get_synsets(lang, word, cat), get_lexemes, get_synset, get_verb_frames et get_verb_classes. get_synsets exploite lookupMorpho sur la grammaire concrète, puis interroge la base sémantique en transaction de lecture. Les objets Synset exposent les relations lexicales ; le code distingue Guessed, Unchecked, Checked. Le package importe PGF et Daison et attend une grammaire compilée ainsi que semantics.db. Il ne suffit donc pas de copier les fichiers Python dans SenTient.

### 3.2 Inventaire mesuré sur examples.txt

Méthode : comptage des préfixes de ligne et triplets consécutifs frm:/sem:/key:, texte UTF-8, sans exécuter le projet.

| Signal | Nombre |
|---|---:|
| Lignes class: (480 libellés distincts) | 480 |
| Lignes role: | 864 |
| Cadres frm: suivis de sem: et key: | 545 |
| Identifiants composites de cadres distincts | 538 |
| Associations lexicales listées sous key: de ces cadres (non dédupliquées) | 19 493 |
| Toutes les lignes sem: | 1 371 |
| Exemples abs: | 20 979 |
| Exemples abs* (non vérifiés d'après le README) | 3 774 |
| Exemples abs^ (revus mais nécessitant travail, d'après le README) | 50 |

Ne pas additionner ces nombres comme des assertions validées. Les marqueurs abs: correspondent au statut documentaire du producteur, pas à une qualification SenTient. Les 1 371 lignes sem: ne sont pas 1 371 cadres : des annotations sémantiques figurent ailleurs. Certains identifiants composites de cadre répètent ; le consommateur doit conserver l'occurrence, vérifier les conflits et ne pas fusionner par identifiant seul.

Exemple réel (examples.txt, autour de la ligne 230250) : classe begin-55.1, patron GF PredVP Agent (ComplVV Verb ? ? Theme), formule begin(E,Theme), cause(Agent,E), neuf fonctions lexicales liées. Un exemple annoté décrit le commencement d'une action ; il porte un arbre avec mode, temps et polarité et une annotation des rôles. C'est un point de départ pour l'unification d'un AST GF avec un cadre et ses variables, puis l'instanciation d'une proposition candidate.

Les fichiers www-services/glosses.hs et SenseSchema.hs documentent la lecture des cadres, formules et exemples, et leur stockage indexé. SenseService.hs expose les classes, cadres et annotations. PatternMatching.hs implémente un rapprochement de motifs relationnels en suivant des pointeurs de synsets/lexèmes et des environnements de variables ; il ne faut pas le confondre avec un moteur complet d'unification syntaxe -> logique. Réutiliser ses idées mais borner la recherche (fullScan existe dans ce code).

### 3.3 Couverture : fichier existant != grammaire fonctionnelle

Il existe 184 fichiers ParseXXX.gf et 185 WordNetXXX.gf au motif exact de trois caractères (ce dernier inclut API). Un nombre de fichiers n'est pas un nombre de langues opérationnelles. Par exemple ParseAar.gf ne fait qu'étendre WordNetAar et WordNetAar utilise CatZero. Un inventaire de déclarations lin et des marqueurs textuels donne :

| Locale GF | Déclarations lin | --guessed | --unchecked | Lignes contenant nonExist ou variants {} |
|---|---:|---:|---:|---:|
| Eng | 114546 | 0 | 0 | 3 |
| Fre | 114546 | 31171 | 14793 | 15 |
| Spa | 114553 | 36354 | 12383 | 18 |
| Ita | 114546 | 40424 | 14572 | 24 |
| Fin | 114549 | 748 | 5980 | 10018 |
| Ger | 114550 | 58538 | 1 | 185 |
| Nno | 114546 | 94517 | 0 | 14 |
| Aar | 114546 | 9117 | 0 | 104757 |

Comptage statique par déclaration lin au début d'une ligne ; marqueurs sur la même ligne, non exhaustifs, potentiellement superposés. Ne mesure ni les lexèmes distincts réellement disponibles en runtime, ni les traductions justes, ni la capacité de parser. Un statut non marqué n'est pas une validation indépendante. Qualifier par tâche et domaine.

### 3.4 Priorité d'intégration et limites

- Réutiliser les ressources sources déjà épinglées dans diK avant de reconstituer des dictionnaires. La Fédération linguistique R3 de diK documente déjà la lecture d'annotations PWN31 et de déclarations GF WordNet, sans compilation ni paradigmes générés ; elle conserve les observations et les correspondances candidates. Ce chantier n'est donc pas à redémarrer de zéro.
- Créer un profil de lecture ciblé des cadres, associations fonctions -> cadres et arbres annotés, avec locateurs, empreintes, version, état et droits. Le catalogue de cadres réutilisables peut revenir à l'autorité linguistique désignée (Wordbench/diK selon décision propriétaire), pas devenir un deuxième canon.
- Construire et qualifier une grammaire d'analyse FR puis EN à partir des sources réellement présentes. La grammaire de réalisation de SemantiK et la grammaire d'analyse peuvent partager des concepts abstraits ; elles ne sont pas nécessairement inverses ni interchangeables.
- Eviter wordnet.download() sans portée : le README Python avertit d'environ 50 Go pour toutes les langues ; l'exemple d'une seule langue indique déjà des artefacts de plusieurs Go. De plus download()/symlink() effacent le dossier data existant et le premier applique des permissions larges. Ne pas lancer ces procédures dans un environnement installé sans espace isolé et décision explicite.
- Le Makefile calcule Parse.probs à partir d'exemples et possède des outils statistiques. Pour le strict, vérifier les probabilités intégrées au PGF et utiliser un profil d'énumération/choix symbolique explicitement qualifié ; ne pas sélectionner un sens par un poids appris non déclaré. Distinguer analyse structurelle et classement. L'absence de modèle appris au runtime doit faire l'objet de tests.
- Licence : setup.py annonce BSD pour le package Python mais aucun fichier LICENSE global n'a été trouvé dans le snapshot GF WordNet ; les données comportent diverses sources. Droits de redistribution et licences de chaque ressource à vérifier séparément. Aucun code ou corpus réutilisé dans un livrable public à ce stade.

## 4. Falcon 2.0 original : retrouver les bonnes fondations

Le snapshot porte une implémentation Python orientée questions courtes en anglais. main.py importe spaCy et charge en_core_web_sm : Falcon original n'est donc pas une solution entièrement sans modèles appris. requirements.txt épingle notamment spaCy 2.0.12 et Elasticsearch 6.3.1, donc rien ne recommande de redéployer tel quel le stack ancien.

La chaîne principale evaluate() accepte un catalogue de règles, combine des fragments contigus, utilise les mots grammaticaux et les verbes comme séparateurs, interroge les index de propriétés et entités, puis reRank_relations() teste les liens entrants/sortants par SPARQL ASK avec différentiels de score. check_relation_range_type() et les indices interrogatifs contribuent à la résolution. Falcon original recherche des Q/P dans main.py/Elastic/searchIndex.py ; le module SenTient src/main.py observé exploite à la place Sentence-BERT et une proximité vectorielle, sans la même richesse de catalogue de règles.

À reprendre : compounding, n-grams, patrons relationnels, séparation forme/identité, recherche conjointe de relation/référent, contraintes typées. À adapter : API de lecture locale diK/Skope, analyse GF, support des assertions (et non seulement questions), valeurs typées, portées, citations, événements et ordre des candidats stable. À exclure : spaCy appris dans le strict, les anciens services obligatoires, les requêtes SPARQL distantes par défaut, les scores arbitraires en guise d'autorité, la suppression destructrice de ponctuation/stopwords. Un lien absent du graphe ne réfute pas nécessairement une affirmation nouvelle.

MIT observé dans LICENSE. Ne pas confondre l'algorithme Falcon 2.0 original avec le service Python rebaptisé Falcon du snapshot SenTient. Les benchmarks amont sur questions ne constituent pas des mesures d'extraction documentaire du nouveau moteur.

## 5. OpenTapioca : comparaison réelle avec le code historique

Comparaison avec inspect/sentient/opentapioca : fichiers .py/.xml/.json/.rst/.md/.txt, normalisation CRLF->LF ; 62 chemins communs, 58 au contenu identique, 4 différents, aucun ancien seulement, 1 nouveau (settings_template.py). Les différences touchent README.md, app.py, classifier.py et similarities.py. Le reste du dépôt (notamment binaires et autres extensions) n'est pas compris dans ce décompte.

- classifier.py : restauration des paramètres du classifieur retenu après recherche des meilleurs paramètres.
- similarities.py : correction du terme de voisins communs de OneStepSimilarity ; ancienne version proportionnelle au carré du nombre de voisins communs (pour beta fixé), nouvelle à ce nombre.
- app.py : adaptations historiques spécifiques SenTient (service Docker, vérifications et replis de ressources), absentes de la version amont. Ne pas l'écraser par copie automatisée.
- tagger.py : appels Solr TaggerRequestHandler, offsets, limites de longueur/quantité, transformations en Mention/Tag, PageRank et bag-of-words (entraîné). Limites max_length=10000, tagsLimit=500, top 10 tags par mention observées. Le paramètre prune n'est pas effectivement utilisé pour éviter le pruning ; les limites ne doivent pas se traduire en couverture annoncée complète. Vérifier unités d'offset (Solr/Java vs Python) avec caractères hors BMP, accents et texte normalisé.

À réutiliser : modèles Mention/candidats ; principe de FST et de recherche multi-termes ; DirectLinkSimilarity, EdgeRatioSimilarity et version corrigée de OneStepSimilarity comme indices explicables ; extraction d'alias et voisinage. PageRank peut être un indice de popularité, pas une vérité ou une exigence de recalcul massif. Préférer la lecture des index Skope/diK existants ; FST/automate spécialisé seulement si benchmark établit le besoin. Préserver les mentions chevauchantes et les formes courtes utiles. Ne pas réutiliser le LinearSVC/BOW appris dans le profil strict.

Licence Apache 2.0 observée. Conclusion factuelle : dans le périmètre textuel comparé, l'amont n'a pas subi de refonte majeure par rapport à la copie SenTient. Les nombreuses bonnes idées étaient déjà là.

## 6. GF Core et RGL

GF Core gf.cabal version 3.12.0 ; CHANGELOG comporte « New since 3.12 (WIP) ». RGL languages.csv comporte 63 lignes de codes dans le snapshot ; ses colonnes de capacités et le README montrent que cette liste n'est pas un certificat de qualité pour chaque langue. Core contient src/runtime/python/pypgf.c avec Concr.parse, lookupMorpho, fullFormLexicon, et des exemples de segmentation/parse dans src/runtime/python/examples. GF peut servir de moteur d'analyse et de morphologie à travers son runtime, sans recréer un parseur complet. Exploiter des arbres alternatifs, pas seulement le premier du classement. Qualifier aussi les cas sans analyse, les limites de taille et les portions non consommées.

Les licences GF Core distinguent compiler/service GPL et runtime LGPL/BSD ; RGL LGPL/BSD avec provenance/licences lexicales séparées. Les grammaires et artefacts restent sous leurs droits applicables. GF/Wordbench restent autorités grammaticales ; orchestration de parsing et transformation AST -> cadre appartient à SenTient.

## 7. Ninai et Udiron : architecture inspirante, pas parseurs libres

Les deux README indiquent une refonte en cours de qualité du code et documentation, avec un lien vers des révisions antérieures. Sans les anciens snapshots de ces projets, il est impossible de quantifier précisément l'évolution.

Ninai : Constructor (ninai/base/constructor.py) contient type, identifiant, core_arguments, scope_arguments, other_arguments, child_identifiers. argumentfilters.py organise les arguments et vérifie l'absence de cycles dans la hiérarchie de constructeurs. Context, action, attributes, subordinates, contexts/backref.py et les fonctions d'extraction de rôles thématiques P9971 montrent des concepts utiles : argumentation centrale et portée, références internes, contexte et valence. Le code crée des identifiants à compteur et note que la représentation texte n'est pas une sérialisation. Ne pas les utiliser comme identités sémantiques durables. Le moteur est lié à Udiron et tfsl (TwoFiveSixLex) et à des ressources externes, il ne formalise pas automatiquement un texte brut.

Udiron : Catena et CatenaZipper (udiron/base/catena.py et catenazipper.py) modélisent les dépendances syntaxiques et permettent des transformations de type zipper. Le code représente relations, dépendants, traits et flexions, avec une typologie inspirée d'UD et des identifiants Wikidata. C'est une architecture de génération/linéarisation, pas un parseur inverse qualifié. Le README pointe la dépendance tfsl hébergée sur GitLab Wikimedia. Examiner celle-ci uniquement si le choix d'un adaptateur direct le justifie.

À réutiliser : principe de cadres imbriqués, hiérarchies, portée, références, représentation intermédiaire typée, transformations d'arbres. Respecter les IDs KQ/KP et les conventions kOA. Ne pas intégrer un second moteur de réalisation concurrent de SemantiK ou adopter Ninai comme contrat canonique sans décision explicite. Les README annoncent Apache 2.0 sauf exceptions ; vérifier notices et dépendances.

## 8. OpenRefine : révision et scrutateurs plutôt qu'un fork complet

Le nouveau snapshot indique 3.10-SNAPSHOT, Java 21 minimum et frontend Node 24 selon AGENTS.md. L'ancien SenTient a déjà réécrit Cell/Recon pour stocker les candidats lourds dans DuckDB (sidecar). Le Recon amont garde un espace d'identité, candidats, jugement/action/historique/erreur, score et rang. Dans SenTient, Ambiguous est un état supplémentaire et la sémantique du champ matchRank diffère : ne pas échanger les structures sans adaptateur.

Les composants réellement intéressants : modules/core/src/main/java/com/google/refine/expr/MetaParser.java, model/Recon.java et ReconCandidate.java, model/recon/StandardReconConfig.java, extensions/wikibase/schema/WikibaseSchema.java, scrutinizers. Le dossier comporte 29 fichiers *Scrutinizer.java (comptage par nom, non mesure des routines effectivement actives) et des contrôles type, conflits, valeurs distinctes, quantités, calendriers, sources, inverse, compatibilité de qualificatifs. Ces contrôles sont une excellente inspiration pour des validateurs de propositions : portée, rôle, types, source exacte, unité, valeurs non représentables et conflits. Ils doivent être alignés sur l'autorité Framework/Kit, non réécrire le canon.

Ne pas incorporer toute l'application Java : les principes d'édition et de revue peuvent être mis en œuvre par un noyau Python et une UI ultérieure. Licence BSD-3-Clause dans source.

## 9. Wikidata Toolkit : préservation des valeurs et distinctions cruciales

Snapshot pom.xml 0.18.1-SNAPSHOT ; notes de 0.18.0 indiquent Java 17 minimum et migration Jackson 3. wdtk-datamodel/interfaces comprend Statement, Claim, Snak, ValueSnak/SomeValueSnak/NoValueSnak, QuantityValue, TimeValue, LexemeDocument, SenseDocument et FormDocument. Statement conserve qualifiers, références et rang ; QuantityValue expose une précision décimale, bornes et unité.

À utiliser comme référence de conformité documentaire, non comme registre d'autorité Kristal. Préserver différence entre « aucune valeur », « une valeur existe mais est inconnue », « pas de donnée dans la source », « non résolu » ; références et rang ne constituent pas vérité. Les identifiants L/S/F, Q/P et KQ/KP ne se substituent pas. Réutiliser un lecteur via adapter uniquement si Skope/diK ne fournissent pas déjà l'accès nécessaire. Licence Apache 2.0 observée.

## 10. Architecture candidate après l'audit

```text
Médiathèque / EncyKlopedia / texte autorisé (source et positions)
    -> Segmentation réversible
    -> réseau de mentions + formes candidates (diK; algorithmes OpenTapioca)
    <-> analyse GF/RGL/WordNet (arbres alternatifs)
    -> unification arbres -> cadres (catalogue WordNet/VerbNet)
    -> extraction relations (idées Falcon) + contextes (idées Ninai)
    <-> résolution conjointe de contraintes sur graphes (local Skope, Kristals, diK)
    -> graphe d'interprétation non canonique
    -> scrutateur : rôles, portée, polarité, modalité, preuve, valeurs, identité
    -> proposition documentaire / réserve (Kristalizer, Kit)
    -> contrôle de reformulation par SemantiK si supporté
```

Architecture modulaire (Python candidat) à ports d'accès : SourceReader, LexicalLookup, GrammarParser, FrameCatalog, KnowledgeLookup, ConstraintResolver, CandidateProjector, ReviewLog. Ne pas implémenter un second diK, un second Framework ou un fork monolithique des neuf projets. Préférer les artefacts figés/réutilisables et adaptateurs. Une architecture identique en mémoire et persistance doit être démontrée par tests : mêmes entrées et mêmes versions -> mêmes candidats, ordre stable et résultats sémantiques indépendants de l'horloge.

Les données WordNet et les ressources GF ne prouvent pas les faits du document. Pour une phrase nouvelle, le moteur peut proposer un événement nouveau même si le graphe externe ne contient pas sa relation. Les règles linguistiques ne doivent ni confondre negation/modality ni transformer des exemples de sens en faits. Les graphes contextuels sont des indices explicites. Si un frame ne peut être projeté sans perte, différer (conserver source plus structure intermédiaire). Kristalizer 1.3.2 documente déjà la construction documentaire privée à partir de propositions exactes citées. Vérifier récepteur réel, profil Framework et Kit avant intégration.

## 11. Trajectoire de développement optimale

| Lot | Travail | Preuve à obtenir |
|---|---|---|
| U0 | Vérifier manifeste complet, licences, ressources GF/diK installées déjà, versions et interfaces | pas de recompilation ou index massif inutile |
| U1 | Cataloguer un sous-ensemble GF WordNet/VerbNet : fonctions, cadres, rôles, formules, statut, preuves | extraction reproductible ; collisions détectées ; lecture seule |
| U2 | Évaluer parsing FR/EN avec une grammaire épinglée ou un mini-artefact ciblé ; ressources et limites explicites | vrais arbres candidats sur énoncés indépendants, erreurs et abstentions |
| U3 | Unification AST -> cadres et variables, règles de portée ; graphe de travail non canonique | rôles et formules corrects, refus de négation/modèle non supportés |
| U4 | Résolution inverse de diK, Skope et recherche de voisinage ; règles Falcon et OpenTapioca adaptées | homonymes, termes courts et valeurs, aucun choix sur seul score |
| U5 | Projection documentaire et scrutateurs, boucle SemantiK | cas possibles/conditionnels, citations, événements, mapping non destructeur |
| U6 | Benchmark textes humains, corpus gelé distinct des exemples de référence, qualification par langue et domaine | précision, rappel, fidélité des rôles, couverture, mémoire/débit, abstention |
| U7 | Industrialisation et interface de revue, compatibilité legacy | traitements locaux bornés, reprise, absence de réseau et mutation du canon |

Plusieurs lots peuvent être développés horizontalement par profils, mais le premier jalon doit être vertical et réduit : texte réel synthétique -> source -> parse -> cadre -> proposition candidate -> refus explicite en cas d'ambiguïté -> revue. Commencer avec les capacités déjà travaillées des 15 intentions Defluens/GF Observatory et des cadres VerbNet démontrés dans GF WordNet ; une réussite en génération n'est pas un test de compréhension.

Le prochain test doit notamment comparer une même relation exprimée par deux syntaxes FR/EN (passive/active si supportées), vérifier des phrases négatives et modales et un cas où la langue n'a pas de parse. Les test golds doivent être annotés indépendamment pour éviter que le même catalogue masque ses propres erreurs. Aucun seuil chiffré de performance n'est attesté par cet audit.

## 12. Provenance technique

Empreintes SHA-256 des archives ZIP effectivement fournies ; elles servent à rejouer l'audit des octets de cette capture, non à prouver l'authenticité amont ou une release.
    8dd2399045a8c57aec9abceea7b2be85b0dd8d5f2709c61429ac326aa7099319  Falcon2_Code_snapshot.zip
    d6f19321f2f5cd2d335508932ec1b0a752a42ba0d393236fe4ff8524d99d8b03  GF-Core_Code_snapshot.zip
    120ac6986c2aa99b7ad70956bd4737c649e36448b15811d4bd26a4063963425c  GF-RGL_Code_snapshot.zip
    260693eb17a131e5f20e68aac798f16f99608428875bb81936593eebe41fbce4  GF-WordNet_Code_snapshot.zip
    141333d2414dd9146390b770168f053fdbcecb297c0920b6fe223b7d1759761d  Ninai_Code_snapshot.zip
    91cbac38939b844ce25e1b6635380c620a1053400c66d6fb3125497abe705ea1  OpenRefine_Code_snapshot.zip
    817d73fa22a31cda309c8ac2e7d3c8ee1dd351c64968b3c82beb1e2cf19dfac6  OpenTapioca_Code_snapshot.zip
    b513581f4896480dc58787b8df98216ce1499edba4147fbe3c4ea23c855fe951  Udiron_Code_snapshot.zip
    659a88c1fc0b346aaf81a85b90a8c167595babc958ef7c0b01141b37a2c9fb9a  Wikidata-Toolkit_Code_snapshot.zip

Principales références internes, relatives à chaque dépôt :
- GF WordNet : Parse.gf, ParseFre.gf, WordNet.gf, WordNetFre.gf, examples.txt, taxonomy.txt, README.md, Makefile, python/README.md, python/setup.py, python/wordnet/__init__.py, _semantics.py, www-services/glosses.hs, SenseSchema.hs, PatternMatching.hs, SenseService.hs.
- GF Core : gf.cabal, CHANGELOG.md, LICENSE, src/runtime/python/pypgf.c, src/runtime/python/examples.
- GF RGL : languages.csv, README.md, LICENSE.
- Falcon : main.py, Elastic/searchIndex.py, requirements.txt, README.md et LICENSE.
- OpenTapioca : opentapioca/tagger.py, classifier.py, similarities.py, indexingprofile.py, app.py, README.md, setup.py, LICENSE. Comparaison directe du dossier historique SenTient/opentapioca.
- Ninai : README.md, ninai/base/constructor.py, argumentfilters.py, context.py, ninai/constructors/action.py, contexts/backref.py.
- Udiron : README.md, udiron/base/catena.py, catenazipper.py, rendering.py.
- OpenRefine : AGENTS.md, pom.xml, modules/core/src/main/java/com/google/refine/model/Recon.java, ReconCandidate.java, Cell.java, expr/MetaParser.java, extensions/wikibase/src/org/openrefine/wikibase/qa/scrutinizers, LICENSE.txt.
- Wikidata Toolkit : pom.xml, RELEASE-NOTES.md, wdtk-datamodel/src/main/java/org/wikidata/wdtk/datamodel/interfaces, LICENSE.txt.
- kOA : diK docs/FEDERATION_LINGUISTIQUE_R3.md, docs/ai/REFERENCES_EXTERNES_2026-11-30.md, docs/ai/USAGE_C1.md ; Kristalizer docs/WIKIDATA_TOPICS_V132.md ; SemantiK Architect docs/15_ECOSYSTEM_BOUNDARIES.md, 11_FAITHFULNESS_LOCK.md ; Framework spec/v11 et schéma de graphe.

Limites : audit ciblé statique ; pas de campagne de test amont ni accès au code exécutable actuel de toutes les composantes de kOA. On ne conclut pas à une certification, une performance, une version totale de production ou une preuve d'interopérabilité. L'évolution chiffrée n'est évaluée que sur le sous-arbre OpenTapioca commun à l'ancien snapshot ; les autres révisions historiques n'ont pas été fournies.
