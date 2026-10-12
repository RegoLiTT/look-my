# Passation IA — 12 octobre 2026, v0.1

## Décisions validées
Lucas demande une application web locale Windows/Linux dans RegoLiTT/look-my. Usage personnel/consenti, gratuit + sources payantes optionnelles, email prioritaire, extensions progressives. Pas de SaaS ni facturation Look My.

## Réalisé
Python standard ; UI française responsive ; XposedOrNot breach-analytics et HIBP breachedAccount ; métadonnées, gravité expliquée, conseils, export JSON sans email saisi. Échecs réseau/auth/quota explicites. Protections loopback, Host/Origin, jeton de session, CSP, no-store, absence de logs, requêtes bornées et redirections API refusées. README, licence MIT, tests unitaires/HTTP.

## Validation et limites
Tests sous Linux avec API simulées ; aucune recherche d’email réel ni clé payante utilisée. Windows conçu avec chemins et bibliothèques portables, mais non exécuté sur Windows. Pas de test visuel navigateur dans la livraison initiale.
Pas de déduplication : comptage par source explicite. Pas de téléphone/pseudo/nom/domaine/historique/surveillance.
Dépôt privé lors de l’inspection : vérifier sa visibilité avant de promettre l’accès public.

## Prochaine reprise
1. Tester le parcours réel Windows/Linux avec email consenti et accès API approprié.
2. Maintenir des fixtures si les schémas changent.
3. Améliorer traduction et taxonomie de gravité.
4. Étudier une troisième source et téléphone/pseudo avec contrat documenté.
