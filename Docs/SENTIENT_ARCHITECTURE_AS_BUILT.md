# SenTient strict — architecture effectivement documentée au Pack 33

Ce document décrit des composants et routes observés dans le snapshot et rapport PARA33, pas une certification de productivité. Voir [état de clôture](SENTIENT_CURRENT_STATE.md) et les [contrats](SENTIENT_STRICT_RUNTIME.md).

## Flux aller et retour

```mermaid
flowchart TD
    T[Texte FR ou EN] --> I[Contrat d'entrée et segments]
    I --> G[GF / RGL: arbres exacts et rôles]
    I --> S[Analyse stricte finie]
    G --> C[Candidats typés et alternatives]
    S --> C
    D[diK: lexique et labels] --> C
    K[Skope: index et arêtes observées] --> C
    C --> M[Mémoire de discours candidate]
    M --> O[Reçus de preuve et alternatives]
    C --> O
    O -. sélection explicite + verrous privés .-> P[Kristalizer et Kit: batch privé]
    P --> N[KA / KS / KQ privés]
    N --> A[SemantiK: réalisation par assertion]
    A --> F[GF: contrôle typé et retour naturel FR/EN]
```

- `analyze` exécute les routes strictes et, sauf `--strict-only`, RGL. Une lecture sans cadre lexical/graphique reste partielle.
- `analyze-document` segmente, recompose les mentions et liens à partir des témoins natifs, puis observe les candidats externes à nouveau. La fenêtre et les budgets sont bornés. Elle ne choisit aucune identité.
- `private-cycle` est une voie séparée pour sélection explicite avec source et verrous; elle ne signifie pas admission.
- `private-paragraph-fixture` est limitée à 1–2 fixtures de deux phrases, à P50, deux œuvres distinctes, un auteur partagé; deuxième preuve = document entier. Elle exige une qualification privée explicite, analyse fraîche et reçu des témoins. Ne pas la généraliser aux sources arbitraires.

## Autorités (pas de dictionnaire ou stockage parallèle)

| Autorité | Responsabilité | Ce que SenTient ne doit pas faire |
|---|---|---|
| SenTient | Entrées, parse, cadres candidats, spans, ambiguïtés, liens discursifs | Sélection implicite ou canon |
| GF / RGL / GF WordNet | Syntaxe, morphologie, formes et arbres; ressources lexicogrammaticales | Assimiler un arbre ou un synset à un concept accepté |
| diK | Formes, sens, labels Q/P, dictionnaires et provenance | Créer un équivalent parallèle; prendre fallback pour traduction |
| Skope | Recherche bornée par index, observations d'arêtes externes | Interpréter l'absence après coupure comme fausse assertion |
| EncyKlopedia | Sources textuelles, ressources | Prétendre qu'un hash authentifie le sens du texte |
| Kristalizer / Kit / Framework | Construction native, validation des namespaces et contrats; gouvernance | Allouer KQ/KA/KS de production ou activer sans accord |
| SemantiK | Réaliser des assertions natives avec GF | Appeler montage de phrases un plan discursif qualifié |

Une forme, un lexème, un sens, un UID V5.7, un synset, un QID, un KQ et une KA ne sont pas interchangeables. P31/P279 sont des alternatives possibles pour des copules génériques; P37 et P50 ont été exercés dans les essais précédents. Aucune de ces propriétés n'implique la couverture des littéraux ou qualificatifs en discours.

## Routes et modules locaux

| Besoin | Fichier (dans `src/sentient_linguistic/`) |
|---|---|
| CLI | `__main__.py` |
| Contrats et provenance | `contracts.py` |
| Assemblage d'analyse | `engine.py`, `syntax.py` |
| Ressources, normalisation, fédération | `resources.py`, `normalizer.py`, `federation.py`, `wordnet_supply.py` |
| GF/RGL natif | `rgl_bridge.py`, `rgl_native.py`, `rgl_parse.py`, `rgl_semantics.py` |
| Segmentation et mémoire | `discourse.py` |
| Projection sélectionnée | `private_cycle.py`, `rgl_projection.py`, `paragraph_cycle.py` |
| Batch et retour | `native_builder.py`, `transport.py`, `realization.py` |

Le profil contient des pins d'analyse et des pins privés distincts; la consultation seule ne doit pas charger Kit/Kristalizer. Voir les contrats réellement présents, pas seulement cette carte. Les dépendances natives et bases physiques demeurent locales et sous autorité propriétaire.

## Coexistence RC3

La partie RC3 historique emploie Solr/Falcon/OpenRefine/Java/DuckDB et des modèles appris. Elle n'est pas le profil strict décrit ici. Les documents d'architecture RC3 et les plans multilingues historiques restent utiles pour leur périmètre; ne pas mélanger les fonctionnalités des deux voies.
