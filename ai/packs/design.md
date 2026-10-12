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


## Code ciblé
Les empreintes permettent de détecter un contexte devenu ancien avant application d’un patch. Ne pas exécuter ces blocs en bloc : chaque section est un fichier distinct.


### `web/style.css`
SHA-256 : `28bfeb5557aeae8ecd9f2a741aa68861b98bc61f71b78c5416ad6f9ab0be5676`

````css
:root{
  color-scheme:dark;
  --bg:#0c1220;
  --panel:#151e30;
  --ink:#edf4ff;
  --muted:#aebdd4;
  --accent:#7ce4ca}
*{
  box-sizing:border-box}
body{
  margin:0;
  background:var(--bg);
  color:var(--ink);
  font:17px/1.65 system-ui,sans-serif}
main{
  max-width:1120px;
  margin:auto;
  padding:32px 24px}
header{
  display:flex;
  justify-content:space-between;
  align-items:center}
.brand{
  font-weight:800;
  letter-spacing:.13em;
  text-decoration:none;
  color:var(--ink)}
.pill,.eyebrow{
  font-size:12px;
  letter-spacing:.13em;
  color:var(--accent)}
.pill{
  border:1px solid #385263;
  padding:5px 13px;
  border-radius:30px}
.intro{
  padding:52px 0 26px}
h1{
  font-size:clamp(32px,5vw,55px);
  line-height:1.14;
  letter-spacing:-.035em;
  margin:16px 0}
h2{
  font-size:23px;
  margin:0 0 20px}
h3{
  font-size:18px}
p{
  color:var(--muted)}
.layout{
  display:grid;
  grid-template-columns:1.35fr 1fr;
  gap:24px}
.panel,.card{
  background:var(--panel);
  padding:28px;
  border:1px solid #2c3850;
  border-radius:18px}
label{
  display:block}
input[type=email]{
  width:100%;
  padding:14px;
  background:#0c1423;
  color:var(--ink);
  border:1px solid #506078;
  border-radius:9px;
  font:inherit;
  margin:10px 0 20px}
fieldset{
  border:0;
  padding:0;
  margin:0}
legend{
  margin-bottom:10px}
.choice{
  display:flex;
  gap:12px;
  align-items:flex-start;
  margin:12px 0}
input[type=checkbox]{
  width:19px;
  height:19px;
  accent-color:var(--accent);
  flex-shrink:0;
  margin-top:5px}
small{
  display:block;
  color:var(--muted)}
.notice{
  font-size:14px;
  border-left:3px solid var(--accent);
  padding-left:12px}
.consent{
  font-size:15px;
  margin:20px 0}
button{
  font:inherit;
  font-weight:700;
  border:0;
  background:var(--accent);
  color:#082b29;
  padding:12px 20px;
  border-radius:9px;
  cursor:pointer}
button:disabled{
  opacity:.6;
  cursor:wait}
button.secondary{
  background:#273d54;
  color:var(--ink);
  font-size:14px}
hr{
  border:0;
  border-top:1px solid #34405a;
  margin:24px 0}
summary{
  cursor:pointer;
  color:var(--accent)}
code{
  font-size:14px;
  overflow-wrap:anywhere}
footer{
  font-size:13px;
  color:var(--muted);
  padding:38px 0}
a{
  color:var(--accent)}
#results{
  margin-top:32px}
.result-head{
  display:flex;
  justify-content:space-between;
  gap:12px;
  align-items:center}
.result-head h2{
  margin:0}
.card{
  margin:16px 0}
.card h3{
  margin:0}
.badge{
  display:inline-block;
  border:1px solid #61758f;
  border-radius:20px;
  padding:2px 12px;
  font-size:13px;
  margin:10px 0}
.card p{
  margin:8px 0}
.error{
  color:#ffc4bb}
.source-status{
  font-size:15px}
li{
  margin:10px 0}
:focus-visible{
  outline:3px solid var(--accent);
  outline-offset:4px}
[hidden]{
  display:none!important}
@media(max-width:750px){
  .layout{
  grid-template-columns:1fr}
.panel,.card{
  padding:20px}
.intro{
  padding-top:30px}
.result-head{
  align-items:flex-start;
  flex-direction:column}
}

.toolbar{
  display:flex;
  gap:12px;
  flex-wrap:wrap;
  margin:20px 0}
input[type=password],input[type=text],select{
  display:block;
  width:100%;
  padding:12px;
  background:#0c1423;
  color:var(--ink);
  border:1px solid #506078;
  border-radius:9px;
  font:inherit;
  margin:10px 0 20px}
.profile-row{
  padding:18px;
  border:1px solid #34405a;
  border-radius:12px;
  margin:16px 0}
#wizard{
  margin-top:28px;
  max-width:800px}
