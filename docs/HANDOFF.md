# Passation IA — 12 octobre 2026, v0.2

## Demande et décisions
Guide au premier lancement ; un ou plusieurs profils consentants ; email actuellement pris en charge ; API saisie dans l’interface avec lien de création ; ZIP portables Windows/Linux incluant Python.

## Nouveautés
settings.py : préférences atomiques dans le répertoire du compte système. Profils persistés uniquement sur choix explicite ; sinon guide au prochain processus. Clé en mémoire, jamais dans JSON/rapport/réponse API. Variable HIBP_API_KEY compatible.
web/setup.js : guide trois étapes, profils, source gratuite ou HIBP avec lien. Profils = sélection locale, pas comptes isolés. Recherches unitaires, pas de recherche de masse.
API /api/settings et /api/reset protégées par le jeton et Host/Origin.
scripts/package.py et smoke.py : création des ZIP et test du binaire construit.
.github/workflows/release.yml : tests Windows/Linux, PyInstaller, test de démarrage, archives, checksums, publication Release uniquement si les deux plateformes réussissent. Droits contents:write uniquement pour publication.

## Validation
19 tests locaux Linux avec fournisseurs simulés. Vérification syntaxique des JS. Aucun email réel/API payante utilisé. Vérifier les runs GitHub pour le statut réel des binaires avant toute annonce. Pas de validation manuelle du navigateur/Windows dans l’environnement local de développement.

## Invariants et suite
Aucune clé sur disque. Respecter les préférences de mémorisation. Ne pas activer téléphone/pseudo sans source réelle documentée. Clé testée réellement au premier appel seulement. Interface multi-profils sans authentification ; pas un SaaS. Linux x64 glibc 2.35+, Windows x64, binaires non signés. Pas de garantie de toutes distributions.
Pour poursuivre : tester le parcours graphique sur les OS cibles, couverture d’erreurs supplémentaires, traduction des catégories, extension contrôlée des sources.
