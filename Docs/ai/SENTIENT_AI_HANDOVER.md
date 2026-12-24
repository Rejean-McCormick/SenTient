# START HERE — IA de développement, SenTient (clôture Pack 33)

## Mission et état

La refonte s'arrête au profil local candidat `strict-0.6.0`, rapport `PARA33-20261223-181639-7b1a4db9`. La qualification technique de deux paragraphes privés P50 a réussi, la compréhension générale des documents et le planificateur discursif natif ne sont pas établis. La clôture documentaire ne modifie pas ce résultat. Il n'y a aucun chantier de code à commencer sans nouvelle demande du propriétaire.

L'objectif directeur est texte naturel ⇄ sémantique typée ⇄ Kristal ⇄ SemantiK/GF, sans LLM ou modèle appris à l'exécution stricte. L'IA qui travaille sur le dépôt n'est pas intégrée à ce runtime.

## Ordre de lecture minimal

1. [AGENTS.md](../../AGENTS.md) : consignes et autorisations, toujours prioritaires.
2. [État de clôture](../SENTIENT_CURRENT_STATE.md) : ce qui est attesté et ce qui ne l'est pas.
3. [Architecture effective](../SENTIENT_ARCHITECTURE_AS_BUILT.md) et [guide utilisateur](../SENTIENT_USER_GUIDE.md).
4. [Navigation technique stricte](SENTIENT_STRICT_RUNTIME_NAVIGATION.md) puis [contrats runtime](../SENTIENT_STRICT_RUNTIME.md), lire uniquement les modules nécessaires.
5. [Guide validation](../SENTIENT_VALIDATION_GUIDE.md) et [reçu synthétique](../qualification/PARA33_FINAL_RECEIPT.json); demander le rapport ZIP original si absent.
6. [Historique et reprise](../SENTIENT_ROADMAP_AND_HISTORY.md) : priorités futures conditionnelles, non plan d'exécution.
7. Pour les autres propriétaires : [navigation linguistique](SENTIENT_LINGUISTIC_NAVIGATION.md), [patrimoine lexical](REPRISE_PATRIMOINE_LEXICAL_2026-12-23.md), répertoire C0 et guide propriétaire de chaque dépôt. Ne pas scanner tous les dépôts ni les bases.

## Checklist de reprise

- Inscrire le but et distinguer une question, une documentation, un diagnostic, une modification de code, une qualification ou une activation.
- Vérifier les sources réelles et le snapshot/commit, fichier de profil et rapport exact. Les bases W: et anciens dumps ne sont pas interchangeables.
- Respecter les scopes; ne toucher qu'aux chemins autorisés. Un drift de contrat doit être qualifié explicitement. Le présent pack DOC33 modifie uniquement des documents de SenTient; les anciennes gardes de fichiers peuvent nécessiter une revue de ces différences lors d'une prochaine installation.
- Lire les contrats du propriétaire avant d'ajouter un champ ou une route. Pas de nouveau dictionnaire, pas de nouvelle politique d'identité ou de canon, pas d'index imposé.
- Distinguer candidat/observé/sélectionné/admis, preuve de surface/provenance/entailment, profil candidat/activation, résultats rejoués/réexécutés.
- Garder les ambiguïtés, états non résolus, limites de budget, provenance, spans et négatifs; aucun ranking ou résultat historique n'autorise une identité.
- Respecter la séparation entre document utilisateur, fixture et preuve de vérité. Aucun QID des fixtures injecté en runtime.
- Proposer le plus petit changement adapté, un test positif et négatif; faire confirmer toute écriture sur autre propriétaire, activation, publication, Git ou données privées.
- Remettre un rapport avec fichiers changés, hypothèses, tests exécutés/non exécutés et preuves. Ne pas annoncer un succès terrain à partir d'un test isolé.

## Modèle de note de transfert

`Objectif | périmètre | commit/snapshot | contrat/profil | sources et SHA | observations | limites | PASS/FAIL/NOT RUN | fichiers modifiés | prochaine action conditionnelle | autorisations`

Une nouvelle IA peut arriver avec seulement ces fichiers et le dernier rapport. Le dialogue historique est une aide facultative, pas une source nécessaire pour reconstruire les contrats. Ne pas déduire l'état de tous les dépôts de ce seul snapshot.
