// Side quests, batch fifteen: the Veil Coast. The Mothers of the Ebb, who
// receive the drowned who come ashore and the living who wait for them.

export default [
  // The register house, after the Drowned Register.
  {id:'side:six-turned-away',title:'Six Turned Away',region:'Veil Coast',
    giver:'renna_vale',requires:['story:the-drowned-register'],
    lore:'Renna Vale receives the callers under three layers of lace. She turned away six drowned men who knew the cooper’s childhood name. They have stood at the shingle steps every ebb since.',
    before:[['Renna Vale','They knew his name from when he was small. Only family know that. Osse says he has no brothers. I turned them away, and they did not go.']],
    steps:[{do:'win',count:3,opponent:'brackish_mimic'},{do:'win',count:2,opponent:'mist_hare'},{do:'choose'}],
    choice:{prompt:'The six were the crew of Osse’s first boat, who called him by his boyhood name as a joke.',
      options:[
        {id:'let-them-in',label:'Let the six in to see Osse',
          after:[['Renna Vale','They sat round his table and called him by the old name and he laughed until he cried. They went back with the tide, satisfied.']]},
        {id:'register-them',label:'Write the six into the register as callers, and let Osse choose',
          after:[['Renna Vale','He chose them. They are in the book now, in my hand, as friends of the house.']]}]},
    after:[['Renna Vale','I receive callers. I do not decide which of them are welcome. I forgot that, for six ebbs.']],
    reward:{marks:350,artifact:'H00257'}},

  {id:'side:callers-expected-tomorrow',title:'Callers Expected Tomorrow',region:'Veil Coast',
    giver:'osse_bellam',requires:['side:six-turned-away'],
    lore:'Osse Bellam came ashore laughing with a list of callers he expects tomorrow. Tomorrow has come forty times, and he has a new list every morning.',
    before:[['Osse Bellam','I came back with newborn palms and a list. Every morning there are more names on it. The sea writes it while I sleep, I think. I am running out of chairs.']],
    steps:[{do:'win',count:3,opponent:'pearl_lamprey'},{do:'timed',seconds:60,opponent:'capstan_octopus'},{do:'choose'}],
    choice:{prompt:'The names are everyone Osse ever owed a barrel to, and they are coming to collect.',
      options:[
        {id:'make-the-barrels',label:'Help Osse make every barrel he owes',
          after:[['Osse Bellam','Forty barrels. The callers took one each and went back out. The list this morning had one name on it. Mine.']]},
        {id:'burn-the-list',label:'Burn the list at the ebb',
          after:[['Osse Bellam','No list today. Nobody came. I find I miss them. I will make the barrels anyway, slowly.']]}]},
    after:[['Osse Bellam','A cooper with new hands should make something. Take me along. I will keep your water in good wood.']],
    reward:{marks:400,artifact:'H00336',recruit:'osse_bellam'}},

  {id:'side:the-small-warm-outline',title:'The Small Warm Outline',region:'Veil Coast',
    giver:'tammie_bolt',requires:['side:callers-expected-tomorrow'],
    lore:'Tammie Bolt keeps the dry sheets. She found six wet outlines on the upstairs bunks and a seventh that was small and warm. The mother went to the Rime Lanterns, and the small outline is still warm.',
    before:[['Tammie Bolt','Six wet ones dried off when the sailors came home. The small warm one has not cooled. I change the sheet and it is there again by morning.']],
    steps:[{do:'win',count:3,opponent:'keelseed'},{do:'visit',region:'Veil Coast Frontier'},{do:'choose'}],
    choice:{prompt:'The warm outline is where the trapper boy slept the one night he came ashore, before the lights.',
      options:[
        {id:'send-word',label:'Send word to the mother at the lanterns',
          after:[['Tammie Bolt','She came back for one night and slept in the bunk beside it. In the morning the outline was gone. She smiled all the way back to the lanterns.']]},
        {id:'keep-the-sheet',label:'Keep the sheet folded with the outline in it',
          after:[['Tammie Bolt','Folded in the chest, still warm. I lend it out in winter to anyone whose child is away at sea.']]}]},
    after:[['Tammie Bolt','A dry sheet is a promise somebody will come home to it.']],
    reward:{marks:400,artifact:'H00337'}},

  {id:'side:the-seventh-bunk',title:'The Seventh Bunk',region:'Veil Coast',
    giver:'skalt_bolt',requires:['side:the-small-warm-outline'],
    lore:'Skalt Bolt built a seventh bunk long enough for his missing wife. He lent it to the mother who waited for her son. Now she is gone to the lanterns, and Skalt cannot bring himself to make it up again.',
    before:[['Skalt Bolt','I built it for my wife. I lent it to a stranger and it was right to. Now it is empty and it has never felt more empty. Osse says a carpenter should make something.']],
    steps:[{do:'escort',id:'osse_bellam',floors:2},{do:'puzzle',puzzle:'seven-bunks'},{do:'choose'}],
    choice:{prompt:'Osse can make a cradle from the off-cuts of the seventh bunk.',
      options:[
        {id:'make-the-cradle',label:'Make the cradle and give it to Liria’s steps',
          after:[['Skalt Bolt','The cradle sits by the shingle steps. Liria rocks the ones the sea sends back small. The bunk is still my wife’s.']]},
        {id:'make-up-the-bunk',label:'Make up the seventh bunk for Skalt’s wife, and wait',
          after:[['Skalt Bolt','Clean sheets, long enough. I sleep in the sixth now, next to it. I hear her sometimes. That is enough.']]}]},
    after:[['Skalt Bolt','A bunk for the missing is a door left open. I will not close it.']],
    reward:{marks:450,artifact:'H00364',title:'Keeper of the Seventh Bunk'}},

  // The shingle steps, after the Third Knot.
  {id:'side:the-first-cry',title:'The First Cry',region:'Veil Coast',
    giver:'liria_whelp',requires:['story:third-knot'],
    lore:'Liria Whelp waits for the first cry before she cuts an adult sailor free of kelp on the shingle steps. One sailor came ashore last ebb and has not cried. She will not cut him until he does.',
    before:[['Liria Whelp','He breathes, he blinks, he will not cry. A sailor who comes back from the sea and does not cry has not finished coming back.']],
    steps:[{do:'win',count:3,opponent:'plummet_ray'},{do:'win',count:2,opponent:'pearl_nautilus'},{do:'choose'}],
    choice:{prompt:'The sailor is waiting to hear his mother’s voice before he lets himself cry.',
      options:[
        {id:'fetch-ruth',label:'Fetch Ruth Sandlace, who nursed him as a baby',
          after:[['Liria Whelp','Ruth sang the old song and he cried like a newborn. I cut him free. He is the third of hers to come back.']]},
        {id:'wait-with-him',label:'Sit with him on the steps until he is ready',
          after:[['Liria Whelp','Two ebbs. Then he cried for nothing in particular, the way new ones do. I cut him loose and he went up the steps by himself.']]}]},
    after:[['Liria Whelp','The first cry is the sea letting go. You cannot hurry the sea.']],
    reward:{marks:400,artifact:'H00393'}},

  {id:'side:small-enough-for-the-sling',title:'Small Enough for the Sling',region:'Veil Coast',
    giver:'ruth_sandlace',requires:['side:the-first-cry'],
    lore:'Ruth Sandlace has rocked three generations of sailors to sleep. The eldest came back last week small enough to fit her sling again. He is growing a year every day, and Ruth knows how this ends.',
    before:[['Ruth Sandlace','He was ninety when he drowned. He came back a baby. Every morning he is a year older. In ninety days he will be ninety again and the sea will want him back.']],
    steps:[{do:'win',count:3,opponent:'silhouette_press'},{do:'timed',seconds:55,opponent:'gantry_elk'},{do:'choose'}],
    choice:{prompt:'He can spend his ninety days anywhere he likes.',
      options:[
        {id:'all-the-ports',label:'Take him to every port he sailed from, one a week',
          after:[['Ruth Sandlace','Thirteen ports, a boy, a youth, a man. At the last one he was old again and asked for the steps. I carried him down myself.']]},
        {id:'stay-home',label:'Keep him home at the steps, in the sling as long as he fits',
          after:[['Ruth Sandlace','He fit for a month. Then he carried me. At the end he sang me the song I sang him. The sea was patient.']]}]},
    after:[['Ruth Sandlace','You nurse them knowing. That is the whole of the work.']],
    reward:{marks:450,artifact:'H00363',title:'Nurse of the Thrice Rocked'}},

  // The ladder and the breath, after the Kept Light.
  {id:'side:the-ladder-not-climbed',title:'The Ladder Not Climbed',region:'Veil Coast',
    giver:'willow_quay',requires:['story:the-kept-light'],
    lore:'Willow Quay knots severed kelp into a ladder back to the sea and tied one to the widow’s walk for the dead who wanted to follow the light out. Since the light was kept, nobody has climbed it.',
    before:[['Willow Quay','The ladder hangs from the walk to the water and nobody uses it. Either the dead are happy where they are, or they have forgotten the way down.']],
    steps:[{do:'win',count:3,opponent:'capstan_octopus'},{do:'win',count:2,opponent:'brackish_mimic'},{do:'choose'}],
    choice:{prompt:'The dead are on the walk, watching the light, and do not want to leave it.',
      options:[
        {id:'take-it-down',label:'Take the ladder down and coil it on the steps',
          after:[['Willow Quay','Coiled and dry. If anyone wants it, they know where it is. Nobody has asked.']]},
        {id:'leave-it',label:'Leave the ladder hanging',
          after:[['Willow Quay','It hangs. One night a child climbed down it to the water and back up again, laughing. I think it was one of ours.']]}]},
    after:[['Willow Quay','A ladder is a way out and a way back. I tie both ends.']],
    reward:{marks:400,artifact:'H00256'}},

  {id:'side:breathing-the-right-way',title:'Breathing the Right Way',region:'Veil Coast',
    giver:'elspie_mull',requires:['side:the-ladder-not-climbed'],
    lore:'Elspie Mull kisses sea air out of sailors who come ashore breathing backwards. The boy who breathed like a door went to the lanterns before she could fix him. She has been practising on bellows ever since.',
    before:[['Elspie Mull','In, out, the wrong way round. I never finished him. A breath nurse who leaves a job half done should not be called one.']],
    steps:[{do:'win',count:3,opponent:'mist_hare'},{do:'timed',seconds:60,opponent:'pearl_lamprey'},{do:'choose'}],
    choice:{prompt:'The boy breathes backwards on purpose, in time with the lantern doors, so he can always find the open one.',
      options:[
        {id:'leave-him',label:'Tell Elspie he does not need fixing',
          after:[['Elspie Mull','A door that opens and shuts. He has made a lantern of himself. I cannot argue with that. I have put the bellows away.']]},
        {id:'teach-both',label:'Have Elspie teach him to breathe both ways',
          after:[['Elspie Mull','Both ways, his choice. He breathes forwards for talking and backwards for finding doors. Clever boy.']]}]},
    after:[['Elspie Mull','Breath is the first thing we give back to the sea and the last thing it gives back to us.']],
    reward:{marks:450,artifact:'H00392'}},
];
