# Look My — Design : apparence et mise en page

FICHIER DE CONTEXTE GÉNÉRÉ. À donner à une IA sans accès au dépôt. Les sources officielles restent les fichiers indiqués ci-dessous.

## Mission et périmètre
Modifier les couleurs, espacements, typographie, responsive et structure visuelle. Commencer par web/style.css. Ne pas modifier les identifiants DOM ni les contrats de formulaire.

Ne lis pas tout le dépôt par défaut. Travaille uniquement sur le périmètre fourni. Si une dépendance manque, demande le fichier ou le pack concerné et explique pourquoi. N’invente pas son contenu.

Pour modifier clics, navigation ou règles de formulaire, demander le pack interface. Pour changer CSP ou ajouter des ressources externes, demander le pack securite.

## Livrable attendu
Rends un patch ou les fichiers complets modifiés avec leurs chemins exacts, les vérifications effectuées et les limites. Ne renvoie pas une simple modification de ce pack : il est régénéré depuis le code. L’utilisateur doit intégrer le patch aux sources puis relancer scripts/ai_packs.py.

## Vérifications
Lancer l’application puis vérifier guide, recherche, résultats, mobile et navigation clavier. Une validation visuelle est requise pour déclarer le design vérifié.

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


### `web/style.css`
SHA-256 : `32cc9c8e6c1fe8b3e48acef31bb33b41b4c31d147a73e55bb8913c47f7b50afc`

