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
