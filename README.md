# Look My

**Vérifiez si votre email apparaît dans des fuites connues, depuis votre navigateur.**
Web local en français · Windows/Linux · Python 3.10+ · aucune dépendance supplémentaire.

> Un résultat absent ne garantit jamais l’absence de fuite. Une erreur de source n’est pas un résultat négatif.

## Télécharger, décompresser, lancer

**[Télécharger la dernière version prête à lancer](https://github.com/RegoLiTT/look-my/releases/latest)**

1. Dans **Assets**, prenez `look-my-windows-x64.zip` ou `look-my-linux-x64.zip`.
2. Décompressez entièrement l’archive. Gardez `_internal` à côté du programme.
3. Windows : double-cliquez sur **LookMy.exe**. Linux : lancez **LookMy** (autorisez son exécution dans les propriétés si nécessaire).
4. Votre navigateur ouvre le guide : **une ou plusieurs personnes → emails → sources gratuites ou clé API**.

Python est inclus dans ces archives. Linux x64 nécessite glibc 2.35+ (Ubuntu 22.04+, distributions compatibles). Windows x64 : construction et test de démarrage sur le runner Windows GitHub ; exécutable non signé. Pas de version ARM/macOS fournie.

Le mode gratuit fonctionne sans clé. Pour HIBP, le guide ouvre le site officiel et propose un champ pour coller la clé. Aucun terminal à configurer.

Si aucune release n’existe encore, consultez [Actions](https://github.com/RegoLiTT/look-my/actions) : les archives sont publiées uniquement après les tests et constructions réussis des deux systèmes.

### Version source (développeurs)
**Code → Download ZIP**, décompressez puis utilisez `Lancer-Windows.cmd` ou `sh Lancer-Linux.sh`. Cette version source nécessite Python 3.10+. Vous pouvez aussi lancer `python3 app.py` / `py -3 app.py`.
Pour arrêter : fermez la console ou utilisez **Ctrl+C**. Fermer uniquement l’onglet n’arrête pas le serveur.

## Gratuit et option payante
Le logiciel reste gratuit. Vous payez éventuellement un abonnement directement au fournisseur.

| Source | Offre | Clé | Fonction |
|---|---|---|---|
| XposedOrNot | Gratuite, personnelle/faible volume | Non | Recherche email et métadonnées |
| Have I Been Pwned | Abonnement fournisseur | Oui | Recherche email et métadonnées |

Une même fuite peut apparaître dans les deux sources. Le total compte des signalements, pas des fuites uniques.

### Configurer les profils et API
Tout se fait dans **Configurer / mes profils** : lien officiel de création de clé, saisie masquée, choix des sources. La clé reste en mémoire jusqu’à l’arrêt de l’application ; ressaisissez-la au prochain lancement. La validité réelle et les droits de l’abonnement sont vérifiés par le fournisseur lors de la première recherche, pas par le guide.

Plusieurs profils permettent de choisir une personne à la fois. Ce ne sont pas des comptes utilisateurs isolés. Le téléphone/pseudo sont affichés comme indisponibles, sans recherche simulée.

**Mémoriser les noms et emails** est facultatif et décoché initialement. Si activé, ils sont stockés non chiffrés dans les préférences de votre compte système : `%LOCALAPPDATA%/look-my/settings.json` sous Windows, `$XDG_CONFIG_HOME/look-my/settings.json` ou `~/.config/look-my/settings.json` sous Linux. Sans cette option, le guide revient au lancement suivant. **Effacer mes préférences** supprime ce fichier et la clé saisie en session.

L’ancienne variable `HIBP_API_KEY` reste compatible pour les utilisateurs avancés ; elle n’est pas effacée par le bouton (retirez-la du terminal si nécessaire).

## Comprendre les résultats
- **Correspondance** : association signalée par le fournisseur, pas preuve d’accès actuel au compte.
- **Date de fuite** : date ou année fournie, sans précision inventée.
- **Ajout à la source** : date d’ajout HIBP, pas forcément la découverte réelle.
- **Volume** : total d’enregistrements de la fuite, pas de la personne.
- **Confiance** : vérification déclarée par la source, pas une certitude calculée.
- **Gravité estimée** : critique pour catégories financières/santé/identité sensibles ; élevée pour mots de passe ; modérée pour autres données ; indéterminée sans catégories. Classification indicative, perfectible, non normalisée.
- Les jeux HIBP fabriqués et listes de spam sont signalés explicitement.

Les catégories restent dans la langue du fournisseur. L’export JSON contient des métadonnées potentiellement sensibles : gardez-le privé. L’adresse recherchée n’y est pas ajoutée.

## Vie privée et limites
- Usage pour soi-même ou avec accord de la personne.
- L’email complet est envoyé via HTTPS **aux sources sélectionnées**. Leurs politiques de journalisation s’appliquent.
- Serveur lié à `127.0.0.1` : usage personnel local, pas hébergement public/multiutilisateur.
- Aucun historique de recherche, télémétrie, CDN ou journal de recherche. Préférences locales et profils facultatifs uniquement.
- Résultats en mémoire jusqu’à fermeture/rechargement ; export sur disque uniquement à votre demande.
- Aucun contenu brut de fuite ou mot de passe divulgué récupéré.
- Une recherche à la fois, intervalle minimum de 6 secondes, erreurs de quota affichées sans contournement ni relance automatique.
- Couverture partielle : HIBP exclut notamment certaines fuites sensibles/retirées de l’API publique.
- Téléphone, pseudo, prénom et domaine **non pris en charge en v0.1**. Un prénom seul est trop ambigu.

## Dépannage
| Problème | Solution |
|---|---|
| Python introuvable | Installer Python, essayer `py -3` sous Windows ou `python3` sous Linux |
| Port occupé | Ajouter `--port 8766` à la commande |
| Navigateur absent | Ouvrir l’adresse affichée ; option `--no-browser` disponible |
| Quota atteint | Attendre le renouvellement du quota fournisseur |
| HIBP refusé | Vérifier clé/abonnement et relancer depuis le terminal configuré |
| Source injoignable | Vérifier Internet/proxy ; résultat indéterminé |

## Donner seulement le bon fichier à une IA

**[Choisir mon fichier de travail IA](ai/README.md)**

| Travail souhaité | Fichier prêt à joindre |
|---|---|
| Design, couleurs, mise en page | [design.md](ai/packs/design.md) |
| Guide et interactions | [interface.md](ai/packs/interface.md) |
| Sécurité | [securite.md](ai/packs/securite.md) |
| API et gravité des fuites | [sources.md](ai/packs/sources.md) |
| Profils et préférences | [profils.md](ai/packs/profils.md) |
| ZIP et installation | [installation.md](ai/packs/installation.md) |

Chaque fichier contient les consignes, les contrats utiles et le code concerné. Pas besoin de joindre tout le projet pour changer le design. Les packs sont générés depuis le code et leur synchronisation est vérifiée sur GitHub.

Pour une IA ayant accès au dépôt : [AGENTS.md](AGENTS.md) indique une lecture ciblée. La [passation](docs/HANDOFF.md) décrit l’architecture complète si nécessaire.

Tests sans email réel ni clé payante :
```bash
python -m unittest discover -s tests -v
python scripts/ai_packs.py
python scripts/ai_packs.py --check
```
Adaptez `python` en `python3` ou `py -3` selon votre système.

## Attribution
Contrats consultés le 12 octobre 2026 :
- XposedOrNot : https://xposedornot.com/api_doc
- Have I Been Pwned, par Troy Hunt : https://haveibeenpwned.com/API/v3
- Données HIBP : attribution selon la documentation API, CC BY 4.0.

Tarifs, disponibilité et conditions peuvent évoluer. Vérifiez les conditions XposedOrNot avant usage commercial/intensif. Code MIT ; données soumises aux conditions de leurs fournisseurs.


## Intégration dans Collection Hub 0.1

Look My reste utilisable seul. Le fichier `hub-tool.json` permet son lancement par le hub dans un processus séparé. Le hub utilise `--port 0 --no-browser --hub-origin http://127.0.0.1:<port> --hub-parent-pipe` et intègre son interface marine & or dans une iframe. Cette option n’ouvre pas l’accès réseau : Look My écoute toujours exclusivement en loopback. Les profils et la clé restent gérés par Look My. Le mode autonome conserve son apparence et ses protections habituelles.
