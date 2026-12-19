// Act I. The Discharge Page.
// A patient goes missing from the Saints of the Last Bed, and her page goes
// missing from the discharge book. The seven routes walked before the quest
// book existed keep their floors, names and order; this file gives them a
// place in the act, the scenes around them and what opens each one.
// Floors: [opponent, name, lore, region if not the route's own].

export const act={id:'act-1',name:'The Discharge Page',
  lore:'A patient walks out of the pearl hospice and asks for her old shoes. The grave cart already has them. Somewhere between the ward and the sluice, her page has gone missing from the discharge book.'};

// Scenes and links for the routes that already exist in expeditions.mjs.
export const known={
  'reed-tithe':{requires:['cold-ward'],
    before:[['Sister Sile','She walked out of the ward on her own feet. I washed her hands at the sluice myself. The ferry left with her seat empty, and the ferryman still took a fare for it.'],
      ['Vesper Cant','Then somebody paid it. Find out who, and what with.']],
    after:[['Sister Sile','The Mother kept the page in her rib all this time. Hollow Abbey sealed it. Our own abbey.'],
      ['Vesper Cant','Sealed pages go to the Abbot of Exact Words. He reads every one before it is allowed to be true.']]},
  'silent-index':{requires:['reed-tithe'],
    before:[['Ren Venn','The page came to the abbey blank. Hold it to a bell and the names come back one peal at a time. I have heard four. The fifth is yours to hear.']],
    after:[['Ren Venn','Every discharged name was ordered to the Kiln. The Abbot wrote the order in his own hand and kept the hand between his teeth.'],
      ['Vesper Cant','Then the patients we sent home were never sent home. They were sent on.']]},
  'wax-chart':{requires:['silent-index'],
    before:[['Ada Quill','The seventh patient asked me for a way home. I copied the streets off his palm before the ink of the press was dry. Walk them with me.']],
    after:[['Mother Tallow','Seven places, and only one house still standing to set them in. He is eating now. Leave him his supper before you ask him anything.']]},
  'second-fever':{requires:['silent-index'],
    before:[['Vesper Cant','A patient is calling me from a cold hearth in the Smothered Kiln. His name is the last one on the Abbey list. I cured him. I know I did.']],
    after:[['Vesper Cant','He asked me to strike his name. Not to save him. To strike him. Vathriel has been giving back every fever I ever took, one toll at a time.']]},
  'borrowed-pulse':{requires:['second-fever'],
    before:[['Orik Senn','Three patients signed in at the Rivet Hospice in one hand. The book shows three names and one heartbeat. Listen at the boiler before you argue with me.']],
    after:[['Orik Senn','The pulse runs out over the mirror pans to the Black Signal. Somebody out there is keeping three hearts on one wire.']]},
  'third-knot':{requires:['reed-tithe'],
    before:[['Dolly Warmwell','I set one bowl aside for the lost traveller, the way you do. Come morning there were three wet spoons beside it. I only ever had the one guest.']],
    after:[['Liria Whelp','The middle knot remembers what Dolly put in the broth. Ask her about the stew. Ask her who it was for.']]},
  'missing-rest':{requires:['third-knot','borrowed-pulse'],
    before:[['Bram Kettle','Dolly’s middle voice asks for my stew. I have not made it since the ward. Six spoons have started tapping in the old hearth, and the seventh is a tooth.']],
    after:[['Bram Kettle','Six workers closed the shutter with their own hands. The tooth is still in my crucible. Orik knows whose it is and waits for me to ask.']]},
};

