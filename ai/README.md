# Quel fichier donner à mon IA ?

**Un besoin = un fichier.** Les fichiers ci-dessous contiennent les consignes ET le code pertinent. Téléchargez le fichier `.md` puis joignez-le à votre conversation IA.

| Je veux… | Fichier à donner | Fichier principal du programme |
|---|---|---|
| Changer les couleurs, le style, la mise en page | [design.md](packs/design.md) | `web/style.css` |
| Modifier le guide, les boutons, le parcours | [interface.md](packs/interface.md) | `web/setup.js`, `web/app.js` |
| Travailler la sécurité | [securite.md](packs/securite.md) | `security.py` |
| Ajouter une source ou améliorer la gravité | [sources.md](packs/sources.md) | `sources/`, `scoring.py` |
| Modifier les profils et leur mémorisation | [profils.md](packs/profils.md) | `settings.py` |
| Modifier les ZIP ou le lancement | [installation.md](packs/installation.md) | `scripts/`, workflow GitHub |

## Exemple
Joignez `design.md`, puis dites :

> Améliore le design de Look My pour le rendre plus clair et lisible. Le fichier joint contient ton périmètre et le code. Rends les fichiers modifiés avec leurs chemins. Ne modifie pas les identifiants ni le comportement des formulaires. Si une dépendance manque, demande-la.

## Après la réponse de l’IA
1. Appliquez ses changements aux **vrais fichiers du programme**, pas au pack.
2. Vérifiez son travail et les tests indiqués.
3. Régénérez les packs : `python scripts/ai_packs.py` (ou `python3` / `py -3`).
4. Commitez code et packs ensemble. GitHub vérifie leur synchronisation.

Les packs portent les empreintes des sources : reprenez la version actuelle avant chaque nouvelle tâche. Ils ne contiennent ni vos profils ni votre clé API. Un pack est du contexte, pas une application exécutable autonome.

Si l’IA a déjà accès au dépôt, donnez-lui cette page et le domaine souhaité : elle peut utiliser `manifest.json` pour ouvrir uniquement les sources concernées. Elle n’a pas besoin de lire à la fois le pack et ses fichiers d’origine.

**La sécurité traverse plusieurs modules.** Son pack est donc plus large que le design, et un audit complet peut demander aussi sources et installation. Cette organisation réduit la lecture initiale ; elle ne garantit pas que toute modification restera dans un seul fichier.
