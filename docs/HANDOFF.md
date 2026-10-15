# Passation IA — 12 octobre 2026, architecture modulaire

## Demande actuelle
Lucas veut donner à une IA uniquement le fichier nécessaire à son domaine de travail, par exemple design ou sécurité. Entrée courte : ai/README.md. Packs autonomes dans ai/packs/, générés depuis les sources (instructions + contrats + code + empreintes). IA avec accès dépôt : lire seulement les fichiers du manifeste, pas les copies des packs.

## Carte du code
| Domaine | Source |
|---|---|
| Démarrage, arguments, navigateur | app.py |
| Routes HTTP et ressources | server.py |
| Host/Origin, session, CSP, limites, cadence | security.py |
| Validation des recherches | validation.py |
| Préférences et clé en mémoire | settings.py |
| Appels HTTPS, erreurs, limites | transport.py, errors.py |
| Orchestration des sources | providers.py |
| Adaptateurs individuels | sources/xon.py, sources/hibp.py |
| Métadonnées et gravité | scoring.py |
| Apparence et structure | web/style.css, web/index.html |
| Recherche / guide | web/app.js, web/setup.js |
| Distribution | scripts/package.py, scripts/smoke.py, .github/workflows/release.yml |
| Contextes IA | ai/manifest.json, ai/CONTRATS.md, scripts/ai_packs.py |

## Changements techniques
Extraction sans modification des contrats HTTP. Suppression de l’import circulaire settings → app au profit de validation. Les protections HTTP et la cadence sont appelées par server.py depuis security.py. Tests séparés en test_security, test_server, test_sources, test_settings. Ancien test_app supprimé.
Les packs sont des copies générées, pas les fichiers à modifier. Après chaque changement : python scripts/ai_packs.py. CI vérifie --check. .gitattributes impose LF pour des empreintes stables Windows/Linux.

## Validation
19 tests de non-régression conservés et répartis par domaine. Tests locaux avec fournisseurs simulés. La précédente release v0.2.1 a réussi tests et démarrage de binaires Windows/Linux. Pour ce refactoring, consulter le run GitHub associé au commit avant d’annoncer la nouvelle validation multiplateforme. Pas d’essai graphique navigateur ou d’API réelle dans cet environnement.

## Fonctionnalités conservées
Guide initial, un/multiples profils locaux consentants, recherche email gratuite XON / HIBP optionnelle avec clé saisie dans l’interface, métadonnées et JSON. Profils persistés sur choix explicite ; clé uniquement en mémoire. Téléphone/pseudo non disponibles. ZIP x64 Windows/Linux construits par Actions après tests. Linux glibc 2.35+. Pas de comptes utilisateurs isolés, pas de SaaS.

## Suite
Tests graphiques, traduction des catégories, meilleure classification, extensions documentées. Un audit sécurité complet peut nécessiter sources et distribution : ne pas promettre que security.py représente toute la sécurité.


## 15 octobre 2026 — intégration hub 0.1
Ajout du contrat hub-tool.json, des arguments --hub-origin et --hub-parent-pipe, de /api/health et des feuilles de style intégrées. La CSP autorise uniquement l’origine locale validée du hub en mode intégré ; sans cet argument, frame-ancestors reste none et le thème autonome est inchangé. Les jetons et préférences ne sont pas partagés avec le hub. Le processus s’arrête si le parent disparaît (EOF stdin). Les nouveaux tests couvrent origine, CSP et maintien du mode autonome.
