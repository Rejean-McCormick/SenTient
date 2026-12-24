# Guide d'utilisation — profil candidat strict 0.6.0

Ce guide est une référence locale, pas un installateur de moteur. Ne lancer une commande qu'avec autorisation, profil local valide et ressources verrouillées. Le Pack documentaire ne lance aucune commande d'analyse.

## Prérequis observés

- Checkout SenTient Windows qualifié; Python 3.14.3 et GF 3.12 sur le poste du rapport.
- Profil local `strict-0.6.0/profile.json` installé par Pack 33; résoudre son chemin à partir du rapport, pas à partir d'une supposition.
- Ressources GF, diK, Skope et manifests déjà présents, pins vérifiés. Cycle privé: dépendances Kristalizer/Kit/Framework/Arketype/SemantiK supplémentaires.
- Répertoire de sortie **nouveau**, hors des racines protégées et des propriétaires. Aucun téléchargement ni reconstruction d'index demandés par ce guide.

## 1. Observer une phrase

Exemple d'entrée UTF-8 `sentence.json` (texte non vérifié, analyse candidate seulement) :

```json
{"format":"sentient.linguistic.input/1","rows":[{"id":"exemple-fr","language":"fr","text":"Victor Hugo a écrit Les Misérables."}]}
```

Depuis la racine SenTient, avec chemins locaux adaptés :

```powershell
$profile = "C:\mycode\SenTient-Research\SenTient-Next\profiles\strict-0.6.0\profile.json"
$inputFile = "C:\mycode\SenTient-Research\sentence.json"
$out = "C:\mycode\SenTient-Research\SenTient-Next\runs\manual-" + [guid]::NewGuid().ToString("N")
py -3 -B -m src.sentient_linguistic analyze --profile $profile --input $inputFile --out $out
```

Ajouter `--strict-only` pour la voie stricte seule. Inspecter `SUMMARY.json`, `CANDIDATES.json` et `RGL_ANALYSIS.json` si produit. En cas d'échec ou de zéro cadre, garder le texte et les traces sans inférer l'absence d'un fait.

## 2. Observer le discours

`document.json` :

```json
{"format":"sentient.linguistic.document/1","documents":[{"id":"example","language":"en","text":"Charles Dickens wrote Oliver Twist. He wrote David Copperfield."}]}
```

```powershell
$inputFile = "C:\mycode\SenTient-Research\document.json"
$out = "C:\mycode\SenTient-Research\SenTient-Next\runs\document-" + [guid]::NewGuid().ToString("N")
py -3 -B -m src.sentient_linguistic analyze-document --profile $profile --input $inputFile --out $out
```

Lire `DOCUMENT_SEGMENTS.json`, `DISCOURSE_CANDIDATES.json`, `DISCOURSE_COMPOSED_UNGROUNDED.json`, `CONTEXT_LEXICAL_FEDERATION.json`, `SUMMARY.json` et les preuves RGL dans les sous-dossiers. Le candidat unique est toujours une observation, pas une identité sélectionnée. Les cas ambigus ou non résolus ne doivent pas être forcés.

Limites observées dans `load_documents`: 1–12 documents, texte de 1–12000 caractères, 24 segments au total, entrée JSON ≤ 512 KiB, FR/EN. La limite de format n'est pas une promesse de couverture. Une source optionnelle exacte a les clés `path`, `sha256`, `revision_url` HTTPS, octets UTF-8 identiques au texte; elle n'atteste pas la vérité. Ne pas marquer un texte externe comme fixture.

## 3. Projection et retour (réservés aux essais explicites)

Ne pas fabriquer de sélection, copier les IDs du rapport pour les injecter dans une analyse, ni contourner un échec. Utiliser le contrat du [runtime](SENTIENT_STRICT_RUNTIME.md) et les preuves fraîches. Le format `sentient.linguistic.private-paragraph-fixture/1` exige un manifeste `scope: authored_test_fixture_private_only`, 1–2 documents, deux triples P50 explicites, SHA du texte, IDs de témoin/lien/contexte ; l'entrée doit être une fixture explicitement autorisée, deux phrases et 5–500 caractères. Les deux œuvres diffèrent et l'auteur candidat est partagé.

La commande `private-paragraph-fixture` nécessite `--selection` et `--authorize-private-paragraph-fixture`. Elle construit un batch isolé et vérifie roundtrips, provenance et KQ natif partagé. Elle ne peut traiter un document arbitraire ni publier. Aucun choix de sélection automatique n'est fourni dans ce guide. La commande `private-cycle` suit son propre contrat (`--authorize-private-projection`, et `--authorize-test-fixture` seulement si prévu). Lire la source et demander une autorisation spécifique avant réexécution.

## Ce qu'il faut remettre lors d'une future demande

Le fichier d'entrée (si autorisé), le profil ou son reçu non sensible, les chemins et versions des ressources, le rapport ZIP exact et SHA, le statut et les limites. Conserver les journaux d'échec et signaler ce qui n'a pas été exécuté. Garder les données privées et les paramètres locaux hors d'un wiki public.
