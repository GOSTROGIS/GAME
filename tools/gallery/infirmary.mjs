import {processionCast,saintBeasts} from './procession.mjs';
import { INFIRMARY_CAST as cast, INFIRMARY_FACTION as order, INFIRMARY_STORY as story } from '../../packages/content/src/last-infirmary.data.js';
export {cast as wardCast,order,story};
export function wardConnections(actor,allCast,{link,e,para}){
  const ties=[];
  if(actor.trustedId)ties.push([actor.trustedId,actor.tie]);
  for(const member of cast)if(member.trustedId===actor.id)ties.push([member.id,member.reverseTie]);
  return ties.map(([id,scene])=>{
    const other=allCast.find(person=>person.id===id);
    if(!other)throw Error('Unknown connection '+id);
    return '<h3><a href="'+link('characters/cast/'+id+'/')+'">'+e(other.name)+'</a></h3>'+para(scene);
  }).join('');
}
export async function publishOrder({file,shell,image,link,e,para,detail,section,picture}){
  const art=await image('site/infirmary/ward.webp',true);
  const members=[...cast,...processionCast].filter(c=>c.factionId===order.id);
  const panel='<div class="feature">'+picture(art,'Three saints keeping watch over an empty hospice bed')+'<div><span class="eyebrow">Saintly demons</span><h2><a href="'+link('factions/order_of_the_last_bed/')+'">'+e(order.name)+'</a></h2>'+para(order.ethos)+'</div></div>';
  const people=await Promise.all(members.map(async c=>'<a class="card" href="'+link('characters/cast/'+c.id+'/')+'">'+picture(await image('site/infirmary/'+(c.emblem?'procession/':'')+c.id+'.webp',true),c.name)+'<div class="card-body"><h3>'+e(c.name)+'</h3>'+para(c.role)+'</div></a>'));
  const wards=await Promise.all(['Procession','Bedside','Ablution','Reliquary'].map(async office=>{
    const animals=await Promise.all(saintBeasts.filter(b=>b.office===office).map(async b=>{
      const portrait=await image('site/infirmary/procession/'+b.id+'.webp',true);
      const keeper=members.find(m=>m.id===b.keeper);
      return '<a class="card" href="'+link('bestiary/forms/'+b.id+'/')+'">'+picture(portrait,b.name)+'<div class="card-body"><h3>'+e(b.name)+'</h3><p>Keeper · '+e(keeper.name)+'</p></div></a>';
    }));
    return '<h3>'+e(office)+'</h3><div class="grid">'+animals.join('')+'</div>';
  }));
  await file('factions/order_of_the_last_bed/index.html',shell(order.name,'<section class="hero" style="--hero:url(\''+art+'\')"><div class="shell"><span class="eyebrow">Saintly demons</span><h1>'+e(order.name)+'</h1>'+para(order.ethos)+'<p><a href="'+link('factions/order_of_the_last_bed/register/')+'">Read the full register →</a></p></div></section>'+section('The travelling hospice',picture(art,'Vesper Cant flanked by the basin bearer and the cradle warden',false)+para(order.publicGoal)+detail('The last discharge',para(order.hiddenConflict)))+section('Keepers of the ward','<div class="grid">'+people.join('')+'</div>')+section('Saint beasts of the ward',wards.join(''))+section(story.title,para(story.opening)+'<p><a href="'+link('storyboard/#last-infirmary')+'">Read the storyboard →</a></p>'),'Factions'));
  return panel;
}
