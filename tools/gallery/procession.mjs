import procession from '../../packages/content/src/saint-procession.json' with {type:'json'};
export const processionCast=procession.saints.map(s=>({...s,factionId:'order_of_the_last_bed',desire:s.story}));
export const saintBeasts=procession.beasts;
export const saintIds=['vesper_cant','sister_sile','orrin_wake',...processionCast.map(s=>s.id)];
if(new Set(saintIds).size!==20 || saintBeasts.length!==20 || new Set(saintBeasts.map(b=>b.id)).size!==20 ||
   saintBeasts.some(b=>!saintIds.includes(b.keeper)) || new Set(saintBeasts.map(b=>b.keeper)).size!==20)throw Error('Invalid Order procession roster');
export const saintBeastLink=(b,link,e)=>'<a href="'+link('bestiary/forms/'+b.id+'/')+'">'+e(b.name)+'</a>';
