# Look My — Sources : API, résultats et gravité

FICHIER DE CONTEXTE GÉNÉRÉ. À donner à une IA sans accès au dépôt. Les sources officielles restent les fichiers indiqués ci-dessous.

## Mission et périmètre
Ajouter ou corriger un fournisseur, ses métadonnées et la classification de gravité. Vérifier les contrats API officiels avant changement.

Ne lis pas tout le dépôt par défaut. Travaille uniquement sur le périmètre fourni. Si une dépendance manque, demande le fichier ou le pack concerné et explique pourquoi. N’invente pas son contenu.

Un nouveau fournisseur nécessite aussi le choix de source dans validation.py, settings.py et l’interface : demander les packs correspondants. api_key() est fourni par settings.py et ne doit jamais être journalisé.

## Livrable attendu
Rends un patch ou les fichiers complets modifiés avec leurs chemins exacts, les vérifications effectuées et les limites. Ne renvoie pas une simple modification de ce pack : il est régénéré depuis le code. L’utilisateur doit intégrer le patch aux sources puis relancer scripts/ai_packs.py.

## Vérifications
python -m unittest discover -s tests -p 'test_sources.py' -v. Utiliser des réponses simulées, pas d’emails réels ni de clés.

# Contrats minimaux entre modules

Application locale Python 3.10+, HTML/CSS/JS natifs. Aucun framework ou CDN. Windows/Linux. Les appels API ne partent qu’après recherche autorisée.

## Interface
Conserver les `id`, `name`, `data-step` et `data-field` existants : app.js/setup.js s’en servent comme points d’accroche. Garder app.js avant setup.js, scripts externes `defer`. Le formulaire check déclenche la recherche ; setup-form pilote la configuration. Un changement d’identifiant exige une mise à jour du JS associé, donc un périmètre INTERFACE.
Les profils ne sont pas des comptes isolés. Téléphone/pseudo non implémentés. Les données fournisseur sont rendues via textContent, jamais innerHTML.

## HTTP local
GET /api/session → {token}. Les requêtes sensibles passent X-LookMy-Token.
GET /api/settings → {version, completed, mode, profiles:[{name,email}], sources, remember, has_key}.
POST /api/settings ← {mode:'single'|'multiple', profiles, sources:['xon'|'hibp'], remember:boolean, key?:string, clear_key?:boolean} → préférences publiques sans clé.
POST /api/reset ← {} → préférences vierges (ne supprime pas une variable d’environnement externe).
POST /api/check ← {email, sources, consent:true} → {findings, sources, complete, status, checked_at}.
Erreur HTTP → {error:message sans secret}. Sans clé, HIBP échoue explicitement. La configuration ne teste pas l’abonnement.

## Résultats
lookup(email, selected) appelle uniquement les sources choisies. Chaque adaptateur renvoie une liste de métadonnées ou lève ProviderError avec message public. Pas d’erreur transformée en liste vide.
findings : {name,source,data_classes,breach_date,discovered_date,verified,records,domain,severity,reason,confidence,flags?}.
sources : {id,status:'ok'|'error',count? ,message?}. status global : matches, no_match ou inconclusive. complete = toutes les sources sélectionnées ont réussi. Aucun dédoublonnage intersources.
scoring.py normalise les métadonnées et estime la gravité ; transport.py borne les appels HTTPS et refuse les redirections. Les URL fournisseur restent fixes.

## Confidentialité / exécution
Bind 127.0.0.1, Host/Origin contrôlés, jeton aléatoire, CSP restrictive, no-store. Une recherche à la fois, minimum 6 s entre recherches. Clé en mémoire seulement ; profils persistés uniquement sur choix explicite. Ni logs sensibles ni historique. Ne jamais commiter de paramètres utilisateurs.
Les binaires embarquent web/ ; tout déplacement de ressources doit être coordonné avec le packaging et les routes statiques.


## Hub local (contrat loopback-frame-v1)
Mode autonome inchangé. `--hub-origin http://127.0.0.1:<port>` autorise uniquement cette origine comme frame-ancestors et charge web/hub-theme.css puis web/embedded.css. Origin/Host, jeton et restrictions de recherche restent propres à Look My. GET /api/health → {id:'look-my', integration:'loopback-frame-v1'}. Avec --hub-origin, première ligne stdout JSON {event:'ready', port:<port réel>}. --hub-parent-pipe arrête le serveur quand stdin ferme. Aucun CORS ni clé transmise au hub.


## Code ciblé
Les empreintes permettent de détecter un contexte devenu ancien avant application d’un patch. Ne pas exécuter ces blocs en bloc : chaque section est un fichier distinct.


### `providers.py`
SHA-256 : `187971ae807a1b84b4347a2a22139e6fd00d7dacf0bf503999d1abe0d7710e55`

