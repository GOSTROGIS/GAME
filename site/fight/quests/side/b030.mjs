// Side quests, batch thirty: second pass, Cinderward. The foundry cook and
// the last smith, after the Missing Rest.

export default [
  {id:'side:the-seventh-spoon',title:'The Seventh Spoon',region:'Cinderward',
    giver:'bram_kettle',requires:['story:missing-rest'],
    lore:'Bram Kettle measures a shift by how much stew the crew leaves. Since the Missing Rest the tooth that tapped in the old hearth sits in his crucible. Orik Senn knows whose it is, and has been waiting for Bram to ask.',
    before:[['Bram Kettle','I have walked to the forge door four times and come back. If I ask, I have to hear the answer. Walk with me so I do not turn round a fifth time.']],
    steps:[{do:'win',count:3,opponent:'crucible_scuttler'},{do:'win',count:2,opponent:'furnace_louse'},{do:'choose'}],
    choice:{prompt:'Orik tells him. The tooth belonged to the youngest of the crew who ate at Bram’s pot, the one who always left the most stew, because he was too ill to finish it and nobody noticed.',
      options:[
        {id:'bury-it',label:'Bury the tooth under the foundry hearth',
          after:[['Bram Kettle','Under the hearth, where he sat. The spoons stopped tapping. I make the stew again now. I watch the bowls closer than I did.']]},
        {id:'keep-it',label:'Keep the tooth on the shelf above the pot',
          after:[['Bram Kettle','It sits by the salt. When a bowl comes back full, I look at it, and I ask whoever left it how they are. Nobody leaves a full bowl without being asked any more.']]}]},
    after:[['Bram Kettle','A full pot told me. I did not want to listen. I listen now.']],
    reward:{marks:450,artifact:'H00202'}},

  {id:'side:the-last-commission',title:'The Last Commission',region:'Cinderward',
    giver:'orik_senn',requires:['side:the-seventh-spoon'],
    lore:'Orik Senn is the last smith of Cinderward, and he has sworn to finish every commission the dead foundry accepted. His anvil chain anchors the royal furnace shut, so he cannot leave to fetch what the oldest commission needs.',
    before:[['Orik Senn','A grate for a hospice kitchen, ordered the winter the foundry died. Paid in full. I need ore from the deep vents, and I cannot step away from this chain. You can.']],
    steps:[{do:'visit',region:'Cinderward'},{do:'win',count:3,opponent:'slag_tapper'},{do:'timed',seconds:60,opponent:'scoria_mauler'},{do:'choose'}],
    choice:{prompt:'The ore is enough for the grate. The hospice that ordered it closed long ago. Bram’s kitchen has no grate at all.',
      options:[
        {id:'bram-kitchen',label:'Forge the grate for Bram’s foundry kitchen',
          after:[['Orik Senn','The commission said a hospice kitchen. Bram feeds the sick of this foundry every day. The words are honoured, and so is the purpose.']]},
        {id:'hospice-site',label:'Forge it and set it in the ruin of the old hospice kitchen',
          after:[['Orik Senn','It stands in the ruin, black and finished. Paid, forged, delivered. A commission is a promise. I keep the shape of them, even when nobody is there to see.']]}]},
    after:[['Orik Senn','One commission fewer. Two hundred and eleven left. The chain holds.']],
    reward:{marks:500,artifact:'H00027',title:'Fetcher for the Last Smith'}},

  {id:'side:stew-for-the-night-shift',title:'Stew for the Night Shift',region:'Cinderward',
    giver:'bram_kettle',requires:['side:the-last-commission'],
    lore:'Bram Kettle has started asking about every full bowl. The answer that comes back most often is from the night shift at the vents, who say the stew is cold by the time it reaches them.',
    before:[['Bram Kettle','Cold stew is a full bowl, and a full bowl is a sick man I never see. I need it carried down hot, and the vent passages are not kind to anyone carrying a pot.']],
    steps:[{do:'timed',seconds:55,opponent:'kilnwhistle_runner'},{do:'win',count:3,opponent:'ventwing_rook'},{do:'choose'}],
    choice:{prompt:'The pot reaches the night shift hot. They ask whether Bram could cook down here instead.',
      options:[
        {id:'second-pot',label:'Set a second pot at the vents and teach a night cook',
          after:[['Bram Kettle','A second pot at the vents, and a lad who cooks it. He sends the bowls up to me empty, with a note on the lid. I read every one.']]},
        {id:'carry-it',label:'Have the crew carry the pot down in turns each night',
          after:[['Bram Kettle','The day crew carries it down. They sit with the night crew while they eat. Both shifts know each other’s names now.']]}]},
    after:[['Bram Kettle','A stew is only finished when the last bowl is empty.']],
    reward:{marks:450,artifact:'H03932',title:'Cook for Both Shifts'}},
];
