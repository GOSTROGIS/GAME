import roster from '../../packages/content/src/march-roster.json' with {type:'json'};
import artwork from '../../site/march-roster/art.json' with {type:'json'};

export const after=roster.faction;
export const allMarch=[...roster.people,...roster.enemies,...roster.mutants];
const ids=new Set(allMarch.map(a=>a.id));
if(roster.people.length!==100||roster.enemies.length!==100||roster.mutants.length!==20||ids.size!==220||
   roster.people.some(a=>a.factionId!==null)||roster.mutants.some(a=>a.factionId!==after.id)||
   Object.keys(artwork).some(id=>!ids.has(id)))throw Error('Invalid March roster or art index');
export const marchPeople=roster.people.filter(a=>artwork[a.id]);
export const marchEnemies=roster.enemies.filter(a=>artwork[a.id]);
export const marchMutants=roster.mutants.filter(a=>artwork[a.id]);
export const marchCast=[...marchPeople,...marchMutants].map(a=>({...a,desire:a.story,march:true}));
export const marchArt=id=>'site/march-roster/portraits/'+id+'.webp';
export const marchGroup=a=>a.form&&!a.role?'Generic enemy':a.factionId===after.id?'Plague mutant':'Factionless individual';
export const marchPath=a=>(a.role?'characters/cast/':'bestiary/forms/')+a.id+'/';
export {artwork as marchArtRecords};

export async function publishMarch({e,link,image,file,shell,section,card,tools,para,detail}){
  const rows=[...marchPeople,...marchEnemies,...marchMutants];
  const cards=new Map(await Promise.all(rows.map(async a=>[a.id,card({name:a.name,path:marchPath(a),img:await image(marchArt(a.id),true),sub:(a.role||a.form)+' · '+a.region,group:marchGroup(a),search:[a.name,a.role||a.form,a.region,marchGroup(a)].join(' ')})])));
  const grid=entries=>'<div class="grid">'+entries.map(a=>cards.get(a.id)).join('')+'</div>';
  await file('march/index.html',shell('People and perils of the March','<section class="hero"><div class="shell"><span class="eyebrow">Field guide</span><h1>People and perils of the March</h1><p class="lead">Follow the roads from Hearthmere to the salt frontier. Every entry pairs an illustration with an orbitable model.</p></div></section><div class="shell">'+tools(['Factionless individual','Generic enemy','Plague mutant'])+'</div>'+section('Factionless individuals',grid(marchPeople))+section('Common enemies',grid(marchEnemies))+section(after.name,para(after.ethos)+'<p><a href="'+link('factions/the_afterward/')+'">Visit the washhouse →</a></p>'+grid(marchMutants)),'Characters'));
  const hero=marchMutants.length?await image(marchArt(marchMutants[0].id),true):null;
  await file('factions/the_afterward/index.html',shell(after.name,'<section class="hero"'+(hero?' style="--hero:url(\''+hero+'\')"':'')+'><div class="shell"><span class="eyebrow">Plague mutants</span><h1>'+e(after.name)+'</h1><p class="lead">'+e(after.ethos)+'</p><p><a href="'+link('factions/the_afterward/register/')+'">Read the full register →</a></p></div></section>'+section('The washhouse',para(after.publicGoal)+detail('The evening count',para(after.hiddenConflict)+para(after.story)))+section('Those who answer',grid(marchMutants)),'Factions'));
}
