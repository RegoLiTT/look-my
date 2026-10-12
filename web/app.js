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
