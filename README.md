# Look My

**Vérifiez si votre email apparaît dans des fuites connues, depuis votre navigateur.**
Web local en français · Windows/Linux · Python 3.10+ · aucune dépendance supplémentaire.

> Un résultat absent ne garantit jamais l’absence de fuite. Une erreur de source n’est pas un résultat négatif.

## Démarrer
1. Installez Python 3.10+ depuis https://www.python.org/downloads/ (Windows : cochez « Add Python to PATH »).
2. Sur GitHub : **Code → Download ZIP**, puis décompressez.
3. Ouvrez un terminal dans le dossier du projet.

Windows :
```powershell
py -3 app.py
```
Linux :
```bash
python3 app.py
```
Le navigateur s’ouvre sur **http://127.0.0.1:8765**. Sinon ouvrez cette adresse vous-même.
Entrez votre email, choisissez les sources, confirmez votre autorisation puis lancez la vérification.
Pour arrêter : **Ctrl+C**. Aucun compte Look My nécessaire.

## Gratuit et option payante
Le logiciel reste gratuit. Vous payez éventuellement un abonnement directement au fournisseur.

| Source | Offre | Clé | Fonction |
|---|---|---|---|
| XposedOrNot | Gratuite, personnelle/faible volume | Non | Recherche email et métadonnées |
| Have I Been Pwned | Abonnement fournisseur | Oui | Recherche email et métadonnées |

Une même fuite peut apparaître dans les deux sources. Le total compte des signalements, pas des fuites uniques.

### Activer Have I Been Pwned
Obtenez votre clé sur https://haveibeenpwned.com/API/Key, puis configurez le terminal :

Windows PowerShell :
```powershell
$env:HIBP_API_KEY = Read-Host 'Clé HIBP'
py -3 app.py
```
Linux Bash :
```bash
read -rs -p 'Clé HIBP : ' HIBP_API_KEY
export HIBP_API_KEY
python3 app.py
```
La clé reste dans l’environnement du processus. Aucun fichier `.env` n’est chargé. Ne la commitez jamais. La saisie PowerShell est visible : utilisez un terminal privé.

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
- Aucun historique, base de données, télémétrie, CDN ou journal de recherche créé par Look My.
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

## Reprendre le projet avec une IA
Lire [AGENTS.md](AGENTS.md), [la passation](docs/HANDOFF.md) et [la feuille de route](docs/ROADMAP.md).
Tests sans email réel ni clé payante :
```bash
python -m unittest discover -s tests -v
```
Adaptez `python` en `python3` ou `py -3` selon votre système.

## Attribution
Contrats consultés le 12 octobre 2026 :
- XposedOrNot : https://xposedornot.com/api_doc
- Have I Been Pwned, par Troy Hunt : https://haveibeenpwned.com/API/v3
- Données HIBP : attribution selon la documentation API, CC BY 4.0.

Tarifs, disponibilité et conditions peuvent évoluer. Vérifiez les conditions XposedOrNot avant usage commercial/intensif. Code MIT ; données soumises aux conditions de leurs fournisseurs.
