# Look My — Sécurité : protections locales et données sensibles

FICHIER DE CONTEXTE GÉNÉRÉ. À donner à une IA sans accès au dépôt. Les sources officielles restent les fichiers indiqués ci-dessous.

## Mission et périmètre
Auditer ou modifier les protections locales, les limites réseau et la confidentialité. Lire security.py d’abord. Le pack inclut les points d’intégration pour éviter un audit du seul fichier de politique.

Ne lis pas tout le dépôt par défaut. Travaille uniquement sur le périmètre fourni. Si une dépendance manque, demande le fichier ou le pack concerné et explique pourquoi. N’invente pas son contenu.

Ce pack ne constitue pas un audit exhaustif des sources ou de la chaîne de distribution. Si une vulnérabilité concerne ces zones, demander sources ou installation et préciser l’extension du périmètre.

## Livrable attendu
Rends un patch ou les fichiers complets modifiés avec leurs chemins exacts, les vérifications effectuées et les limites. Ne renvoie pas une simple modification de ce pack : il est régénéré depuis le code. L’utilisateur doit intégrer le patch aux sources puis relancer scripts/ai_packs.py.

## Vérifications
python -m unittest discover -s tests -p 'test_security.py' -v ; python -m unittest discover -s tests -p 'test_server.py' -v ; python -m unittest discover -s tests -p 'test_settings.py' -v. Suite complète avant livraison.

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


### `security.py`
SHA-256 : `990b649be6a127e3dc52a6c56849443c4b852c853dffd692b43851608f7dbed2`

````python
"""Politique locale : origine, session, en-têtes et cadence des recherches."""
import re
import secrets
import threading
import time

TOKEN = secrets.token_urlsafe(32)
CLIENT_TIMEOUT = 10
MAX_REQUEST_BYTES = 16384
RESPONSE_HEADERS = {
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
}


def trusted(headers, port):
    allowed = {f'127.0.0.1:{port}', f'localhost:{port}'}
    if headers.get('Host') not in allowed:
        return False
    origin = headers.get('Origin')
    if origin is not None and origin not in {'http://' + host for host in allowed}:
        return False
    return headers.get('Sec-Fetch-Site') != 'cross-site'


def valid_token(headers):
    return secrets.compare_digest(headers.get('X-LookMy-Token', ''), TOKEN)


class SearchGate:
    def __init__(self):
        self.lock = threading.Lock()
        self.last = 0.0

    def acquire(self):
        """Return a user-facing error or None while holding the lock."""
        if not self.lock.acquire(blocking=False):
            return 'Une recherche est déjà en cours.'
        if time.monotonic() - self.last < 6:
            self.lock.release()
            return 'Attendez 6 secondes entre deux recherches.'
        self.last = time.monotonic()
        return None

    def release(self):
        self.lock.release()


SEARCH_GATE = SearchGate()



def valid_hub_origin(origin):
    """Only a single canonical loopback HTTP origin can frame an embedded tool."""
    if not isinstance(origin, str):
        return False
    match = re.fullmatch(r'http://127\.0\.0\.1:([1-9][0-9]{0,4})', origin)
    return bool(match and int(match.group(1)) <= 65535)


def response_headers(hub_origin=None):
    headers = dict(RESPONSE_HEADERS)
    if hub_origin is not None:
        if not valid_hub_origin(hub_origin):
            raise ValueError('Origine du hub invalide.')
        headers['Content-Security-Policy'] = headers['Content-Security-Policy'].replace(
            "frame-ancestors 'none'", 'frame-ancestors ' + hub_origin)
    return headers
````


### `validation.py`
SHA-256 : `569e1fecd280991cb6c338017f52b3a10d238490d778795107c61097094c7f7d`

````python
"""Validation des recherches, sans dépendance au serveur HTTP."""
import re


def validate(data):
    if not isinstance(data, dict) or data.get("consent") is not True:
        raise ValueError("Confirmez votre autorisation avant de rechercher.")
    email = data.get("email")
    if not isinstance(email, str):
        raise ValueError("Adresse email requise.")
    email = email.strip()
    if len(email) > 254 or not re.fullmatch(r"[^\s@\x00-\x1f\x7f]+@[^\s@\x00-\x1f\x7f]+\.[^\s@\x00-\x1f\x7f]+", email):
        raise ValueError("Adresse email invalide.")
    selected = data.get("sources")
    if not isinstance(selected, list) or not selected or len(selected) > 2 or any(not isinstance(v, str) or v not in ("xon", "hibp") for v in selected) or len(set(selected)) != len(selected):
        raise ValueError("Sélectionnez une ou deux sources valides.")
    return email, selected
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