export const routes=[
  {id:'cold-ward',name:'The Cold Ward',region:'Hearthmere',
    lore:'Vesper Cant tucks in eleven beds with nobody in them. Edris Fold signed every one. Tonight a real patient is carried to the twelfth.',
    hazard:'The hospice bell answers itself. Clear the first ring, then the wider second.',
    before:[['Vesper Cant','Warm your hands first. Then help me count the pillows. Eleven names, and only one of them is breathing.'],
      ['Edris Fold','You were never meant to believe them. Only the clerk.']],
    floors:[
      ['edris_fold','Eleven Signatures','Edris has entered the same name into eleven beds. She guards the ledger as if the ink could still be stopped from drying.'],
      ['iven_slack','The Second Beat','Iven rests his copper loop against the hospice bell. Under the stroke he feels a second, slower beat. His brother sleeps beneath it.'],
      ['pellin_tin','The Clean Cup','Pellin drinks from the condemned well in front of the whole square. The ward wants the name of everyone who drank after her.'],
      ['kethran','The Knocking Cart','The discharge cart has stopped at the ward door. Something knocks from inside, under the skin of the driver’s wrists. Kethran holds the reins.']],
    after:[['Vesper Cant','The patient in the twelfth bed walked out of the pearl hospice last week and asked for her old shoes. I signed her discharge myself.'],
      ['Edris Fold','Then where is her page? The book goes from her bed to the next as if she never had one.'],
      ['Vesper Cant','She went home by the Dunmire ferry. Start there.']]},

  {id:'twentieth-barge',name:'The Twentieth Barge',region:'Sluice Chapel',requires:['reed-tithe'],
    lore:'Hobb Yarroway saved nineteen barges in the flood and lost the twentieth. Nobody mentions it. Tonight the west latch opened for a boat without oars, and it was carrying patients.',
    hazard:'The locks fill in turn. Move towards the dry steps before each one floods.',
    before:[['Hobb Yarroway','Nineteen. I brought up nineteen. You want the twentieth, you dive for it, and you do not ask me what was on her.']],
    floors:[
      ['perris_hake','Rent at the Waterline','Perris walks the flooded aisle with his book open, collecting water rent by the inch. The twentieth barge still owes for its mooring.'],
      ['orin_wakefield','The Missing Middle','Orin hums the part the chapel choir lost in the flood. The sluice gates answer to it, one by one, and the lowest gate will not.'],
      ['hobb_yarroway','The Nineteenth Breath','Hobb has spent three tides trying to lift a boundary stone. Under it, roped to the lock floor, is a barge with its benches made of bedsteads.'],
      ['derrick_bale','The West Latch','Derrick opens on the seventh cough. The barge comes through without oars, and the patients on its benches are all coughing in time.']],
    after:[['Hobb Yarroway','The twentieth was the hospice barge. Discharged, every one of them. The Drowned Parish took them in before the water reached the loft.'],
      ['Kiva Meade','Then they ate at the Sisters’ extra place before they gave a name. That is why no book could keep them.']]},

  {id:'the-last-bed',name:'The Last Bed',region:'Hollow Abbey',requires:['missing-rest','wax-chart','twentieth-barge'],
    lore:'The pearl hospice has come back to the abbey with every bed full and no door marked out. The Saints of the Last Bed say only a god may discharge the last patient. Each of them is sure the voice means them.',
    hazard:'Candle marks close round you. Leave through a gap before the centre flares.',
    before:[['Sister Sile','I found one patient who got better without leaving a memory in my basin. If I say so out loud, the order to empty the street is void.'],
      ['Orrin Wake','And if you say so out loud, they will ask how many we emptied before her.']],
    floors:[
      ['sister_sile','The Basin Set Down','Sile has let go of the basin for the first time. It floats in a cradle with its handle cut away, and the water in it holds nobody’s fever.'],
      ['orrin_wake','The Certified Empty Ward','Orrin signed this ward empty with his own hand. A child is asleep in it. He wants the decree obeyed everywhere else.'],
      ['ren_venn','The Willing Silence','Ren wrote that a silent patient was willing. Tonight the patient speaks, and every wax tablet on the wall softens at once.'],
      ['the_borrowed_saint','Eight Blank Names','The Borrowed Saint carries eight blank names and becomes whichever one the abbey needs. Tonight it needs a god who can discharge the last bed.']],
    choice:{prompt:'At the ward door the ledger is still in your hands. Edris knows which entries are false. Pellin has counted enough clean cups to argue in public.',
      options:[
        {id:'return-ledger',label:'Return the ledger and buy one more night of treatment',
          after:[['Vesper Cant','One more night. The saint signs the whole street into care. Nobody here will walk out on their own feet, but nobody will die before dawn either.']]},
        {id:'carry-them-out',label:'Carry the patients out while their fevers climb',
          after:[['Sister Sile','The ward is empty. The hospice will follow their footprints now, wherever they go. Every one of them can say a cure was declared over a living body.']]}]},
    after:[['Vesper Cant','Her page never left the abbey. It went down with the stolen discharge roll, to the Smothered Kiln, the morning after the Ninth Dimming.'],
      ['Ansa Fan','Esh of the Last Word pleads every name on it before the Pit. I have found a loose fold in one of my fans. A living witness could breathe a different ending into it.'],
      ['Vesper Cant','Then we need living witnesses. Four roads leave this abbey. Every one of them has somebody on the roll.']]},
];
