// Side quests, batch twenty-eight: second pass, the hospice procession.
// Each member asks for help with the work they went back to after their
// own story chapter, in the place where that work is done.

export default [
  {id:'side:broth-with-no-wings',title:'Broth with No Wings',region:'Hearthmere',
    giver:'mother_tallow',requires:['story:the-starving-table'],
    lore:'Mother Tallow tastes every patient’s broth. Since the bowl from the Pit, the salt on her tongue grew small wings and flew her to Grandmother Grell’s table. The wings are folded now, but she can no longer taste salt at all, and the broth has gone wrong across the town.',
    before:[['Mother Tallow','Too much salt or none. I cannot tell. The patients are polite about it. A sick person should never have to be polite about soup.']],
    steps:[{do:'win',count:3,opponent:'bread_mite_swarm'},{do:'win',count:2,opponent:'tallow_flutter'},{do:'choose'}],
    choice:{prompt:'A tasting needs a tongue she can trust. The town has two to offer.',
      options:[
        {id:'the-patients',label:'Let the patients taste and tell her',
          after:[['Mother Tallow','Every bowl goes round the ward first now. They argue about the salt. Arguing is a sign of health.']]},
        {id:'a-novice',label:'Teach a kitchen novice to taste for her',
          after:[['Mother Tallow','The girl has a better tongue than I ever did. I stand beside her and tell her what each patient likes. Together we are one good cook.']]}]},
    after:[['Mother Tallow','A cook who cannot taste must listen. I should have been listening all along.']],
    reward:{marks:450,artifact:'H00064',title:'Taster for the Whole Ward'}},

  {id:'side:a-spindle-of-old-thread',title:'A Spindle of Old Thread',region:'Hollow Abbey',
    giver:'cera_loom',requires:['story:the-flayed-choir'],
    lore:'Cera Loom’s thread closes any wound. Every thread Heth bought came back to her spindle after the Flayed Choir. It is still her throat’s thread, and she does not know whether to sew with it or let it go.',
    before:[['Cera Loom','A full spindle. Every stitch I pulled to keep talking. If I sew with it, my voice goes into the patients’ wounds. If I burn it, the voice is gone for good.']],
    steps:[{do:'win',count:3,opponent:'chantry_threadworm'},{do:'timed',seconds:55,opponent:'lacquer_centipede'},{do:'choose'}],
    choice:{prompt:'The thread holds the sound of every word she said to a patient over thirty years.',
      options:[
        {id:'sew-with-it',label:'Sew with it, one patient at a time',
          after:[['Cera Loom','Every stitch hums a little as it closes. The patients say it sounds like being talked to. I think that is a good thing for a wound to hear.']]},
        {id:'stitch-it-back',label:'Stitch it back into her own throat',
          after:[['Cera Loom','It went back in slowly. My voice is low again, the way it was at twenty. I do not have to pull a thread to speak any more.']]}]},
    after:[['Cera Loom','Thread is only ever borrowed from somewhere. I would rather know where.']],
    reward:{marks:450,artifact:'H00065',title:'Spinner of the Spoken Thread'}},

  {id:'side:a-map-with-more-air',title:'A Map with More Air',region:'Cinderward',
    giver:'tomas_vane',requires:['story:the-sealed-chimney'],
    lore:'Tomas Vane maps each fever by the way smoke leans. His last clean patch was once the size of his daughter’s bed. Since the Sealed Chimney the smoke has begun to lean differently, and he thinks there may be more clean air in the ward than his map shows.',
    before:[['Tomas Vane','The smoke leans away from three new corners. I have not drawn them because I am afraid of drawing a lie. Walk the flues with me while I watch.']],
    steps:[{do:'visit',region:'Cinderward'},{do:'win',count:3,opponent:'flue_siphon'},{do:'win',count:2,opponent:'chimney_ram'},{do:'choose'}],
    choice:{prompt:'Two corners are truly clean. The third is clean only while the furnaces are banked at night.',
      options:[
        {id:'draw-all',label:'Draw all three, the third marked night only',
          after:[['Tomas Vane','Three new squares, one with a moon beside it. The night shift sleeps there now. My daughter’s bed is not the only clean place any more.']]},
        {id:'draw-two',label:'Draw only the two that are always clean',
          after:[['Tomas Vane','Two squares, drawn plainly. I will not map a breath that comes and goes. The third I tell people about, out loud, with the warning.']]}]},
    after:[['Tomas Vane','A map is a promise about the air. I keep mine small and true.']],
    reward:{marks:500,artifact:'H00071',title:'Cartographer of Clean Air'}},

  {id:'side:counting-the-heads',title:'Counting the Heads',region:'Graven March',
    giver:'dane_crook',requires:['story:the-fold-below'],
    lore:'Dane Crook knows the voices of his flock, and he stopped counting the heads because he did not want to know which were missing. Since the Fold Below he has decided to count again, once, properly.',
    before:[['Dane Crook','Eighty before the winter. Some lost in the drift, some sold at the market. I want the number of the ones still here, said out loud, by me.']],
    steps:[{do:'puzzle',puzzle:'flock-count'},{do:'win',count:3,opponent:'cairn_hound'},{do:'choose'}],
    choice:{prompt:'The count is done. Some of the flock still answer in the voices of neighbours.',
      options:[
        {id:'name-them',label:'Give every sheep that answers in a voice the name of that neighbour',
          after:[['Dane Crook','They have names now. The families come up the hill to call them. The sheep come when called, which is more than the neighbours ever did.']]},
        {id:'let-them-be',label:'Let the voices be and count them as sheep',
          after:[['Dane Crook','Sixty four sheep. I said it out loud. The voices are part of the flock, and the flock is mine to keep.']]}]},
    after:[['Dane Crook','A shepherd who will not count is only standing in a field.']],
    reward:{marks:450,artifact:'H00209',title:'Shepherd Who Counts'}},

  {id:'side:one-beat-for-sleep',title:'One Beat for Sleep',region:'Hollow Abbey',
    giver:'elian_toll',requires:['story:the-answer-beat'],
    lore:'Elian Toll rings the morning rounds and muffles one beat so the sick can sleep through it. Since the Answer Beat that silence belongs to Elian again, but the wards have grown and one muffled beat is no longer enough for all of them.',
    before:[['Elian Toll','The new ward hears the full round. The patients wake at the third stroke, every morning. I need a second silence, and I am afraid of what moved into the first one.']],
    steps:[{do:'win',count:3,opponent:'bell_dust_bat'},{do:'timed',seconds:60,opponent:'organ_pipe_viper'},{do:'choose'}],
    choice:{prompt:'Elian can muffle a second beat in the round, or ring the new ward a separate, quieter round of its own.',
      options:[
        {id:'second-beat',label:'Muffle a second beat, and listen for anything inside it',
          after:[['Elian Toll','Two silences in the round, both empty. I check them every morning with my hand on the rope. Nobody rings in them but me.']]},
        {id:'own-round',label:'Ring the new ward its own quiet round',
          after:[['Elian Toll','A small bell for the new ward, rung an hour later. The patients there say it sounds like someone knocking gently before coming in.']]}]},
    after:[['Elian Toll','A bell should wake the town and let the sick sleep. Both are its work.']],
    reward:{marks:450,artifact:'H00208',title:'Ringer of the Quiet Rounds'}},

  {id:'side:the-lens-that-was-cleaned',title:'The Lens That Was Cleaned',region:'Mirror-Salt Waste',
    giver:'iria_lens',requires:['story:the-witness-glass'],
    lore:'Iria Lens polishes every lens with tears from recovered patients. Through the oldest one every living face looked sick. After the Witness Glass the lens is clear, and through it every face looks exactly as well as it is, which has frightened the frontier physicians.',
    before:[['Iria Lens','It tells the truth now. Two patients the physicians called well look sick through it. One they called dying looks only tired. Nobody wants to be the one who looks.']],
    steps:[{do:'win',count:3,opponent:'mirror_beetle'},{do:'win',count:2,opponent:'sealed_mirror_bearer'},{do:'choose'}],
    choice:{prompt:'The physicians want the lens locked away. The patients want to look through it themselves.',
      options:[
        {id:'patients-look',label:'Let every patient look through the lens at their own face',
          after:[['Iria Lens','They looked. Some cried. The tired one laughed and asked for bread. The two who looked sick asked for treatment, and got it in time.']]},
        {id:'physicians-look',label:'Have the physicians look first, with the patient beside them',
          after:[['Iria Lens','They look together now, physician and patient, side by side at one lens. It is slow. It is the first honest examination the frontier has had.']]}]},
    after:[['Iria Lens','A lens is not cruel. It shows what is there. The cruelty was in who got to look.']],
    reward:{marks:500,artifact:'H00215',title:'Keeper of the Honest Lens'}},
];