### `settings.py`
SHA-256 : `cae58907a12d5d97cd4322e3363d81f75481c668ba2b2916b3e41ba7b057fb0f`

````python
"""Non-secret preferences only. API keys stay in process memory."""
import json
import os
from pathlib import Path
import tempfile
import threading

GUARD = threading.RLock()
SESSION_KEY = ''
CURRENT = None

def config_path():
    if os.name == 'nt':
        root = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    else:
        root = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))
    return root / 'look-my' / 'settings.json'

def defaults():
    return dict(version=1, completed=False, mode='single', profiles=[], sources=['xon'], remember=False)

def load():
    global CURRENT
    with GUARD:
        if CURRENT is None:
            try:
                raw = json.loads(config_path().read_text(encoding='utf-8'))
                CURRENT = clean(raw)
            except (OSError, ValueError, TypeError):
                CURRENT = defaults()
        return {**CURRENT, 'profiles':[dict(p) for p in CURRENT['profiles']], 'has_key':bool(SESSION_KEY or os.environ.get('HIBP_API_KEY'))}

def clean(data):
    if not isinstance(data, dict) or data.get('mode') not in ('single','multiple'):
        raise ValueError('Choisissez un ou plusieurs profils.')
    profiles = data.get('profiles')
    if not isinstance(profiles,list) or not 1 <= len(profiles) <= 20:
        raise ValueError('Ajoutez entre 1 et 20 profils.')
    if data['mode'] == 'single' and len(profiles) != 1:
        raise ValueError('Le mode individuel nécessite un seul profil.')
    sources = data.get('sources')
    if not isinstance(sources,list) or not sources or any(not isinstance(s,str) or s not in ('xon','hibp') for s in sources) or len(set(sources)) != len(sources):
        raise ValueError('Choisissez des sources valides.')
    from validation import validate
    result = []
    for profile in profiles:
        if not isinstance(profile,dict): raise ValueError('Profil invalide.')
        name = profile.get('name')
        if not isinstance(name,str) or not name.strip() or len(name) > 60:
            raise ValueError('Nom du profil requis, 60 caractères maximum.')
        email, _ = validate(dict(email=profile.get('email'), sources=sources, consent=True))
        result.append(dict(name=name.strip(),email=email))
    if data.get('remember') not in (True,False): raise ValueError('Préférence de sauvegarde invalide.')
    return dict(version=1, completed=True, mode=data['mode'], profiles=result, sources=sources, remember=data['remember'])

def save(data):
    global CURRENT, SESSION_KEY
    if not isinstance(data,dict): raise ValueError('Configuration invalide.')
    config = clean(data)
    key = data.get('key','')
    if not isinstance(key,str): raise ValueError('Clé invalide.')
    key = key.strip()
    if key:
        import re
        if not re.fullmatch(r'[a-fA-F0-9]{32}',key): raise ValueError('La clé HIBP doit contenir 32 caractères hexadécimaux.')
    with GUARD:
        # Atomic persistence; never write the API key.
        saved = {**config, 'profiles':config['profiles'] if config['remember'] else []}
        path = config_path()
        path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        fd, tmp = tempfile.mkstemp(dir=path.parent,prefix='.settings-')
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as stream:
                json.dump(saved,stream,ensure_ascii=False)
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        CURRENT = config
        if data.get('clear_key') is True: SESSION_KEY = ''
        if key: SESSION_KEY = key
        return load()

def reset():
    global CURRENT, SESSION_KEY
    with GUARD:
        config_path().unlink(missing_ok=True)
        CURRENT = defaults()
        SESSION_KEY = ''
        return load()

def api_key():
    with GUARD:
        return SESSION_KEY or os.environ.get('HIBP_API_KEY','')
````


### `server.py`
SHA-256 : `8f0638bbda808340397330ce842e45dcc867f42d25592371435e9c0259a87c9b`

````python
"""Routes HTTP : relie l’interface aux services, sans règles de sécurité inline."""
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from providers import lookup
from validation import validate
import security
import settings