````css
/* Bleu nocturne — local system fonts, no external assets. */
:root {
  color-scheme: dark;
  --bg: #0b1120;
  --panel: #131e32;
  --field: #0d1728;
  --ink: #eef3ff;
  --muted: #b4c2da;
  --accent: #82b5ff;
  --action: #1762e8;
  --line: #304563;
}
* { box-sizing: border-box; }
body { margin: 0; background: radial-gradient(ellipse at 50% 0%, #11213d 0, var(--bg) 60%); color: var(--ink); font: 16px/1.65 system-ui, -apple-system, "Segoe UI", sans-serif; min-height: 100vh; }
main { max-width: 1440px; margin: auto; padding: 36px 40px 0; }
header, .brand-group, .toolbar { display: flex; align-items: center; gap: 16px; }
header { justify-content: space-between; flex-wrap: wrap; }
.brand-group { gap: 18px; }
.brand { color: var(--ink); font-size: 36px; font-weight: 800; letter-spacing: -.065em; line-height: 1.2; text-decoration: none; white-space: nowrap; }
.pill { padding: 4px 11px; border: 1px solid #284c7f; border-radius: 7px; color: #a4caff; background: #142b50; font-size: 11px; font-weight: 750; letter-spacing: .12em; white-space: nowrap; }
.toolbar { flex-wrap: wrap; margin: 24px 0 0; gap: 12px; }
.header-actions { margin: 0; }
.intro { padding: 64px 0 40px; text-align: center; }
.eyebrow { color: var(--accent); font-size: 11px; font-weight: 750; letter-spacing: .15em; }
h1 { font-size: clamp(32px, 3.6vw, 52px); line-height: 1.17; letter-spacing: -.045em; margin: 12px 0 16px; text-wrap: balance; }
.intro > p:last-child { margin: 0; font-size: clamp(16px, 1.6vw, 21px); }
h2 { margin: 0 0 20px; font-size: 23px; line-height: 1.3; letter-spacing: -.03em; }
h3 { font-size: 16px; line-height: 1.5; }
p { color: var(--muted); }
.layout { display: grid; grid-template-columns: 1.15fr 1fr; gap: 24px; align-items: start; }
.layout > *, .panel-heading > div, .explanation > div { min-width: 0; }
.panel, .card { background: var(--panel); border: 1px solid var(--line); border-radius: 16px; padding: 30px; box-shadow: 0 12px 40px #00000012; }
.panel-heading { display: flex; align-items: flex-start; gap: 16px; margin-bottom: 28px; }
.panel-heading h2 { margin: 0 0 5px; }
.panel-heading p { margin: 0; font-size: 14px; }
.heading-icon { display: grid; place-items: center; flex: 0 0 48px; height: 48px; border: 1px solid #29476d; border-radius: 12px; background: #1a2f4d; color: var(--accent); font-size: 26px; font-weight: 650; }
label { display: block; font-size: 14px; font-weight: 550; }
input[type=email], input[type=password], input[type=text], select { display: block; width: 100%; min-width: 0; min-height: 48px; padding: 12px 14px; background: var(--field); color: var(--ink); border: 1px solid #536b8b; border-radius: 9px; font: inherit; margin: 8px 0 20px; }
input::placeholder { color: #99acc8; opacity: 1; }
input:hover, select:hover { border-color: #82a2ce; }
fieldset { border: 0; padding: 0; margin: 0; min-width: 0; }
legend { font-size: 14px; font-weight: 600; margin-bottom: 4px; }
.choice { display: flex; gap: 13px; align-items: flex-start; margin: 12px 0; cursor: pointer; }
#check fieldset .choice { padding: 14px 16px; border: 1px solid var(--line); border-radius: 10px; background: var(--field); }
#check fieldset .choice:has(input:checked) { border-color: #65a5ff; background: #152c4e; }
#check fieldset .choice:hover { border-color: #82a2ce; }
input[type=checkbox], input[type=radio] { width: 19px; height: 19px; accent-color: var(--action); flex-shrink: 0; margin: 3px 0 0; cursor: pointer; }
small { display: block; color: var(--muted); font-size: 13px; font-weight: 400; margin-top: 2px; }
.notice { font-size: 13px; border-left: 2px solid #5986c6; padding: 3px 0 3px 12px; line-height: 1.6; }
.consent { font-size: 14px; font-weight: 400; margin: 22px 0; color: var(--muted); }
button { font: inherit; font-size: 14px; font-weight: 650; border: 1px solid transparent; background: var(--action); color: #fff; padding: 12px 18px; min-height: 46px; border-radius: 9px; cursor: pointer; transition: background-color .15s, border-color .15s; }
button:hover:not(:disabled) { background: #124fc3; }
button:disabled { opacity: .55; cursor: wait; }
button.secondary { background: var(--field); color: var(--ink); border-color: #486285; }
button.secondary:hover:not(:disabled) { background: #1c2f4d; border-color: var(--accent); }
#submit { width: 100%; font-size: 16px; }
.explanation { display: flex; gap: 16px; padding: 20px; margin: 14px 0; border: 1px solid; border-radius: 11px; }
.explanation h3 { margin: 0 0 5px; }
.explanation p { margin: 0; font-size: 14px; }
.match { background: #2b2233; border-color: #704353; }
.no-match { background: #122f39; border-color: #2b6270; }
.incomplete { background: #1a2b45; border-color: #3e6088; }
.status-icon { display: grid; place-items: center; flex: 0 0 34px; height: 34px; border-radius: 50%; font-size: 21px; font-weight: 750; }
.match .status-icon { color: #ffdce0; background: #8d334a; }
.no-match .status-icon { color: #d3fff0; background: #176c61; }
.incomplete .status-icon { color: #e7efff; background: #355c93; }
hr { border: 0; border-top: 1px solid var(--line); margin: 24px 0; }
.explanation-panel > p, details p { font-size: 14px; }
summary { cursor: pointer; color: var(--accent); font-size: 14px; padding: 6px 0; }
a { color: var(--accent); text-underline-offset: 3px; }
code { font-size: 14px; overflow-wrap: anywhere; }
footer { color: var(--muted); font-size: 12px; text-align: center; padding: 30px 0; }
.footer-note { font-size: 13px; margin: 0 0 12px; }
#results { margin-top: 36px; }
.result-head { display: flex; justify-content: space-between; gap: 16px; align-items: center; }
.result-head h2 { margin: 0; }
.card { margin: 16px 0; overflow-wrap: anywhere; }
.card h3 { margin: 0; font-size: 19px; }
.card p { margin: 8px 0; font-size: 14px; }
.badge { display: inline-block; border: 1px solid #5c7ba5; background: #1b3050; border-radius: 6px; padding: 3px 10px; font-size: 13px; margin: 10px 0; }
.error { color: #ffb9bf; }
.source-status { font-size: 14px; }
li { margin: 10px 0; }
#wizard { max-width: 820px; margin: 48px auto 0; }
#wizard > .eyebrow { margin-top: 0; }
#wizard h2 { font-size: 28px; }
#wizard h3 { font-size: 19px; }
#wizard .choice { padding: 12px; border: 1px solid var(--line); border-radius: 9px; background: var(--field); font-weight: 400; }
#wizard .choice:has(input:checked:not(:disabled)) { border-color: #65a5ff; }
.profile-row { padding: 20px; border: 1px solid var(--line); border-radius: 12px; margin: 18px 0; background: #0e192b; }
input:disabled { opacity: .5; cursor: not-allowed; }
:focus-visible { outline: 3px solid #9bc6ff; outline-offset: 4px; }
[hidden] { display: none !important; }
@media (max-width: 1000px) {
  main { padding: 28px 24px 0; }
  .layout { grid-template-columns: 1fr; }
  .intro { padding: 44px 0 32px; }
}
@media (max-width: 600px) {
  main { padding: 22px 16px 0; }
  header { gap: 20px; }
  .brand { font-size: 32px; }
  .header-actions { width: 100%; gap: 8px; }
  .header-actions button { flex: 1 1 140px; padding: 10px; font-size: 12px; }
  .panel, .card { padding: 20px; border-radius: 12px; }
  .intro { padding: 32px 0 26px; text-align: left; }
  .intro .eyebrow { font-size: 10px; }
  h2 { font-size: 21px; }
  .panel-heading { gap: 12px; margin-bottom: 22px; }
  .heading-icon { flex-basis: 38px; height: 38px; font-size: 23px; }
  .explanation { padding: 16px; gap: 12px; }
  .status-icon { flex-basis: 28px; height: 28px; font-size: 18px; }
  .result-head { align-items: flex-start; flex-direction: column; }
  #wizard { margin-top: 28px; }
  #wizard h2 { font-size: 24px; }
  .profile-row { padding: 14px; }
  .toolbar button { flex-grow: 1; }
  footer { text-align: left; }
}
@media (prefers-reduced-motion: reduce) { button { transition: none; } }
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


### `web/hub-theme.css`
SHA-256 : `5423e230d24c0bb9e1e878074e197bcae8f497e1924f56c9b9115d39fb766e4b`

````css
/* Collection theme v1 — shared unchanged with embedded tools. */
:root {
  color-scheme: dark;
  --hub-bg: #0f1624;
  --hub-panel: #172235;
  --hub-field: #0e192a;
  --hub-ink: #eee8da;
  --hub-muted: #aeb5c5;
  --hub-accent: #e1b85a;
  --hub-line: #303c50;
  --hub-glass: linear-gradient(135deg, #2a374ee8, #182338ef);
  --hub-font: Inter, system-ui, -apple-system, 'Segoe UI', sans-serif;
}
````


### `web/embedded.css`
SHA-256 : `4456502cb01280fc83e701381f20235c81695aff86df294c3fc6319cfdba15d8`

````css
/* Applied only when launched with --hub-origin; standalone appearance is unchanged. */
:root { --bg: var(--hub-bg); --panel: var(--hub-panel); --field: var(--hub-field); --ink: var(--hub-ink); --muted: var(--hub-muted); --accent: var(--hub-accent); --action: var(--hub-accent); --line: var(--hub-line); }
body { background: transparent; min-height: auto; font-family: var(--hub-font); font-size: 14px; }
main { max-width: none; padding: 4px 20px 20px; }
header { justify-content: flex-end; padding: 8px 0 18px; }
.brand-group, #workspace > .intro { display: none; }
.header-actions { gap: 8px; }
.header-actions button { min-height: 36px; padding: 8px 11px; font-size: 12px; }
#wizard { margin: 0 auto; max-width: none; }
#wizard h2 { font-size: 23px; }
.panel, .card { padding: 22px; border-radius: 10px; background: #111c2b88; box-shadow: none; }
.layout { grid-template-columns: 1fr; gap: 18px; }
.panel-heading { margin-bottom: 20px; }
.heading-icon { background: #e1b85a12; color: var(--hub-accent); border-color: #e1b85a40; }
input[type=email], input[type=password], input[type=text], select { border-color: #4b566b; min-height: 44px; }
button { color: #172134; }
button:hover:not(:disabled) { background: #f0cc7d; }
button.secondary { color: var(--hub-ink); border-color: #4b566b; }
button.secondary:hover:not(:disabled) { background: #27364b; border-color: var(--hub-accent); }
input[type=checkbox], input[type=radio] { accent-color: var(--hub-accent); }
#check fieldset .choice:has(input:checked), #wizard .choice:has(input:checked:not(:disabled)) { border-color: #b99448; background: #e1b85a0c; }
.profile-row { background: #101b2b; }
.badge { background: #e1b85a12; border-color: #a88b4c; }
.notice { border-left-color: #b99448; }
:focus-visible { outline-color: var(--hub-accent); }
footer { text-align: left; padding: 22px 0 0; }
@media(max-width:600px) { main { padding: 0 12px 16px; } .panel, .card { padding: 16px; } }
````
