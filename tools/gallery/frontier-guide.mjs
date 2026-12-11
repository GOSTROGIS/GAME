import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import frontierFamilies from '../../packages/content/src/frontier-bestiary.json' with { type: 'json' };

export { frontierFamilies };

export async function buildFrontierGuide(context) {
  const {root,quests,foundingFamilies,foundingForms,catalog,e,link,image,file,shell,profile,facts,card,detail,actorComparison,modelLink} = context;
  const sources = JSON.parse(await readFile(resolve(root,'assets/bestiary/frontier-art.json'),'utf8'));
  const familyIds = new Set(foundingFamilies.map(f=>f.id));
  const formIds = new Set(foundingForms.map(f=>f.id));
  const artDigests = new Set();
  const questNotes = new Map();
  const models = [];
  const familyCards = [];
  const creatureCards = [];
  let formCount = 0;
  const safeId = /^[a-z][a-z0-9_]*$/;
  for (const family of frontierFamilies) {
    if (!safeId.test(family.id) || familyIds.has(family.id) || family.forms.length<2) throw Error('Invalid frontier family '+family.id);
    familyIds.add(family.id);
    const quest = quests.find(q=>q.id===family.questId);
    if (!quest) throw Error('Unknown quest for '+family.id);
    const familyPath = 'bestiary/families/'+family.id+'/';
    const linkToFamily = '<a href="'+link(familyPath)+'">'+e(family.name)+'</a>';
    const story = '<p>'+e(family.story)+'</p>';
    const note = '<p>'+linkToFamily+' · '+e(family.region)+'</p>'+story;
    questNotes.set(quest.id,(questNotes.get(quest.id)||'')+note);
    const questLink = '<a href="'+link('storyboard/#'+quest.id)+'">'+e(quest.title)+'</a>';
    const categories = new Set();
    const members = [];
    const illustrations = [];
    for (const form of family.forms) {
      if (!safeId.test(form.id) || formIds.has(form.id) || !form.description || !form.encounter || !form.subcategory) throw Error('Invalid frontier form '+form.id);
      formIds.add(form.id);
      formCount++;
      categories.add(form.subcategory);
      const path = 'bestiary/forms/'+form.id+'/';
      const key = 'bestiary/'+form.id;
      const source = sources[form.id];
      let art = null;
      if (source) {
        const expected = 'assets/bestiary/forms/'+family.id+'/'+form.id.replaceAll('_','-')+'-v1.png';
        if (source.path!==expected) throw Error('Unexpected concept path for '+form.id);
        const bytes = await readFile(resolve(root,source.path));
        const digest = createHash('sha256').update(bytes).digest('hex');
        if (digest!==source.sha256 || artDigests.has(digest)) throw Error('Invalid or reused concept for '+form.id);
        artDigests.add(digest);
        art = await image(source.path,true);
        illustrations.push({art,name:form.name});
      }
      const information = facts([['Family',family.name],['Subcategory',form.subcategory],['Region',family.region]])+
        '<h2>Encounter</h2><p>'+e(form.encounter)+'</p><p>'+linkToFamily+'</p>'+
        detail('Story connection',story+'<p>'+questLink+'</p>');
      let comparison = null;
      if (catalog.actors[key]) {
        if (!art) throw Error('A rendered frontier model needs a concept: '+key);
        comparison = actorComparison(key,form.name,art,'Creature concept');
        models.push({key,name:form.name,family:family.id,familyName:family.name,profile:path,spoiler:false});
      }
      const caption = comparison?'Pose-tested prototype':art?'Creature concept · 3D study in production':'Illustration in production';
      const fieldNote = '<div class="field-note"><span>Field notes</span><p>'+e(form.description)+'</p></div>';
      await file(path+'index.html',shell(form.name,profile(form.name,form.description,art,information+(comparison?modelLink(key):''),caption,comparison||(!art?fieldNote:null)),'Bestiary',form.description));
      const item = card({name:form.name,path,img:art,sub:form.subcategory,group:'Frontier form',search:[form.name,family.name,form.subcategory,family.region].join(' ')});
      members.push(item);
      creatureCards.push(item);
    }
    if (categories.size<2) throw Error('Missing subcategories for '+family.id);
    const plate = illustrations.length?'<div class="frontier-plate">'+illustrations.map(v=>'<figure><img loading="lazy" src="'+e(v.art)+'" alt="'+e(v.name)+'"><figcaption>'+e(v.name)+'</figcaption></figure>').join('')+'</div>':
      '<div class="field-note"><span>Field notes</span><p>'+e(family.region)+'</p></div>';
    const body = facts([['Region',family.region],['Subcategories',[...categories].join(' · ')]])+detail('Story connection',story+'<p>'+questLink+'</p>')+'<h2>Known forms</h2><div class="grid">'+members.join('')+'</div>';
    await file(familyPath+'index.html',shell(family.name,profile(family.name,family.region,null,body,null,plate),'Bestiary',family.name+' of '+family.region));
    familyCards.push(card({name:family.name,path:familyPath,img:illustrations[0]?.art,sub:[...categories].join(' · '),group:'Family',search:[family.name,family.region,...categories].join(' ')}));
  }
  if (Object.keys(sources).some(id=>!frontierFamilies.some(f=>f.forms.some(c=>c.id===id)))) throw Error('Unknown frontier illustration');
  return {familyCards,creatureCards,questNotes,models,formCount};
}