input:disabled{
  opacity:.5}
````


### `web/index.html`
SHA-256 : `ff712b4cea0f57c34d2cdcd2fe66a8ff71e9553c15a4feb8dd8ebfd02e27ae23`

````html
<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Look My · Vérifier mes données</title><link rel="stylesheet" href="/style.css"><script src="/app.js" defer></script><script src="/setup.js" defer></script></head>
<body><main><header><a href="/" class="brand">◈ LOOK MY</a><span class="pill">LOCAL · v0.2</span></header>
<div class="toolbar"><button id="configure" class="secondary">Configurer / mes profils</button><button id="forget" class="secondary">Effacer mes préférences</button></div>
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
<div id="workspace" hidden><section class="intro"><p class="eyebrow">REPRENEZ LE CONTRÔLE DE VOS DONNÉES</p><h1>Vos données ont-elles<br>été exposées ?</h1><p>Consultez les fuites connues et identifiez les actions à entreprendre.</p></section>
<div class="layout"><section class="panel"><h2>Vérifier une adresse email</h2><form id="check"><label for="profile-select">Profil actif</label><select id="profile-select"></select><label for="email">Adresse à vérifier</label><input id="email" type="email" maxlength="254" placeholder="vous@exemple.fr" required autocomplete="off" spellcheck="false">
<fieldset><legend>Sources à consulter</legend><label class="choice"><input type="checkbox" id="xon" checked> <span><strong>XposedOrNot</strong><small>Gratuit · sans clé API</small></span></label><label class="choice"><input type="checkbox" id="hibp"> <span><strong>Have I Been Pwned</strong><small>Option payante · votre clé API requise</small></span></label></fieldset>
<p class="notice">Votre email est transmis aux sources cochées. L’application ne conserve aucun historique et ne transmet pas vos recherches à GitHub.</p>
<label class="choice consent"><input id="consent" type="checkbox" required><span>Je vérifie mes données ou celles d’une personne ayant donné son accord.</span></label><button id="submit">Vérifier mon exposition →</button></form></section>
<aside class="panel"><h2>Comprendre le résultat</h2><p><strong>Une correspondance</strong> indique que la source associe cet email à une fuite. Elle ne prouve pas un accès actuel au compte.</p><p><strong>Aucun résultat</strong> ne garantit pas l’absence de fuite.</p><p><strong>Une source en erreur</strong> signifie que la vérification est incomplète.</p><hr><h3>Et le téléphone ou le pseudo ?</h3><p>Prévus après validation d’une source fiable. Un prénom seul ne permet pas une identification sûre.</p><details><summary>Activer l’option payante</summary><p>Cliquez sur « Configurer / mes profils ». Le guide propose le lien officiel et un champ de saisie de votre clé.</p></details></aside></div>
<section id="results" aria-live="polite" aria-busy="false" hidden><div class="result-head"><h2 id="summary"></h2><button id="export" class="secondary" hidden>Exporter JSON</button></div><p id="meta"></p><div id="sources"></div><div id="cards"></div><section class="panel" id="advice" hidden><h2>Vos prochaines actions</h2><ul><li>Remplacez les mots de passe exposés ou réutilisés par des mots de passe uniques.</li><li>Activez l’authentification multifacteur ; vérifiez les sessions et connexions récentes.</li><li>Méfiez-vous des messages ciblés utilisant vos informations personnelles.</li><li>Si des données bancaires sont concernées, contactez votre banque.</li></ul></section></section>
</div><footer>Look My est gratuit. Les fournisseurs fixent leurs abonnements et quotas.<br>Sources : <a href="https://xposedornot.com" target="_blank" rel="noreferrer">XposedOrNot</a> · <a href="https://haveibeenpwned.com" target="_blank" rel="noreferrer">Have I Been Pwned</a>. Les résultats restent propres à chaque source.</footer></main></body></html>
````