ROOT = Path(__file__).parent / "web"


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(security.CLIENT_TIMEOUT)

    def log_message(self, *args):
        pass  # Never log emails, keys, request paths or results.

    def reply(self, code, body, mime="application/json; charset=utf-8"):
        raw = json.dumps(body, ensure_ascii=False).encode() if isinstance(body, dict) else body
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(raw)))
        for name, value in security.response_headers(getattr(self.server, 'hub_origin', None)).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(raw)

    def trusted(self):
        return security.trusted(self.headers, self.server.server_port)

    def do_GET(self):
        if not self.trusted():
            return self.reply(403, {"error": "Origine refusée."})
        if self.path == "/api/health":
            return self.reply(200, {"id": "look-my", "integration": "loopback-frame-v1"})
        if self.path == "/api/session":
            return self.reply(200, {"token": security.TOKEN})
        if self.path == "/api/settings":
            if not security.valid_token(self.headers):
                return self.reply(403, {"error": "Session refusée."})
            return self.reply(200, settings.load())
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css"), "/setup.js": ("setup.js", "text/javascript")}
        if getattr(self.server, 'hub_origin', None):
            files['/hub-theme.css'] = ('hub-theme.css', 'text/css')
            files['/embedded.css'] = ('embedded.css', 'text/css')
        if self.path not in files:
            return self.reply(404, {"error": "Introuvable."})
        file, mime = files[self.path]
        raw = (ROOT / file).read_bytes()
        if self.path == '/' and getattr(self.server, 'hub_origin', None):
            raw = raw.replace(b'</head>', b'<link rel="stylesheet" href="/hub-theme.css"><link rel="stylesheet" href="/embedded.css"></head>')
        self.reply(200, raw, mime + "; charset=utf-8")

    def do_POST(self):
        if not self.trusted() or not security.valid_token(self.headers):
            return self.reply(403, {"error": "Session refusée. Rechargez la page."})
        if self.path not in ("/api/check", "/api/settings", "/api/reset"):
            return self.reply(404, {"error": "Introuvable."})
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.reply(415, {"error": "JSON requis."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= security.MAX_REQUEST_BYTES:
                raise ValueError("Requête trop volumineuse ou vide.")
            data = json.loads(self.rfile.read(size))
            if self.path in ("/api/settings", "/api/reset"):
                try:
                    result = settings.reset() if self.path == "/api/reset" else settings.save(data)
                    return self.reply(200, result)
                except ValueError as exc:
                    return self.reply(400, {"error": str(exc)})
                except OSError:
                    return self.reply(500, {"error": "Impossible d’enregistrer les préférences sur cet ordinateur."})
            email, selected = validate(data)
        except (ValueError, UnicodeError):
            return self.reply(400, {"error": "Requête invalide : vérifiez l’email, les sources et le consentement."})
        error = security.SEARCH_GATE.acquire()
        if error:
            return self.reply(429, {"error": error})
        try:
            result = lookup(email, selected)
            result["checked_at"] = datetime.now(timezone.utc).isoformat()
            self.reply(200, result)
        finally:
            security.SEARCH_GATE.release()
````


### `app.py`
SHA-256 : `3db873a45a0060c70857c7d909ccca0aea0b1063716ebc877707ef2d6951321b`

````python
"""Point d’entrée autonome ou intégré au hub, toujours en loopback."""
import argparse
import json
import threading
import webbrowser
from http.server import ThreadingHTTPServer
from server import Handler
import security


def main():
    parser = argparse.ArgumentParser(description="Look My — vérification locale de fuites par email")
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--hub-origin', help='Origine exacte du hub local autorisé à intégrer l’interface')
    parser.add_argument('--hub-parent-pipe', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.hub_origin and not security.valid_hub_origin(args.hub_origin):
        parser.error('Le hub doit utiliser http://127.0.0.1:<port>.')
    if not 0 <= args.port <= 65535:
        parser.error('Port invalide.')
    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    except OSError:
        parser.exit(1, 'Port indisponible. Essayez : python app.py --port 8766\n')
    server.daemon_threads = True
    server.hub_origin = args.hub_origin
    if args.hub_origin:
        print(json.dumps({'event': 'ready', 'port': server.server_port}), flush=True)
    else:
        print(f'Look My : http://127.0.0.1:{server.server_port} — Ctrl+C pour arrêter.', flush=True)
    if not args.no_browser:
        webbrowser.open(f'http://127.0.0.1:{server.server_port}')
    if args.hub_parent_pipe:
        import sys
        def watch_parent():
            sys.stdin.buffer.read(1)
            server.shutdown()
        threading.Thread(target=watch_parent, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
````


### `web/app.js`
SHA-256 : `54abfe7162c2a57474e847899f3bd27e3c6622c2964fd725d5f845e0f5fbc475`

````javascript
'use strict';
const $ = id => document.getElementById(id);
let report = null;
function node(tag, text, cls) { const el = document.createElement(tag); el.textContent = text; if (cls) el.className = cls; return el; }
$('check').addEventListener('submit', async event => {
  event.preventDefault();
  const sources = ['xon','hibp'].filter(id => $(id).checked);
  if (!sources.length) { alert('Sélectionnez au moins une source.'); return; }
  report = null; $('export').hidden = true; $('advice').hidden = true;
  $('cards').replaceChildren(); $('sources').replaceChildren(); $('meta').textContent = '';
  $('results').hidden = false; $('results').setAttribute('aria-busy','true');
  $('summary').textContent = 'Consultation des sources…'; $('submit').disabled = true; ['configure','forget','profile-select'].forEach(id => $(id).disabled=true);
  try {
    const session = await fetch('/api/session', {cache:'no-store'});
    if (!session.ok) throw new Error('Session indisponible. Rechargez la page.');
    const {token} = await session.json();
    const response = await fetch('/api/check', {method:'POST',headers:{'Content-Type':'application/json','X-LookMy-Token':token},body:JSON.stringify({email:$('email').value, sources, consent:$('consent').checked})});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Vérification indisponible.');
    report = data;
    $('summary').textContent = data.status === 'matches' ? `${data.findings.length} signalement(s) par les sources` : data.status === 'no_match' ? 'Aucune correspondance dans les sources consultées' : 'Résultat indéterminé';
    $('meta').textContent = `Consultation : ${new Date(data.checked_at).toLocaleString('fr-FR')} · ${data.complete ? 'Sources sélectionnées consultées.' : 'Vérification incomplète.'} Une même fuite peut apparaître dans plusieurs sources. Aucun résultat ne garantit l’absence de fuite.`;
    for (const s of data.sources) $('sources').append(node('p', `${s.id === 'xon' ? 'XposedOrNot' : 'Have I Been Pwned'} : ${s.status === 'ok' ? `${s.count} signalement(s)` : s.message}`, s.status === 'ok' ? 'source-status' : 'source-status error'));
    for (const item of data.findings) {
      const card = node('article','', 'card');
      card.append(node('h3', item.name), node('span', `Gravité estimée : ${item.severity}`, 'badge'));
      for (const text of [`Source : ${item.source} · ${item.confidence}`, `Date de fuite : ${item.breach_date || 'Non renseignée'} · Ajout à la source : ${item.discovered_date || 'Non renseigné'}`, `Données : ${item.data_classes.join(', ') || 'Non renseignées'}`, `Volume total de la fuite : ${item.records == null ? 'Non renseigné' : item.records} · Domaine : ${item.domain || 'Non renseigné'}`, item.reason, ...(item.flags?.length ? [`Indicateurs de la source : ${item.flags.join(', ')}`] : [])]) card.append(node('p',text));
      $('cards').append(card);
    }
    $('advice').hidden = !data.findings.length;
    $('export').hidden = false;
  } catch (error) { $('summary').textContent = 'Recherche non aboutie'; $('meta').textContent = error.message; }
  finally { $('submit').disabled = false; ['configure','forget','profile-select'].forEach(id => $(id).disabled=false); $('results').setAttribute('aria-busy','false'); }
});
$('export').addEventListener('click', () => {
  if (!report) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
  const a = document.createElement('a'); a.href = url; a.download = 'look-my-rapport.json'; a.click();
  setTimeout(() => URL.revokeObjectURL(url),1000);
});
````


### `web/setup.js`
SHA-256 : `972250d18b0b41e72c96bc71417fefbfed07c0a39e201c14604eb0daeb799f82`

````javascript
'use strict';
let setupState = null;
let setupStep = 0;
let setupToken = '';
const byId = id => document.getElementById(id);
async function settingsRequest(method, path, data) {
  if (!setupToken) {
    const response = await fetch('/api/session');
    if (!response.ok) throw new Error('Session indisponible. Rechargez la page.');
    setupToken = (await response.json()).token;
  }
  const response = await fetch(path, {method,headers:{'Content-Type':'application/json','X-LookMy-Token':setupToken}, ...(data ? {body:JSON.stringify(data)} : {})});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Configuration indisponible.');
  return result;
}
function addProfile(profile = {name:'',email:''}) {
  if (byId('profile-rows').children.length >= 20) return;
  const row = document.createElement('div'); row.className = 'profile-row';
  for (const [field,label,type] of [['name','Nom du profil','text'],['email','Email à vérifier','email']]) {
    const wrapper = document.createElement('label'); wrapper.textContent = label;
    const input = document.createElement('input'); input.type=type; input.dataset.field=field; input.value=profile[field]; input.maxLength=field==='name'?60:254; input.autocomplete='off';
    wrapper.append(input); row.append(wrapper);
  }
  const remove = document.createElement('button'); remove.type='button'; remove.className='secondary'; remove.textContent='Retirer';
  remove.addEventListener('click',()=> { if(byId('profile-rows').children.length>1) row.remove(); }); row.append(remove); byId('profile-rows').append(row);
}
function getProfiles() { return [...byId('profile-rows').children].map(row=>({name:row.querySelector('[data-field=name]').value.trim(),email:row.querySelector('[data-field=email]').value.trim()})); }
function showStep() {
  document.querySelectorAll('[data-step]').forEach(el=>el.hidden=Number(el.dataset.step)!==setupStep);
  byId('prev').hidden=setupStep===0; byId('next').hidden=setupStep===2; byId('finish').hidden=setupStep!==2;
  byId('step-label').textContent=`CONFIGURATION · ÉTAPE ${setupStep+1} SUR 3`;
  byId('add-profile').hidden=document.querySelector('[name=mode]:checked').value==='single';
  byId('wizard-title').focus();
}
function openSetup() {
  byId('workspace').hidden=true; byId('wizard').hidden=false; setupStep=0;
  byId('cancel-setup').hidden=!setupState?.completed;
  document.querySelector(`[name=mode][value=${setupState?.mode || 'single'}]`).checked=true;
  byId('profile-rows').replaceChildren(); (setupState?.profiles.length ? setupState.profiles : [{name:'Moi',email:''}]).forEach(addProfile);
  byId('remember').checked=setupState?.remember || false;
  byId('setup-xon').checked=setupState?.sources.includes('xon') ?? true;
  byId('setup-hibp').checked=setupState?.sources.includes('hibp') ?? false;
  byId('api-key').value=''; byId('key-section').hidden=!byId('setup-hibp').checked;
  byId('key-state').textContent=setupState?.has_key ? 'Une clé est déjà disponible pour cette session. Laissez vide pour la conserver.' : 'Aucune clé disponible pour cette session.';
  byId('setup-error').textContent=''; showStep();
}
function applySettings() {
  byId('profile-select').replaceChildren();
  setupState.profiles.forEach((profile,i)=>{const option=document.createElement('option'); option.value=i; option.textContent=profile.name; byId('profile-select').append(option);});
  byId('email').value=setupState.profiles[0]?.email || '';
  byId('xon').checked=setupState.sources.includes('xon'); byId('hibp').checked=setupState.sources.includes('hibp');
  byId('consent').checked=false; byId('results').hidden=true;
  byId('wizard').hidden=true; byId('workspace').hidden=false;
}
byId('next').addEventListener('click',()=>{
  byId('setup-error').textContent='';
  if (setupStep===0 && document.querySelector('[name=mode]:checked').value==='single' && getProfiles().length>1) {
    byId('setup-error').textContent='Retirez les profils supplémentaires à l’étape suivante, ou choisissez plusieurs personnes.';
  }
  if(setupStep===1) {
    const profiles=getProfiles();
    if(profiles.some(p=>!p.name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(p.email))) {byId('setup-error').textContent='Renseignez un nom et un email valide pour chaque profil.';return;}
    if(document.querySelector('[name=mode]:checked').value==='single' && profiles.length!==1) {byId('setup-error').textContent='Conservez un seul profil ou revenez choisir plusieurs personnes.';return;}
  }
  setupStep=Math.min(2,setupStep+1);showStep();
});
byId('prev').addEventListener('click',()=>{setupStep=Math.max(0,setupStep-1);byId('setup-error').textContent='';showStep();});
byId('add-profile').addEventListener('click',()=>addProfile());
byId('setup-hibp').addEventListener('change',()=>byId('key-section').hidden=!byId('setup-hibp').checked);
byId('setup-form').addEventListener('submit',async event=>{
  event.preventDefault(); if(setupStep!==2) {byId('next').click();return;}
  const sources=['xon','hibp'].filter(id=>byId('setup-'+id).checked);
  if(!sources.length) {byId('setup-error').textContent='Sélectionnez au moins une source.';return;}
  if(sources.includes('hibp') && !byId('api-key').value.trim() && !setupState?.has_key) {byId('setup-error').textContent='Collez votre clé ou décochez HIBP pour commencer gratuitement.';return;}
  byId('finish').disabled=true;
  try {
    setupState=await settingsRequest('POST','/api/settings',{mode:document.querySelector('[name=mode]:checked').value, profiles:getProfiles(),sources,remember:byId('remember').checked,key:byId('api-key').value});
    byId('api-key').value='';applySettings();
  } catch(error) {byId('setup-error').textContent=error.message;} finally {byId('finish').disabled=false;}
});
byId('configure').addEventListener('click',openSetup);
byId('cancel-setup').addEventListener('click',()=>{byId('api-key').value='';applySettings();});
byId('profile-select').addEventListener('change',()=>{byId('email').value=setupState.profiles[Number(byId('profile-select').value)].email;byId('consent').checked=false;byId('results').hidden=true;});
byId('forget').addEventListener('click',async()=>{
  if(!confirm('Effacer les profils et préférences enregistrés et la clé saisie pour cette session ?')) return;
  try {setupState=await settingsRequest('POST','/api/reset',{});byId('email').value='';byId('results').hidden=true;openSetup();} catch(error){alert(error.message);}
});
(async()=>{try {setupState=await settingsRequest('GET','/api/settings'); if(setupState.completed) applySettings(); else openSetup();} catch(error){openSetup();byId('setup-error').textContent=error.message;}})();
````


### `tests/test_security.py`
SHA-256 : `668ec6cc8762b27d3fcc8d2eb3b43332aaddc378c3f4e0a992376dca70ce4248`

````python
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import validation
import transport
import providers as p

class Security(unittest.TestCase):
    def test_transport_errors(self):
        for status in [401,403,429,500,302]:
            with patch('transport.build_opener') as opener:
                opener.return_value.open.side_effect = HTTPError('https://example.com',status,'error',{},None)
                with self.assertRaises(p.ProviderError): transport.request_json('https://example.com')
    def test_validation(self):
        valid = dict(email='a@example.com', sources=['xon'], consent=True)
        self.assertEqual(validation.validate(valid)[0], 'a@example.com')
        for change in [dict(email='bad'),dict(email='a\n@example.com'),dict(consent=False),dict(sources=[]),dict(sources=['fake']),dict(sources=[{}])]:
            with self.assertRaises(ValueError): validation.validate({**valid, **change})
````


### `tests/test_server.py`
SHA-256 : `6fea59f7ca3671c4384639170f8fc1a87d8807055e26ca2d025a800d84bbcc4a`

````python
import json
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
import server
import security
import providers as p

class HTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join()
    def test_assets_and_headers(self):
        for path in ['/', '/app.js', '/style.css', '/api/session']:
            with urlopen(self.url+path) as response:
                self.assertEqual(response.status,200)
                self.assertEqual(response.headers['Cache-Control'],'no-store')
                self.assertIn("frame-ancestors 'none'",response.headers['Content-Security-Policy'])
    def test_host_and_origin(self):
        for headers in [{'Host':'evil.example'}, {'Origin':'https://evil.example'}]:
            with self.assertRaises(HTTPError) as exc: urlopen(Request(self.url,headers=headers))
            self.assertEqual(exc.exception.code,403)
    def test_token_and_consent(self):
        for body, headers, expected in [({}, {},403), ({'consent':False},{'X-LookMy-Token':security.TOKEN,'Content-Type':'application/json'},400)]:
            with self.assertRaises(HTTPError) as exc: urlopen(Request(self.url+'/api/check',data=json.dumps(body).encode(),headers=headers))
            self.assertEqual(exc.exception.code,expected)
    @patch('server.lookup', return_value={'findings':[], 'sources':[{'id':'xon','status':'ok','count':0}], 'complete':True,'status':'no_match'})
    def test_search_and_rate_limit(self, lookup):
        security.SEARCH_GATE.last = 0
        req = Request(self.url+'/api/check', data=json.dumps({'email':'a@example.com','sources':['xon'],'consent':True}).encode(),headers={'Content-Type':'application/json','X-LookMy-Token':security.TOKEN})
        with urlopen(req) as response: self.assertEqual(json.load(response)['status'],'no_match')
        with self.assertRaises(HTTPError) as exc: urlopen(req)
        self.assertEqual(exc.exception.code,429)
        self.assertEqual(lookup.call_count,1)

if __name__ == '__main__': unittest.main()
````


### `tests/test_settings.py`
SHA-256 : `243c80dbdf0d1cafec7e16c4d2a619534387242b1862d4bfb2980dcd24ed88e1`

````python
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import settings

class Settings(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)/'settings.json'
        self.patch = patch('settings.config_path',return_value=self.path)
        self.patch.start(); settings.CURRENT=None; settings.SESSION_KEY=''
    def tearDown(self):
        self.patch.stop(); self.tmp.cleanup(); settings.CURRENT=None; settings.SESSION_KEY=''
    def config(self, **changes):
        return dict(mode='single',profiles=[dict(name='Test',email='test@example.com')],sources=['xon'],remember=False,**changes)
    def test_first_run(self):
        self.assertFalse(settings.load()['completed'])
    def test_key_never_persisted_or_returned(self):
        result=settings.save(self.config(key='a'*32))
        self.assertTrue(result['has_key'])
        self.assertNotIn('key',result)
        self.assertNotIn('a'*32,self.path.read_text())
        self.assertNotIn('test@example.com',self.path.read_text())
    def test_optional_profiles_restore(self):
        config=self.config();config['remember']=True
        settings.save(config);settings.CURRENT=None
        self.assertTrue(settings.load()['completed'])
        self.assertEqual(settings.load()['profiles'][0]['name'],'Test')
    def test_private_profiles_not_restored(self):
        settings.save(self.config());settings.CURRENT=None
        self.assertFalse(settings.load()['completed'])
    def test_multiple_and_reset(self):
        config=self.config();config.update(mode='multiple',remember=True)
        config['profiles'].append(dict(name='Other',email='other@example.com'))
        self.assertEqual(len(settings.save(config)['profiles']),2)
        settings.reset();self.assertFalse(self.path.exists())
    def test_invalid_inputs(self):
        for field,value in [('mode','bad'),('profiles',[]),('sources',[]),('key','bad')]:
            config=self.config();config[field]=value
            with self.assertRaises(ValueError):settings.save(config)
    def test_disable_remember_removes_profiles(self):
        config=self.config();config['remember']=True;settings.save(config)
        config['remember']=False;settings.save(config)
        self.assertEqual(json.loads(self.path.read_text())['profiles'],[])
    def test_broken_config(self):
        self.path.write_text('{bad')
        self.assertFalse(settings.load()['completed'])
````


### `tests/test_integration.py`
SHA-256 : `c8d24e81ccf572ce857bc0da815cfa5a20899cdc52ad25f86b1282a5826ec545`

````python
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
import security
from server import Handler


class HubEmbedding(unittest.TestCase):
    def test_origin_validation_and_default_protection(self):
        for origin in ['http://127.0.0.1:8740', 'http://127.0.0.1:65535']:
            self.assertTrue(security.valid_hub_origin(origin))
        for origin in ['https://evil.example', 'http://127.0.0.1:0', 'http://127.0.0.1:99999', 'http://127.0.0.1:8740/path', "http://127.0.0.1:8740; frame-ancestors *", 'http://localhost:8740']:
            self.assertFalse(security.valid_hub_origin(origin))
            with self.assertRaises(ValueError):
                security.response_headers(origin)
        self.assertIn("frame-ancestors 'none'", security.response_headers()['Content-Security-Policy'])
        self.assertIn('frame-ancestors http://127.0.0.1:8740', security.response_headers('http://127.0.0.1:8740')['Content-Security-Policy'])
        self.assertIn("frame-ancestors 'none'", security.RESPONSE_HEADERS['Content-Security-Policy'])

    def test_standalone_does_not_apply_embedding_theme(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        url = 'http://127.0.0.1:' + str(server.server_port)
        try:
            with urlopen(url) as response:
                self.assertNotIn(b'/embedded.css', response.read())
                self.assertIn("frame-ancestors 'none'", response.headers['Content-Security-Policy'])
            with self.assertRaises(HTTPError) as error:
                urlopen(url + '/embedded.css')
            self.assertEqual(error.exception.code, 404)
        finally:
            server.shutdown(); server.server_close(); thread.join()
````