````python
"""Orchestration des sources sélectionnées et résultats partiels."""
from errors import ProviderError
from sources.xon import xon
from sources.hibp import hibp


PROVIDERS = {"xon": xon, "hibp": hibp}


def lookup(email, selected):
    sources, findings = [], []
    for name in selected:
        try:
            rows = PROVIDERS[name](email)
            findings.extend(rows)
            sources.append(dict(id=name, status="ok", count=len(rows)))
        except ProviderError as exc:
            sources.append(dict(id=name, status="error", message=str(exc)))
    complete = all(s["status"] == "ok" for s in sources)
    return dict(findings=findings, sources=sources, complete=complete,
                status="matches" if findings else ("no_match" if complete else "inconclusive"))
````


### `sources/__init__.py`
SHA-256 : `5cce8fb216153e21d46758d1e4960316a803399e88d6ccc1a6002ccb88e16129`

````python
"""Un adaptateur par fournisseur. Aucun appel au chargement du module."""
````


### `sources/xon.py`
SHA-256 : `182fd13bd19026b94988c577aa3e2138c8672302b1a1ccf0283dbb5e42349d99`

````python
"""Adaptateur xon: transforme uniquement les métadonnées de fuite."""
import re
from urllib.parse import quote
from errors import ProviderError
from transport import request_json
from scoring import record


def xon(email):
    data = request_json("https://api.xposedornot.com/v1/breach-analytics?email=" + quote(email, safe=""))
    if data is None:
        return []
    if not isinstance(data, dict) or "ExposedBreaches" not in data:
        raise ProviderError("Format XposedOrNot inattendu.")
    exposed = data["ExposedBreaches"]
    if exposed is None:
        summary = data.get("BreachesSummary")
        if not isinstance(summary, dict) or summary.get("site") != "":
            raise ProviderError("Réponse XposedOrNot incomplète.")
        return []
    if not isinstance(exposed, dict) or not isinstance(exposed.get("breaches_details"), list):
        raise ProviderError("Détails XposedOrNot invalides.")
    results = []
    for item in exposed["breaches_details"]:
        if not isinstance(item, dict) or not isinstance(item.get("xposed_data", ""), str):
            raise ProviderError("Détail XposedOrNot invalide.")
        results.append(record(item.get("breach"), "XposedOrNot", [v.strip() for v in item.get("xposed_data", "").split(";") if v.strip()],
                              date=item.get("xposed_date"), verified=item.get("verified") == "Yes",
                              count=item.get("xposed_records"), domain=item.get("domain")))
    return results
````


### `sources/hibp.py`
SHA-256 : `795eb5089ad1759d855885c099a54050684821df4cac50e95090707edaba7b98`

````python
"""Adaptateur hibp: transforme uniquement les métadonnées de fuite."""
import re
from urllib.parse import quote
from errors import ProviderError
from transport import request_json
from scoring import record


def hibp(email):
    from settings import api_key
    key = api_key().strip()
    if not re.fullmatch(r"[0-9a-fA-F]{32}", key):
        raise ProviderError("Ouvrez Configurer et saisissez votre clé HIBP de 32 caractères hexadécimaux.")
    data = request_json("https://haveibeenpwned.com/api/v3/breachedAccount/" + quote(email, safe="") + "?truncateResponse=false", {"hibp-api-key": key})
    if data is None:
        return []
    if not isinstance(data, list):
        raise ProviderError("Format HIBP inattendu.")
    results = []
    for item in data:
        if not isinstance(item, dict):
            raise ProviderError("Détail HIBP invalide.")
        entry = record(item.get("Name"), "Have I Been Pwned", item.get("DataClasses", []),
                       date=item.get("BreachDate"), added=item.get("AddedDate"),
                       verified=item.get("IsVerified") is True, count=item.get("PwnCount"), domain=item.get("Domain"))
        entry["flags"] = [k for k in ("IsFabricated", "IsSpamList", "IsMalware", "IsStealerLog", "IsSensitive", "IsRetired") if item.get(k) is True]
        if item.get("IsFabricated") is True:
            entry["confidence"] = "Jeu de données signalé comme fabriqué : ne prouve pas une fuite de ce compte"
            entry["verified"] = False
        results.append(entry)
    return results
````


### `scoring.py`
SHA-256 : `ba47f14460101d2a35d5f42ce86d3380f26d3b3f65256bc82577ee8ced36dc94`

````python
"""Métadonnées communes et gravité indicative, sans appel réseau."""
from errors import ProviderError


def severity(classes):
    text = " ".join(classes).lower()
    if any(x in text for x in ("credit card", "bank account", "passport", "social security", "health", "medical")):
        return "Critique", "Données financières, de santé ou d’identité sensibles signalées."
    if "password" in text:
        return "Élevée", "Des mots de passe ou informations associées sont signalés ; leur exploitabilité reste à vérifier."
    if classes:
        return "Modérée", "Données personnelles pouvant faciliter le phishing ou l’usurpation."
    return "Indéterminée", "Informations insuffisantes pour estimer la gravité."


