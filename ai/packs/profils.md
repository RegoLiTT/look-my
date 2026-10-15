# Look My — Profils : préférences et premier lancement

FICHIER DE CONTEXTE GÉNÉRÉ. À donner à une IA sans accès au dépôt. Les sources officielles restent les fichiers indiqués ci-dessous.

## Mission et périmètre
Modifier les profils, les préférences et leur conservation facultative. Garder la clé en mémoire seulement.

Ne lis pas tout le dépôt par défaut. Travaille uniquement sur le périmètre fourni. Si une dépendance manque, demande le fichier ou le pack concerné et explique pourquoi. N’invente pas son contenu.

La couche HTTP est décrite dans les contrats ; si les routes changent, demander securite. Pour le rendu visuel, demander design.

## Livrable attendu
Rends un patch ou les fichiers complets modifiés avec leurs chemins exacts, les vérifications effectuées et les limites. Ne renvoie pas une simple modification de ce pack : il est régénéré depuis le code. L’utilisateur doit intégrer le patch aux sources puis relancer scripts/ai_packs.py.

## Vérifications
python -m unittest discover -s tests -p 'test_settings.py' -v. Vérifier le redémarrage avec et sans mémorisation, puis l’effacement.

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


### `web/index.html`
SHA-256 : `6ec37ab18c8e312fdf1e1491aea46e31c70d96e0614c47588d8e6e6022bdccd3`

