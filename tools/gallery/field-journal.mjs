import {readFile} from 'node:fs/promises';
import {readLeadership} from './leadership.mjs';
import {registers} from './factions.mjs';
import {opponents} from '../../site/fight/encounter.mjs';
import {hasBeastVariants} from '../../site/fight/stats.mjs';
import {beastRegions} from '../../site/fight/beast-variants.mjs';
import {dungeons} from '../../site/fight/expeditions.mjs';

// Local sightings can cross the frontier. These encounters choose a regional
// coat explicitly, leaving the beast's original catalog habitat unchanged.
const sightings={
  'Hearthmere':['rooftile_lurker',1,'When a chimney starts breathing, count the tiles between it and the next roof. One of them will be missing.'],
  'Hearthmere Underways':['mildew_lantern',1,'The orchardists tie green silk to the roots above the path. If the light goes walking, follow the silk.'],
  'Graven March':['cairn_rack',2,'A widow paid the tithe twice. On the way home she recognised her husband’s marker between two antlers.'],
  'The Graven Road':['milepost_mimic',2,'The inn lies nine miles from the gate. Dolly sends soup to a tenth milestone that follows guests home.'],
  'Dunmire':['mudbell_toad',1,'The Sisters hush the boats at dusk. A croak from beneath a bench gives away a whole crossing.'],
  'Gloamharbor':['foghorn_wailer',2,'The pilots answer a distress call with the name of the ship. A false horn repeats it in the captain’s voice.'],
  'Cinderward':['scoria_mauler',3,'The kiln workers leave the last barrow of waste stone at the gate. By dawn the stones have been sorted by taste.'],
  'Hollow Abbey':['organ_pipe_viper',2,'In the margins of the hymnal somebody has marked two notes in blue. The second tells the choir when to step aside.'],
  'Veil Coast Frontier':['kelp_cloak_crane',3,'A fisher found a green cloak on the ice. She had only to touch the hem for the long neck to unfold.'],
  'Salt Waste Frontier':['dune_flask_beetle',2,'A thirsty traveller hears a canteen slosh under the sand. The wells keepers tell him to listen for the six feet.'],
  'Veil Coast':['brackish_mimic',3,'A child recognised the harbour on its back. The little tide was running three hours ahead of the sea.'],
  'Salt Waste':['brine_camel',2,'Look for the white shelves above the saddle. An old caravan buried its entire route in those layers of salt.'],
  'Mirror-Salt Waste':['mirror_beetle',3,'When the beetles pass, each witness sees a different traveller in the shell. All agree on what the traveller was carrying.'],
  'Warden Reed':['bog_lantern_fly',1,'A courier hung a lamp on a reed to mark the turn. By midnight there were thirty lights, all going east.'],
  'Cairnmarket':['cairn_maggot',2,'One stall buys fresh grave lichen by weight. The seller insists you shake it over a bowl first.'],
  'Salt Watch':['whitepan_viper',3,'The watch records one more white line on the pan every morning. At noon the lines begin to cross.'],
  'Ember Gate':['ash_tenant',3,'The porters count the people and then the doors. On the last night of winter a door walked in alone.'],
  'Sluice Chapel':['ferry_pike',2,'A keeper found a copper fare in the lock. Something in the lower pool was still asking for change.'],
  'Pale Measure':['vellum_wolf',4,'The court lost a testimony in the night. By dawn the bailiff could read the whole account on a passing flank.'],
  'Anchor Field':['chainclaw_lobster',3,'A diver pulled twice for air. Something below answered a third time, and the bell went down another fathom.'],
  'Smothered Kiln':['hearthworm',4,'The hearth has lain cold since the procession. In the ashes a broad tiled track leads back to the sickroom.'],
  'White Meridian':['noon_shrike',4,'At noon every shadow leaves its owner for a moment. The bird has learned to hunt in that brief separation.']
};

export async function publishJournal({file,e,cast}){
  const leaders=readLeadership(registers,cast);
  const seen=new Set(),options=[],pages=[];
  for(const {id,label} of beastRegions.slice(1)){
    const [key,tier,story]=sightings[id];
    const animal=opponents[key],houses=registers.filter(h=>h.region===id);
    if(!animal?.key||seen.has(key)||!hasBeastVariants(key)||!houses.length)throw Error('Check sighting in '+id);
    seen.add(key);
    const routes=dungeons.filter(d=>d.floors.some(f=>f.region===id));
    const links=houses.map(h=>{
      const leader=leaders.get(h.id);
      const {id:actor,name}=leader.member;
      const foe=Object.hasOwn(opponents,actor)?actor:actor.replaceAll('_','-');
      const duel=opponents[foe]?`<a class="duel" data-foe="${e(foe)}" href="../courtyard/?duel=${e(foe)}" aria-label="Challenge ${e(name)} in the courtyard ring">Duel →</a>`:'';
      return `<div class="account"><a href="../../factions/${h.id}/register/#leadership"><svg viewBox="0 0 64 72" aria-hidden="true"><path d="${e(h.mark)}"/></svg><span>${e(h.name)}<small>${e(leader.member.name)} · ${e(leader.office)}</small></span></a>${duel}</div>`;
    }).join('');
    options.push(`<option value="${e(id)}">${e(id)}</option>`);
    pages.push(`<article data-place="${e(id)}" hidden>
      <figure><img width="480" height="480" loading="lazy" src="../../models/front/${animal.key.replace('/','-')}.webp" alt="${e(animal.name)} in its original colours">
        <figcaption>${e(animal.name)} · Original study</figcaption></figure>
      <div><small class="eyebrow">FIELD NOTE ${String(pages.length+1).padStart(2,'0')} / ${beastRegions.length-1}</small>
        <h1>${e(id)}</h1><p>${e(story)}</p>
        <small>Tier ${tier} · ${e(label.split(' · ')[1])}</small>
        <div class="paths"><a class="hunt" href="../courtyard/?duel=${key}&amp;tier=${tier}">Face ${e(animal.name)} →</a>
        ${routes.map(d=>`<a data-route="${d.id}" href="../hub/?at=${encodeURIComponent(id)}">${e(d.name)} ↗</a>`).join('')}</div>
        <h2>Local accounts</h2><div class="accounts">${links}</div>
      </div></article>`);
  }
  if(seen.size!==Object.keys(sightings).length)throw Error('Orphaned field note');
  const asset=name=>readFile(new URL('../../site/fight/'+name,import.meta.url),'utf8');
  await file('fight/journal/index.html',`<!doctype html><html lang="en"><head><meta charset="utf-8">
<link rel="icon" type="image/svg+xml" href="../../icon.svg">
    <title>Field journal · The Hollow March</title><meta name="viewport" content="width=device-width,initial-scale=1">
    <style>${await asset('journal.css')}</style></head><body><main>
    <header><a id="back" href="../courtyard/">← The Sill Yard</a><strong>Field journal</strong><span id="tally"></span></header>
    <nav aria-label="Browse regions"><button id="prev" aria-label="Previous region">←</button>
      <select aria-label="Region" id="place">${options.join('')}</select><button id="next" aria-label="Next region">→</button>
      <button id="unseen">Next unvisited</button></nav>
    <div id="ledger"><span id="defeated"></span><button id="rival">Next unbeaten leader</button></div>
    ${pages.join('')}
    <footer id="traveller"></footer>
    </main><script type="module">${await asset('journal.js')}</script></body></html>`);
}