def record(name, source, classes, date=None, added=None, verified=False, count=None, domain=None):
    if not isinstance(name, str) or not name or not isinstance(classes, list) or not all(isinstance(c, str) for c in classes):
        raise ProviderError("Format de réponse inattendu.")
    level, reason = severity(classes)
    return dict(name=name, source=source, data_classes=classes, breach_date=date,
                discovered_date=added, verified=verified, records=count, domain=domain,
                severity=level, reason=reason,
                confidence="Fuite vérifiée par la source" if verified else "Vérification non confirmée par la source")
````


### `transport.py`
SHA-256 : `1201e14c1e899018c8a38c9980848e7083157d322c3f0ee1231f829d281bfa5e`

````python
"""Transport HTTPS des fournisseurs : délais, tailles, redirections, erreurs."""
import json
import socket
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler
from errors import ProviderError


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request_json(url, headers=None):
    req = Request(url, headers={"User-Agent": "LookMy/0.1 (personal breach check)", **(headers or {})})
    try:
        with build_opener(NoRedirect).open(req, timeout=15) as response:
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ProviderError("Réponse trop volumineuse.")
            return json.loads(raw)
    except HTTPError as exc:
        if exc.code == 404:
            return None
        if exc.code == 429:
            raise ProviderError("Quota atteint. Réessayez plus tard selon les limites du fournisseur.") from None
        if exc.code in (401, 403):
            raise ProviderError("Accès refusé : vérifiez la clé, l’abonnement ou les restrictions du fournisseur.") from None
        raise ProviderError(f"Service indisponible (HTTP {exc.code}).") from None
    except (URLError, socket.timeout, TimeoutError, OSError):
        raise ProviderError("Service injoignable ou délai dépassé.") from None
    except (ValueError, UnicodeError):
        raise ProviderError("Réponse du fournisseur illisible.") from None
````


### `errors.py`
SHA-256 : `136476f4be2536b5282f9ab843f4c89bf21d1c4106e58ecac5069959d552e701`

````python
"""Erreur publique fournisseur : message sans identifiants ni secrets."""


class ProviderError(Exception):
    pass
````


### `tests/test_sources.py`
SHA-256 : `ebff845d44f73b6ec60c2d3a57ea8e35d9a3635ddee83d8d375fdc676089c579`

````python
import unittest
from unittest.mock import patch
import providers as p
import scoring

class Providers(unittest.TestCase):
    def test_severity(self):
        for classes, expected in [([], 'Indéterminée'), (['Emails'], 'Modérée'), (['Passwords'], 'Élevée'), (['Credit cards'], 'Critique')]:
            self.assertEqual(scoring.severity(classes)[0], expected)
    @patch('sources.xon.request_json')
    def test_xon_metadata(self, request):
        request.return_value = {'ExposedBreaches': {'breaches_details': [{'breach':'Example', 'xposed_data':'Email addresses;Passwords', 'xposed_date':'2020', 'verified':'Yes'}]}}
        row = p.xon('a@example.com')[0]
        self.assertEqual(row['breach_date'], '2020')
        self.assertTrue(row['verified'])
        self.assertEqual(row['severity'], 'Élevée')
    @patch('sources.xon.request_json')
    def test_empty_and_malformed(self, request):
        request.return_value = {'ExposedBreaches':None, 'BreachesSummary': {'site':''}}
        self.assertEqual(p.xon('a@example.com'), [])
        for value in [{}, {'ExposedBreaches':None}, {'ExposedBreaches':{'breaches_details':'oops'}}]:
            request.return_value = value
            with self.assertRaises(p.ProviderError): p.xon('a@example.com')
    @patch.dict('os.environ', {'HIBP_API_KEY':'a'*32})
    @patch('sources.hibp.request_json')
    def test_hibp(self, request):
        request.return_value = [{'Name':'Example','DataClasses':['Passwords'],'IsVerified':True,'IsFabricated':True}]
        row = p.hibp('a+b@example.com')[0]
        self.assertFalse(row['verified'])
        self.assertIn('%2B', request.call_args.args[0])
        request.return_value = None
        self.assertEqual(p.hibp('a@example.com'), [])
    def test_partial_failure(self):
        def fail(email): raise p.ProviderError('Quota')
        with patch.dict(p.PROVIDERS, {'xon':lambda e: [], 'hibp':fail}):
            result = p.lookup('a@example.com', ['xon','hibp'])
            self.assertEqual(result['status'], 'inconclusive')
            self.assertFalse(result['complete'])
````
