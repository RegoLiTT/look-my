# Instructions IA — Look My

## Objectif
Outil de sensibilisation aux fuites pour soi-même/personne consentante. Web local Windows/Linux, débutants, documentation française concise. Gratuit avec API payantes optionnelles.

## Avant modification
Lire README.md, docs/HANDOFF.md et docs/ROADMAP.md. Inspecter les fichiers et Git réels. Vérifier la documentation officielle avant tout changement de contrat API.

## Invariants
- Distinguer erreur, absence de recherche et absence de résultat.
- Ne pas inventer dates, certitude, couverture universelle ou identité depuis un prénom.
- Conserver les sources et annoncer les doublons.
- Pas de téléchargement de bases volées, de secrets ou d’enregistrements personnels bruts.
- Pas de recherche de masse ni contournement de quotas.
- Aucun secret, email réel de test ou rapport privé dans Git.
- Aucun log sensible ni historique. Profils persistés uniquement sur choix explicite ; clé API en mémoire uniquement.
- Préserver loopback, contrôle Host/Origin, jeton de session, CSP et textContent.
- Appeler uniquement les sources sélectionnées.

## Architecture
app.py : HTTP local, validation, session et limitation.
providers.py : transport HTTPS fixe, adaptateurs et gravité.
web/ : HTML/CSS/JS sans compilation.
tests/ : unittest et serveur HTTP local.

## Livraison
Exécuter `python -m unittest discover -s tests -v`.
Actualiser la passation : changements, tests réellement exécutés, limites, prochaines étapes.
Ne jamais annoncer push, test Windows ou API réelle sans preuve.

settings.py : préférences locales opt-in et clé en mémoire. web/setup.js : guide. scripts/ : packaging et test de démarrage. Workflow release : publication après succès Windows/Linux.
