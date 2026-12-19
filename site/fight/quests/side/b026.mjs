// Side quests, batch twenty-six: Hollow Abbey, second pass. The choir
// workers who stood in the Flayed Choir, and the bell and roof workers who
// stood in the Answer Beat.

export default [
  // After the Flayed Choir.
  {id:'side:a-stitch-to-find-the-tear',title:'A Stitch to Find the Tear',region:'Hollow Abbey',
    giver:'taney_bell',requires:['story:the-flayed-choir'],
    lore:'Taney Bell puts one visible red stitch in every repair, so the next darnster can find the old tear. The night Heth wove the choir, every curtain carried a red stitch that was not hers. They are still there.',
    before:[['Taney Bell','His stitches are in my curtains. Red, like mine, so nobody would look twice. If I pull them, the tears open. If I leave them, his work hangs in the choir.']],
    steps:[{do:'win',count:3,opponent:'chantry_threadworm'},{do:'win',count:2,opponent:'lacquer_centipede'},{do:'choose'}],
    choice:{prompt:'Under every false stitch is a real tear, and every tear is from a night someone was hurt in the choir.',
      options:[
        {id:'pull-them',label:'Pull his stitches and darn each tear again in her own red',
          after:[['Taney Bell','Forty tears, darned again, each with my own stitch. The next darnster will find them all. That is the point of a red stitch.']]},
        {id:'over-stitch',label:'Leave his stitches and add a second red stitch beside each',
          after:[['Taney Bell','Two stitches at every tear now, his and mine. Anyone who looks closely will see where somebody lied. I want them to look.']]}]},
    after:[['Taney Bell','A mend should show. A mend that hides is a second wound.']],
    reward:{marks:450,artifact:'H00451'}},

  {id:'side:the-pipe-that-confessed',title:'The Pipe That Confessed',region:'Hollow Abbey',
    giver:'ivo_nesset',requires:['side:a-stitch-to-find-the-tear'],
    lore:'Ivo Nesset tunes the smallest organ pipe first, because the abbey mice always answer it. The night of the Flayed Choir it answered in a man’s voice, confessing. The voice is gone, but the pipe will not hold its pitch.',
    before:[['Ivo Nesset','It drifts flat at every confession. Someone in the nave is confessing to it, in a whisper, after the doors close. The pipe is trying to answer.']],
    steps:[{do:'win',count:3,opponent:'organ_pipe_viper'},{do:'timed',seconds:60,opponent:'chapel_echo'},{do:'choose'}],
    choice:{prompt:'The whisperer is the friend whose back Heth sewed. He has never said his confession to the man he betrayed.',
      options:[
        {id:'send-him',label:'Tell him the pipe cannot forgive him, and the prisoner can',
          after:[['Ivo Nesset','He went to the prisoner. I do not know what was said. The pipe holds its pitch, and the mice answer it again.']]},
        {id:'let-him',label:'Let him keep whispering to the pipe',
          after:[['Ivo Nesset','I tune around him now. The pipe sits a hair flat, and the mice sing a hair flat to match it. We have all agreed to keep his secret.']]}]},
    after:[['Ivo Nesset','An organ hears everything in a room. It is a mercy that it can only sing it back.']],
    reward:{marks:450,artifact:'H00447'}},

  {id:'side:the-verse-in-her-throat',title:'The Verse in Her Throat',region:'Hollow Abbey',
    giver:'polly_chimewell',requires:['side:the-pipe-that-confessed'],
    lore:'Polly Chimewell sings the discharge verse that frees a patient. She swallowed it when the registrar pointed at her mother, and Heth wanted it for his loom. The loom is broken. The verse is still in her throat, and patients wait for discharge.',
    before:[['Polly Chimewell','I can sing every verse but the last one. Without it nobody leaves. I have twelve patients well enough to walk home, and they are still in their beds.']],
    steps:[{do:'win',count:3,opponent:'vault_waxwing'},{do:'win',count:2,opponent:'pew_rail_ram'},{do:'choose'}],
    choice:{prompt:'The verse will come up if someone she trusts sings the first line back to her.',
      options:[
        {id:'her-mother',label:'Find Polly’s mother and bring her to the ward',
          after:[['Polly Chimewell','Mother sang the first line, cracked and off the note. The last verse came straight out after it. Twelve patients walked home, singing it badly.']]},
        {id:'the-patients',label:'Have the twelve patients sing the first line together',
          after:[['Polly Chimewell','Twelve voices that could barely stand. The verse came up on the third try. They freed themselves, and I only finished it.']]}]},
    after:[['Polly Chimewell','A verse that frees someone should never be the property of one throat.']],
    reward:{marks:500,artifact:'H00733',title:'Singer of the Last Verse'}},

  // After the Answer Beat.
  {id:'side:twice-for-every-pull',title:'Twice for Every Pull',region:'Hollow Abbey',
    giver:'ysol_knot',requires:['story:the-answer-beat'],
    lore:'Ysol Knot tests a new bell rope in silence before trusting it with a funeral. The night of the Answer Beat, the rope rang twice for every pull. It rings once now, but Ysol no longer trusts any rope in the tower.',
    before:[['Ysol Knot','Every rope has to be tested again. In silence, the old way, one pull and one listen. Four ropes, and they must be tested in the right order or the tower talks back.']],
    steps:[{do:'puzzle',puzzle:'rope-order'},{do:'win',count:3,opponent:'bell_dust_bat'},{do:'choose'}],
    choice:{prompt:'One rope still rings a ghost of the second beat, very quietly, at the end of each pull.',
      options:[
        {id:'retire-it',label:'Retire the rope and splice a new one',
          after:[['Ysol Knot','New rope, tested in silence. It rings once and stops. The old one hangs in my workshop, and sometimes I hear it at night.']]},
        {id:'keep-it',label:'Keep the rope for weddings, where a second beat is welcome',
          after:[['Ysol Knot','It rings weddings now. Twice for every pull, and the couples think it is meant. Perhaps it is.']]}]},
    after:[['Ysol Knot','A rope tells you what it will do if you listen before it is needed.']],
    reward:{marks:450,artifact:'H00524'}},

  {id:'side:every-slate-one-note',title:'Every Slate One Note',region:'Hollow Abbey',
    giver:'sel_ard',requires:['side:twice-for-every-pull'],
    lore:'Sel Ard sets aside slates that ring on the same note, for a roof above the rehearsal room. The night of the Answer Beat, every slate on the Abbey roof rang the Sexton’s note. They still do, faintly, in wind.',
    before:[['Sel Ard','The whole roof is in tune with him. When the wind comes across it, the Abbey hums his note. The sick hear it in their sleep.']],
    steps:[{do:'win',count:3,opponent:'cloister_burrower'},{do:'timed',seconds:55,opponent:'grainshell'},{do:'choose'}],
    choice:{prompt:'Each slate can be struck again with a mallet to change its note, one at a time, or the roof can be relaid.',
      options:[
        {id:'strike-them',label:'Strike every slate to a new note, one by one',
          after:[['Sel Ard','Eleven thousand slates, struck one by one. The roof hums a chord now, nobody’s note in particular. The sick say it sounds like rain.']]},
        {id:'relay-the-ward',label:'Relay only the roof above the sick ward with Sel’s matched slates',
          after:[['Sel Ard','The ward roof is all my slates now, one quiet note. The rest still hums his. The patients sleep under mine.']]}]},
    after:[['Sel Ard','A roof is the largest instrument a town owns. It should play something kind.']],
    reward:{marks:500,artifact:'H00450',title:'Tuner of the Abbey Roof'}},
];
