// Side quests, batch twenty-seven: Hollow Abbey, second pass. The Saints of
// the Last Bed who stood in the ward, and the archivist and the advocate of
// the Unfinished Clause.

export default [
  // After the Last Bed.
  {id:'side:tablets-gone-soft',title:'Tablets Gone Soft',region:'Hollow Abbey',
    giver:'ren_venn',requires:['story:the-last-bed'],
    lore:'Ren Venn writes a dying person’s exact words in wax, every hesitation included. The night a silent patient spoke, every tablet on the ward wall softened at once. The families who kept them want the words back.',
    before:[['Ren Venn','Forty tablets, all smooth as a palm. I remember some of the words. I do not trust myself to remember the hesitations, and the hesitations were the truth.']],
    steps:[{do:'win',count:3,opponent:'margin_nibbler'},{do:'timed',seconds:60,opponent:'vellum_spinner'},{do:'choose'}],
    choice:{prompt:'The families each remember part of what was said. Ren remembers the pauses.',
      options:[
        {id:'write-together',label:'Write each tablet again with the family in the room',
          after:[['Ren Venn','The families said the words. I marked where they stopped to breathe. Some tablets are longer now than the first time. Nobody minded.']]},
        {id:'leave-them-smooth',label:'Give the smooth tablets back as they are',
          after:[['Ren Venn','Some families keep the smooth tablet on the shelf and say the words over it themselves. They are better keepers than wax.']]}]},
    after:[['Ren Venn','I write down what people say. I should have written down that one of them said nothing, and asked why.']],
    reward:{marks:450,artifact:'H00216'}},

  {id:'side:a-basin-with-no-handle',title:'A Basin with No Handle',region:'Hollow Abbey',
    giver:'sister_sile',requires:['side:tablets-gone-soft'],
    lore:'Sister Sile let go of her basin for the first time in the Last Bed, and it floats in a cradle with its handle cut away. Her extra hands still cup the air where it was. The ward wants to know who will hum patients through the first bitter swallow now.',
    before:[['Sister Sile','My hands keep reaching. I hum and there is no basin. The new patients flinch at the first sip because no one counts their breaths.']],
    steps:[{do:'win',count:3,opponent:'linen_moth'},{do:'win',count:2,opponent:'grainshell'},{do:'choose'}],
    choice:{prompt:'The basin can be fitted with a new handle, or the counting can be taught to the orderlies without any basin at all.',
      options:[
        {id:'new-handle',label:'Fit the basin with a new handle and give it back to her',
          after:[['Sister Sile','A plain handle, oak, no memories in it. The water holds a fever again, but only for the length of the sip. Then I pour it out.']]},
        {id:'teach-it',label:'Have Sile teach the counting to every orderly',
          after:[['Sister Sile','Twelve orderlies count breaths now, out of tune. The patients do not flinch. My hands have learned to rest in my lap.']]}]},
    after:[['Sister Sile','A basin was never the cure. The counting was.']],
    reward:{marks:450,artifact:'H00067'}},

  {id:'side:the-child-in-the-empty-ward',title:'The Child in the Empty Ward',region:'Hollow Abbey',
    giver:'orrin_wake',requires:['side:a-basin-with-no-handle'],
    lore:'Orrin Wake once signed a ward empty with his own hand while a child was asleep in it. The child is grown now and works the abbey kitchens. Orrin has never spoken to her, and she has asked to meet the warden who signed her away.',
    before:[['Orrin Wake','She sent word through the kitchen. She wants to see the hand. I have kept the wings at my elbows folded ever since that night. I do not know what I will say.']],
    steps:[{do:'win',count:3,opponent:'cloister_burrower'},{do:'timed',seconds:55,opponent:'pew_rail_ram'},{do:'choose'}],
    choice:{prompt:'She is waiting in the ward that was signed empty, at the bed where she slept.',
      options:[
        {id:'go-alone',label:'Let Orrin go in alone',
          after:[['Orrin Wake','She asked me to sign the ward again, full this time, with her name first. I did. She keeps the paper in the kitchen above the bread.']]},
        {id:'go-with-him',label:'Go in with Orrin and stand by the door',
          after:[['Orrin Wake','She did most of the talking. When she cried, the wings at my elbows closed over her before I could stop them. She let them.']]}]},
    after:[['Orrin Wake','I opened a door I signed shut. It took longer than it should have.']],
    reward:{marks:500,artifact:'H00743',title:'Warden Who Opened the Door'}},

  // After the Unfinished Clause.
  {id:'side:one-harmless-promise',title:'One Harmless Promise',region:'Hollow Abbey',
    giver:'moira_quiet',requires:['story:the-unfinished-clause'],
    lore:'Moira Quiet records every vow broken in the Abbey. She invented three historical vows to hide that the founders gave nothing up at all. She has spent years looking for one promise that does no harm when kept perfectly, and she thinks she has found one in the novices’ room.',
    before:[['Moira Quiet','A novice promised her sister she would write every evening. She has, for nine years, perfectly. I want to know if it has hurt anyone. If not, it is the first.']],
    steps:[{do:'win',count:3,opponent:'folio_stalker'},{do:'win',count:2,opponent:'chantry_threadworm'},{do:'choose'}],
    choice:{prompt:'The letters have hurt no one. The novice has never read her sister’s replies, for fear of breaking the promise if she answered them.',
      options:[
        {id:'tell-her',label:'Tell the novice she may read the replies',
          after:[['Moira Quiet','She read nine years of replies in one night and wrote back to every one. The promise is broken, and it was a good breaking. I recorded it gladly.']]},
        {id:'record-it',label:'Record the promise as kept, and leave the novice be',
          after:[['Moira Quiet','The first promise in the register with no harm beside it. I wrote it on a page of its own. I am not sure it is true, but it is the best thing in the book.']]}]},
    after:[['Moira Quiet','The founders made no sacrifice. A novice and her sister have made a small one every evening. That should be the history.']],
    reward:{marks:450,artifact:'H00060'}},

  {id:'side:a-name-the-ledger-took',title:'A Name the Ledger Took',region:'Hollow Abbey',
    giver:'seln_clause',requires:['side:one-harmless-promise'],
    lore:'Seln Clause was born in Hearthmere under a name the Ledger later erased. He has argued for finishing sentences all his life. He has never tried to find the one that was left unfinished about him.',
    before:[['Seln Clause','Moira has a register of every vow in the Abbey. Somewhere in Hearthmere there is a register of births, and one line in it is scraped clean. I would like to know how long the name was.']],
    steps:[{do:'visit',region:'Hearthmere'},{do:'win',count:3,opponent:'vault_waxwing'},{do:'choose'}],
    choice:{prompt:'The scraped line still holds the ghost of a name under raking light. Seln can read it, or leave it unread.',
      options:[
        {id:'read-it',label:'Hold the page to the light and read the name',
          after:[['Seln Clause','Six letters. A plain name. My mother’s hand. I will not use it, but I know it now, and nobody can scrape that.']]},
        {id:'leave-it',label:'Leave the line unread and write Seln beside it',
          after:[['Seln Clause','I wrote the name I chose beside the one they took. Two names on one line. A sentence with an ending of my own.']]}]},
    after:[['Seln Clause','An erased name is an unfinished sentence. I have always believed in finishing them.']],
    reward:{marks:500,artifact:'H00217',title:'Advocate of the Scraped Line'}},
];
