// Side quests, batch thirty-six: second pass, Salt Waste Frontier, Veil
// Coast, Ember Gate and Salt Watch. Each follows a first-pass quest without
// assuming its choice.

export default [
  // Salt Waste Frontier.
  {id:'side:the-first-fig',title:'The First Fig',region:'Salt Waste Frontier',
    giver:'junie_hasp',requires:['side:six-figs-in-the-cistern'],
    lore:'Junie Hasp grew six young figs from the bottom of the public cistern. Wherever they stand now, the first of them has fruited, and the frontier has not seen a fresh fig in a generation.',
    before:[['Junie Hasp','One fig. Ripe. The whole frontier knows about it already. Six people have asked to buy it and one has asked to steal it. I want it eaten by the right mouth.']],
    steps:[{do:'win',count:3,opponent:'oasis_blister'},{do:'win',count:2,opponent:'thirst_wicker'},{do:'choose'}],
    choice:{prompt:'The right mouth could be Alwynn, whose moss rooted the figs, or the oldest person on the frontier, who remembers the last fig tree.',
      options:[
        {id:'alwynn',label:'Give the first fig to Alwynn',
          after:[['Junie Hasp','Alwynn ate it slowly, standing in the cistern door, and then planted the seed in a pot of moss. There will be a seventh tree.']]},
        {id:'eldest',label:'Give the first fig to the oldest on the frontier',
          after:[['Junie Hasp','She held it a long time before she ate it. Then she told us where the last fig tree stood, sixty years ago. We are planting the seventh there.']]}]},
    after:[['Junie Hasp','A tree on the frontier is a promise to people who are not born yet.']],
    reward:{marks:450,title:'Grower of the First Fig'}},

  {id:'side:a-book-of-years-it-was-not',title:'A Book of Years It Was Not',region:'Salt Waste Frontier',
    giver:'esme_clast',requires:['side:the-mirage-drawn-once'],
    lore:'Esme Clast drew the refuge a thousand times as a mirage, once appearing and once going. Whatever became of the book, the refuge’s children have started asking what the place looked like in the years it was only a mirage.',
    before:[['Esme Clast','They were born in a real place. They do not believe it was ever a shimmer on the salt. I drew it a thousand times. I want them to see it the way their grandparents did, from far off.']],
    steps:[{do:'win',count:3,opponent:'mirror_beetle'},{do:'timed',seconds:55,opponent:'sunsplit_glider'},{do:'choose'}],
    choice:{prompt:'From the old ridge, at the right hour, the refuge still shimmers on the horizon.',
      options:[
        {id:'take-them',label:'Walk the children to the ridge at dusk',
          after:[['Esme Clast','Forty children on the ridge, watching their own homes shimmer. Some cried. One asked if they would vanish. I said no, and drew it one more time.']]},
        {id:'teach-drawing',label:'Teach the children to draw a mirage',
          after:[['Esme Clast','They draw their homes as mirages now, then as houses, side by side. I think they understand better than their parents what it took.']]}]},
    after:[['Esme Clast','A mirage is a place that has not decided yet. The refuge decided.']],
    reward:{marks:450,title:'Diarist of the Shimmer Years'}},

  {id:'side:a-well-in-the-market',title:'A Well in the Market',region:'Salt Waste Frontier',
    giver:'pippa_valeglass',requires:['side:the-well-that-followed'],
    lore:'Pippa Valeglass stitched a map of the water stops, and one well followed the stitching into town. Wherever that well is now, other water stops along the stitch have started edging towards the thread.',
    before:[['Pippa Valeglass','The fox flicks its huge ears. Three springs have moved a hand closer to the stitch this month, it says. If they all come to town, the caravans will have nowhere to drink on the road.']],
    steps:[{do:'win',count:3,opponent:'drywell_skink'},{do:'win',count:2,opponent:'compass_slug'},{do:'choose'}],
    choice:{prompt:'The springs follow the thread because it is the only line drawn on the salt. They need a line of their own.',
      options:[
        {id:'stitch-anchors',label:'Stitch a small anchor knot beside each spring on the map',
          after:[['Pippa Valeglass','An anchor knot at every spring. They have stopped moving. The caravans drink where they always did, and the map has a little more embroidery than before.']]},
        {id:'road-thread',label:'Stitch a second thread along the caravan road for them to follow instead',
          after:[['Pippa Valeglass','A second thread down the road. The springs drifted onto it and lined up like lamps. The caravans have never had it so easy.']]}]},
    after:[['Pippa Valeglass','A map should not tell water where to go. But it can ask nicely.']],
    reward:{marks:450,artifact:'H04850'}},

  // Veil Coast.
  {id:'side:a-bunk-made-up',title:'A Bunk Made Up',region:'Veil Coast',
    giver:'skalt_bolt',requires:['side:the-seventh-bunk'],
    lore:'Skalt Bolt built a seventh bunk long enough for his missing wife. Whatever became of the off-cuts, a woman has come up the steps with a sea bag and a sealskin coat that matches his, asking for the long bunk.',
    before:[['Skalt Bolt','It is not her. She looks nothing like her. She says my wife sent her, from a port past the lanterns, to tell me where she is. I do not know whether to believe her.']],
    steps:[{do:'win',count:3,opponent:'mist_hare'},{do:'win',count:2,opponent:'capstan_octopus'},{do:'choose'}],
    choice:{prompt:'The woman carries a letter in his wife’s hand. She is alive, and has a new life far away, and wants him to know she is well.',
      options:[
        {id:'give-bunk',label:'Make up the long bunk for the messenger tonight',
          after:[['Skalt Bolt','The messenger slept in it. In the morning I read the letter again. My wife is well. I will stop building for someone who is not coming. The bunk is for travellers now.']]},
        {id:'write-back',label:'Have Skalt write a reply for the messenger to carry back',
          after:[['Skalt Bolt','I wrote three lines. That I am glad. That I built her a bunk. That she should keep the coat. The messenger took it away with the morning tide.']]}]},
    after:[['Skalt Bolt','A bunk built for someone is a question. I have an answer now.']],
    reward:{marks:450,title:'Carpenter of the Long Bunk'}},

  {id:'side:after-the-ninety-days',title:'After the Ninety Days',region:'Veil Coast',
    giver:'ruth_sandlace',requires:['side:small-enough-for-the-sling'],
    lore:'Ruth Sandlace rocked the eldest sailor through his last ninety days as he grew a year each day. However he spent them, the days are done. His sling hangs empty on Ruth’s hook, and three of the sailors she nursed as babies have come asking about him.',
    before:[['Ruth Sandlace','The otter turns the shell in her fingers. They want to know what he said, at the end. He said a great many things. He was ninety years old in three months.']],
    steps:[{do:'win',count:3,opponent:'pearl_lamprey'},{do:'timed',seconds:55,opponent:'plummet_ray'},{do:'choose'}],
    choice:{prompt:'He left something for the three: a knot each, tied in the sling’s cord, that only sailors would recognise.',
      options:[
        {id:'untie-together',label:'Have the three untie their knots together at the steps',
          after:[['Ruth Sandlace','They untied them and laughed, because each knot was a different joke he used to make. Then they cried. I hung the plain cord back on the hook.']]},
        {id:'keep-tied',label:'Cut each knot free and give it to its sailor, still tied',
          after:[['Ruth Sandlace','Three knots, still tied, in three sea bags. They will untie them when they need to. I think he meant that.']]}]},
    after:[['Ruth Sandlace','I nurse them small and send them out. It is right that one came back small to be sent out again.']],
    reward:{marks:450,title:'Nurse of the Last Sling'}},

  {id:'side:both-ways-through-the-door',title:'Both Ways Through the Door',region:'Veil Coast',
    giver:'elspie_mull',requires:['side:breathing-the-right-way'],
    lore:'Elspie Mull kisses sea air out of sailors who come ashore breathing backwards. Whatever she decided about the boy who breathes with the lantern doors, more sailors have started coming ashore breathing backwards on purpose, to find the open door.',
    before:[['Elspie Mull','A dozen this week. They say the boy taught them on the quay. Some of them cannot stop. I have kissed the sea out of three, and they were furious.']],
    steps:[{do:'win',count:3,opponent:'keelseed'},{do:'win',count:2,opponent:'silhouette_press'},{do:'choose'}],
    choice:{prompt:'The ones who cannot stop need help. The ones who choose it do not want any.',
      options:[
        {id:'ask-first',label:'Have Elspie ask every sailor before she kisses the sea out',
          after:[['Elspie Mull','I ask now. Three in four say leave it. One in four says please. I have stopped being thanked less and started being thanked more.']]},
        {id:'boy-teaches',label:'Have the boy teach the sailors how to stop as well as start',
          after:[['Elspie Mull','He teaches both now, on the quay at low tide. I only see the ones he cannot help. They are fewer every week.']]}]},
    after:[['Elspie Mull','The sea gets into the lungs. Sometimes it is a sickness. Sometimes it is a map.']],
    reward:{marks:450,title:'Nurse Who Asks First'}},

  // Ember Gate.
  {id:'side:a-card-for-the-hundredth-year',title:'A Card for the Hundredth Year',region:'Ember Gate',
    giver:'ferris_noon',requires:['side:one-year-at-a-time'],
    lore:'Ferris Noon carries birthday cards back through the gate one year at a time, and the stack in the old woman’s hand went where it went. One card was missing from that stack, the hundredth, and it has come through the gate on its own.',
    before:[['Ferris Noon','A hundredth birthday card, in her hand, addressed to nobody. The cinders on my cape go cold when I hold it. I think it was written for whoever carried the rest.']],
    steps:[{do:'win',count:3,opponent:'kilnwhistle_runner'},{do:'win',count:2,opponent:'reflection_finch'},{do:'choose'}],
    choice:{prompt:'The card is addressed, when held to the furnace light, to the porter.',
      options:[
        {id:'open-it',label:'Have Ferris open it at the gate',
          after:[['Ferris Noon','It thanks me. A whole page. She knew someone would have to carry them. I put it in my cape, with the cinders. They stay warm now.']]},
        {id:'leave-sealed',label:'Have Ferris keep it sealed',
          after:[['Ferris Noon','I have not opened it. I know what it says. I carry it on every run, and the gate opens a little easier.']]}]},
    after:[['Ferris Noon','A porter carries what other people send. It is strange to be sent something.']],
    reward:{marks:450,artifact:'H04785'}},

  {id:'side:the-masters-glass',title:'The Master’s Glass',region:'Ember Gate',
    giver:'gorse_waylan',requires:['side:the-tenth-bead-twice'],
    lore:'Gorse Waylan once stamped the tenth bead twice for a registrar’s nephew who could barely stand the heat. Whatever became of the examination or the confession, the nephew’s cracked glass is still in houses across the Gate, and some of it is in windows.',
    before:[['Gorse Waylan','The ram taps the chalk moustache. Forty panes in forty houses. Any of them could fail in a cold snap. The nephew wants to replace them himself. His hands still cannot hold the heat.']],
    steps:[{do:'win',count:3,opponent:'glaze_needle'},{do:'timed',seconds:60,opponent:'vitrifier'},{do:'choose'}],
    choice:{prompt:'The nephew cannot make glass, but he knows which forty houses, and every crack.',
      options:[
        {id:'he-maps',label:'Have him lead the guild to every pane while others pour new glass',
          after:[['Gorse Waylan','He walked us to all forty and named every crack before we saw it. The guild poured. He held the ladders. Nobody fell through a window that winter.']]},
        {id:'gorse-pays',label:'Have Gorse replace the forty panes at the examiner’s own cost',
          after:[['Gorse Waylan','Forty panes on my own coin. The nephew carried them up every stair. My purse is light. My stamp is honest again.']]}]},
    after:[['Gorse Waylan','A stamp is a promise to everyone who looks through the glass. I broke one. I am mending what I can.']],
    reward:{marks:500,title:'Examiner of Forty Panes'}},

  // Salt Watch.
  {id:'side:five-appeals-at-once',title:'Five Appeals at Once',region:'Salt Watch',
    giver:'olo_bestwick',requires:['side:an-appeal-for-dinner'],
    lore:'Olo Bestwick times his appeals to spoil the captain’s dinner. However the five were heard, one of them was the captain’s own cook, appealing against being made to cook at the Watch for nine years without leave.',
    before:[['Olo Bestwick','The captain upheld the cook’s appeal. The cook left that night. Now nobody cooks at the Watch. The captain has asked me, of all people, to find a new one.']],
    steps:[{do:'win',count:3,opponent:'dune_flask_beetle'},{do:'win',count:2,opponent:'rattle_husk'},{do:'choose'}],
    choice:{prompt:'There are two cooks willing: a caravan cook who wants to be paid well, and a soldier’s widow who wants to be asked properly.',
      options:[
        {id:'caravan-cook',label:'Hire the caravan cook at a good wage',
          after:[['Olo Bestwick','Good food, dear wages, and the captain grumbles over every meal. I have started timing my appeals to spoil his breakfast instead.']]},
        {id:'widow',label:'Have the captain ask the widow himself, properly',
          after:[['Olo Bestwick','He asked, standing, with his hat off. She said yes. The food is plain and the captain eats it all. My appeals are heard over dessert now.']]}]},
    after:[['Olo Bestwick','An appeal is only a way of asking to be heard. I make sure they eat while they listen.']],
    reward:{marks:400,title:'Porter of the Captain’s Table'}},

  {id:'side:the-widows-well',title:'The Widows’ Well',region:'Salt Watch',
    giver:'jannic_bore',requires:['side:shares-sold-to-the-dead'],
    lore:'Jannic Bore sold well shares to the dead and the shares still pay. Whatever he confessed or gave away, the widows who queue at dusk have started running the well among themselves, and they have found a second well under the first.',
    before:[['Jannic Bore','The camel shifts its knotted beard. A second well, it says, deeper. The widows want to sell shares in it. They asked me how. I have never been so ashamed to know something.']],
    steps:[{do:'visit',region:'Salt Watch'},{do:'win',count:3,opponent:'salt_lather_jackal'},{do:'choose'}],
    choice:{prompt:'The widows can sell honest shares to the living, or keep the second well common.',
      options:[
        {id:'honest-shares',label:'Teach them to sell honest shares, every buyer named and living',
          after:[['Jannic Bore','Every share named, every owner breathing. I keep their book, for nothing. It is the first honest ledger I have ever written.']]},
        {id:'common-well',label:'Keep the second well common, open to anyone',
          after:[['Jannic Bore','A common well, no shares, a cup on a chain. The widows guard it. Nobody has gone thirsty at the Watch since.']]}]},
    after:[['Jannic Bore','I sold water to the dead. I am learning to give it to the living.']],
    reward:{marks:450,title:'Clerk of the Widows’ Well'}},
];