````html
<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Look My · Vérifier mes données</title><link rel="stylesheet" href="/style.css"><script src="/app.js" defer></script><script src="/setup.js" defer></script></head>
<body><main><header><div class="brand-group"><a href="/" class="brand" aria-label="Look My, accueil">look my</a><span class="pill">LOCAL · v0.2</span></div>
<div class="toolbar header-actions"><button id="configure" class="secondary">Configurer / mes profils</button><button id="forget" class="secondary">Effacer mes préférences</button></div></header>
<section id="wizard" class="panel" hidden aria-labelledby="wizard-title">
<p class="eyebrow" id="step-label">BIENVENUE · ÉTAPE 1 SUR 3</p><h2 id="wizard-title" tabindex="-1">Préparons votre première vérification</h2>
<form id="setup-form">
<div data-step="0"><h3>Pour qui utilisez-vous Look My ?</h3>
<label class="choice"><input type="radio" name="mode" value="single" checked>Pour moi / une personne</label>
<label class="choice"><input type="radio" name="mode" value="multiple">Pour plusieurs personnes consentantes</label>
<p>Les profils appartiennent à cette session locale. Ce ne sont pas des comptes séparés avec mot de passe. Vérifiez une personne à la fois.</p></div>
<div data-step="1" hidden><h3>Quelles informations vérifier ?</h3><label class="choice"><input type="checkbox" checked disabled>Email — disponible</label><label class="choice"><input type="checkbox" disabled>Téléphone — bientôt, aucune recherche actuellement</label><label class="choice"><input type="checkbox" disabled>Pseudo — bientôt</label><p>Un prénom seul ne permet pas une correspondance fiable.</p><div id="profile-rows"></div><button type="button" id="add-profile" class="secondary">+ Ajouter une personne</button>
<label class="choice"><input id="remember" type="checkbox">Mémoriser les noms et emails sur cet ordinateur pour les prochains lancements.</label><p class="notice">Option facultative : profils enregistrés dans un fichier local non chiffré, accessible à votre compte système. Sans cette option, ils restent uniquement en mémoire et le guide réapparaît au prochain lancement.</p></div>
<div data-step="2" hidden><h3>Choisissez vos sources</h3><label class="choice"><input id="setup-xon" type="checkbox" checked>XposedOrNot — gratuit, prêt à utiliser</label><label class="choice"><input id="setup-hibp" type="checkbox">Have I Been Pwned — abonnement facultatif</label>
<div id="key-section" hidden><ol><li><a href="https://haveibeenpwned.com/API/Key" target="_blank" rel="noreferrer">Ouvrir le site officiel et obtenir ma clé ↗</a></li><li>Choisissez l’abonnement chez le fournisseur.</li><li>Revenez ici et collez votre clé.</li></ol><label for="api-key">Clé API HIBP</label><input id="api-key" type="password" autocomplete="off" maxlength="32" spellcheck="false"><p id="key-state"></p><p>La clé reste en mémoire jusqu’à l’arrêt de Look My. Elle n’est jamais enregistrée dans les préférences. Vous devrez la ressaisir au prochain lancement.</p></div><p>Votre email est transmis uniquement aux sources cochées lors d’une recherche. Aucun paiement n’est demandé par Look My.</p></div>
<p id="setup-error" class="error" role="alert"></p><div class="toolbar"><button type="button" id="prev" class="secondary">Retour</button><button type="button" id="next">Continuer →</button><button type="submit" id="finish" hidden>Terminer la configuration</button><button type="button" id="cancel-setup" class="secondary" hidden>Annuler</button></div></form></section>
<div id="workspace" hidden><section class="intro"><p class="eyebrow">REPRENEZ LE CONTRÔLE DE VOS DONNÉES</p><h1>Vos données ont-elles été exposées ?</h1><p>Consultez les fuites connues et identifiez les actions à entreprendre.</p></section>
<div class="layout"><section class="panel search-panel"><div class="panel-heading"><span class="heading-icon" aria-hidden="true">↗</span><div><h2>Vérifier une adresse email</h2><p>Consultez les fuites connues via les sources ci-dessous.</p></div></div><form id="check"><label for="profile-select">Profil actif</label><select id="profile-select"></select><label for="email">Adresse à vérifier</label><input id="email" type="email" maxlength="254" placeholder="vous@exemple.fr" required autocomplete="off" spellcheck="false">
<fieldset><legend>Sources à consulter</legend><label class="choice"><input type="checkbox" id="xon" checked> <span><strong>XposedOrNot</strong><small>Gratuit · sans clé API</small></span></label><label class="choice"><input type="checkbox" id="hibp"> <span><strong>Have I Been Pwned</strong><small>Option payante · votre clé API requise</small></span></label></fieldset>
<p class="notice">Votre email est transmis aux sources cochées. L’application ne conserve aucun historique et ne transmet pas vos recherches à GitHub.</p>
<label class="choice consent"><input id="consent" type="checkbox" required><span>Je vérifie mes données ou celles d’une personne ayant donné son accord.</span></label><button id="submit">Vérifier mon exposition →</button></form></section>
<aside class="panel explanation-panel"><div class="panel-heading"><span class="heading-icon" aria-hidden="true">i</span><div><h2>Comprendre le résultat</h2><p>Quelques repères pour interpréter votre vérification.</p></div></div>
<div class="explanation match"><span class="status-icon" aria-hidden="true">!</span><div><h3>Une correspondance</h3><p>La source associe cet email à une fuite. Cela ne prouve pas un accès actuel au compte.</p></div></div>
<div class="explanation no-match"><span class="status-icon" aria-hidden="true">✓</span><div><h3>Aucun résultat</h3><p>Ne garantit pas l’absence de fuite. Certaines fuites peuvent ne pas être référencées.</p></div></div>
<div class="explanation incomplete"><span class="status-icon" aria-hidden="true">i</span><div><h3>Une source en erreur</h3><p>La vérification est incomplète : la source n’a pas pu être interrogée correctement.</p></div></div><hr><h3>Et le téléphone ou le pseudo ?</h3><p>Prévus après validation d’une source fiable. Un prénom seul ne permet pas une identification sûre.</p><details><summary>Activer l’option payante</summary><p>Cliquez sur « Configurer / mes profils ». Le guide propose le lien officiel et un champ de saisie de votre clé.</p></details></aside></div>
<section id="results" aria-live="polite" aria-busy="false" hidden><div class="result-head"><h2 id="summary"></h2><button id="export" class="secondary" hidden>Exporter JSON</button></div><p id="meta"></p><div id="sources"></div><div id="cards"></div><section class="panel" id="advice" hidden><h2>Vos prochaines actions</h2><ul><li>Remplacez les mots de passe exposés ou réutilisés par des mots de passe uniques.</li><li>Activez l’authentification multifacteur ; vérifiez les sessions et connexions récentes.</li><li>Méfiez-vous des messages ciblés utilisant vos informations personnelles.</li><li>Si des données bancaires sont concernées, contactez votre banque.</li></ul></section></section>
</div><footer><p class="footer-note">Aucun historique conservé · Votre email est transmis uniquement aux sources choisies.</p>Look My est gratuit. Les fournisseurs fixent leurs abonnements et quotas.<br>Sources : <a href="https://xposedornot.com" target="_blank" rel="noreferrer">XposedOrNot</a> · <a href="https://haveibeenpwned.com" target="_blank" rel="noreferrer">Have I Been Pwned</a>. Les résultats restent propres à chaque source.</footer></main></body></html>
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
