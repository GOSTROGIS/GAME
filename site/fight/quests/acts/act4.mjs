// Act IV. The Silent Watch.
// While the light was argued over, nobody watched the dark. Hesta Lyle
// misses a line of the song with no end, the kiln floor warms, and the march
// learns that every Pit lord under the Smothered Kiln feeds on something a
// saint of the procession left behind. Two strands of torments, either order,
// meet at Esh of the Last Word. Choices change the scenes that follow and
// never what can be played.
// Floors: [opponent, name, lore, region if not the route's own].

export const act={id:'act-4',name:'The Silent Watch',
  lore:'The Vigil of Cold Ash has kept the Pit of the Ninth Hour down with attention for longer than anyone can count. One night the song with no end misses a line. The kiln floor warms, and the march goes down to find out what the Pit has been feeding on.'};

export const known={};

const climaxes=['the-blank-page','unsent-letters','the-returned-shadow','the-kept-light'];

export const routes=[
  {id:'the-silent-watch',name:'The Silent Watch',region:'Smothered Kiln',requires:['a-sun-small-enough'],any:climaxes,need:3,
    lore:'Watchers sleep in turns on the kiln floor of the Vigil of Cold Ash, and Hesta Lyle sings one line of a song with no end at each change of watch. Tonight she opened her mouth and the line was not there. The bricks are warm under every blanket.',
    hazard:'The kiln floor heats in patches. Keep to the bricks still grey with ash.',
    before:[['Hesta Lyle','I have sung that song since before my mother died, one line at each change of watch. Tonight I reached for the next line and something below me sang it first. Call for ash. Call for every cart there is.'],
      ['Luthra Sift','The crack under my wedding quilt is reciting its vows again. It has never been this loud. Whatever took her line is close enough to hear us breathe.']],
    floors:[
      ['dissy_elder','The Failed Blankets','Dissy fails her own blankets at inspection so the night crew can take them home. Tonight she has failed every blanket on the floor, because each one is warm from underneath.'],
      ['brammel_bow','The Rejected Goods','Brammel keeps what the Vigil refuses, and once found a whole family asleep inside a folded blanket. He has folded every sleeper on the floor away from the heat, and he will not let anyone unfold them.'],
      ['luthra_sift','The Reciting Crack','Luthra is the first blanket keeper. Her wedding quilt covers the crack through which the kiln recites its vows. She is pressing it down with her whole weight and cannot lift a hand to fight fairly.'],
      ['sut_the_underclerk','The Receiver of Rolls','Sut the Underclerk has come up through the warm bricks with a wet quill growing from his chin. He signed for the line Hesta lost, the way he once signed for Esh’s parcel, and he is here to collect the next one.']],
    after:[['Hesta Lyle','He had my line folded in his receipt book. I have it back, and the floor is cooling. But there were other lines in that book, and none of them were mine.'],
      ['Ansa Fan','They were ours. Every saint in the procession left something behind on purpose: a stitch, a handspan, a held stroke. The Pit has been keeping them. The Vigil has a stone that listens down. Start there.']]},

  {id:'the-listening-stone',name:'The Listening Stone',region:'Smothered Kiln',requires:['the-silent-watch'],
    lore:'Mareth’s Listening Stone lies in the floor of the Vigil Dormitory under the lamp that is never put out. Every new watcher puts an ear to it before signing the roll. Tonight the stone is not quiet, and the voice under it is kind.',
    hazard:'The lamp above the stone sways and the shadows swing with it. Stay inside the circle of light.',
    before:[['Hesta Lyle','Put your ear to the stone. Everyone does, before they sign. What you hear tells you whether you can keep a watch. Tonight I could not make myself listen.']],
    floors:[
      ['keir_tingle','The Sleepless Groom','Keir whispers corrections to Luthra’s vows through the boards at dawn. He has heard a second voice correcting his corrections, and he will not let anyone near the stone until he knows whose it is.'],
      ['tolla_rusk','The Hottest Graves','Tolla marks the hottest graves with parsley and keeps her flock away from them. Tonight the parsley runs in a line straight to the dormitory door.'],
      ['amon_pleat','The Last Tenant','Amon cards wool from sheep that graze the grave terrace, and it smells of the last tenant. The wool he carded tonight smells of a stoker.'],
      ['old_varkel','The Porter of Shoes','Old Varkel comes up through the stone in split carpet slippers over black hooves. He keeps the wrong pairs of shoes together so nobody can walk out, and he has carried a message up for the watchers in a voice that is not his.']],
    after:[['The Long Father','You hear me through the stone, as every watcher does before they sign. I was the kiln’s chief stoker. I banked the fires so the others could run, and nobody came back to say thank you. Down here we keep what the merciful leave behind, and we make it last.'],
      ['Ansa Fan','Two roads down, then. The Pit lords who hold the hospice’s small mercies, and the ones who hold its larger ones. Take them in either order. I will be at the bottom.']]},

  // Strand of the small mercies.
  {id:'the-starving-table',name:'The Starving Table',region:'Hearthmere',requires:['the-listening-stone'],
    lore:'Grandmother Grell sets places for the families who divided a last crust in the lean winter. At the toll each diner must choose who will eat, and for one hour the chosen mouth feels all the hunger of the table. Mother Tallow tasted a bowl sent up from below.',
    hazard:'Plates slide along the long table with each toll. Step between them, never onto them.',
    before:[['Mother Tallow','I taste every patient’s broth. I tasted a bowl that came up from the Pit and spent the night trying to feed my reflection. The salt on my tongue has grown two small wings. They are flying me towards her table.']],
    floors:[
      ['noam_flint','The White Thumbprint','Noam lets a family out of fuel borrow one sack marked with his white thumbprint. Every sack he has lent this winter came back empty, and every family swears it never lit them.'],
      ['mira_croft','The First Taste','Mira lends seed on a promise and only asks to taste the first thing that grows. Something has grown at the table below, and she has already tasted it.'],
      ['dorra_clack','The Keeper of the Count','Dorra puts a smooth stone aside for every mouth missing from a house. Her pile has started to grow by itself, one stone for each diner at Grell’s table.'],
      ['grandmother_grell','The Starving Table','Grandmother Grell spreads her vast yellow apron over a belly full of moving elbows. A crown of gnawed spoons sits on her fox face, and her inverted halo turns beneath her chin like a serving tray.']],
    after:[['Mother Tallow','The table is cleared. Every family at it ate tonight, all of them, nobody chosen. I fed my reflection at last. It said thank you.'],
      ['Ansa Fan','Aurel Seam is waiting at the Abbey. Someone has been stealing the room he leaves in the shrouds.']]},

  {id:'the-close-grave',name:'The Close Grave',region:'Hollow Abbey',requires:['the-starving-table'],
    lore:'Aurel Seam leaves a handspan of room in every shroud. Vesca Shortcloth steals that handspan. A woman buried in error wakes at each toll with exactly enough cloth to raise a hand and scratch a word into the lid.',
    hazard:'Burial cloth unrolls across the floor. Cross where it lies flat.',
    before:[['Aurel Seam','The Order charges me for the missing linen. I pay it gladly. A handspan is the room it takes to knock. Somebody has been taking it back out after I have gone.']],
    floors:[
      ['dara_quin','The Eighth Stone','Dara restored the names on seven worn stones and left an eighth blank at a family’s request. A name has started scratching itself onto the eighth from below.'],
      ['lys_buckle','One Shoe from Every Pair','Lys sends one shoe from every pair to the grave cart. The shoes she kept have all turned to face the same grave.'],
      ['enid_cosh','The Wax Print','Enid wraps the hospice parcels, and the wax print appears after she ties the last knot. Tonight the print is a fingernail, scratching.'],
      ['vesca_shortcloth','The Close Grave','Vesca Shortcloth rests her folded white face on a stack of mourning collars. Her inverted halo hangs between her backward knees, spiked inward like a comb.']],
    choice:{prompt:'The woman buried in error has written her name six thousand times. The lid is open.',
      options:[
        {id:'lift-her-out',label:'Lift her out and give her name back to her',
          after:[['Aurel Seam','She stood up and said her own name aloud. Six thousand and one. I measured her for a coat instead of a shroud.']]},
        {id:'let-her-rest',label:'Give her the whole shroud back and let her rest',
          after:[['Aurel Seam','She asked for the room, not the road. I laid the cloth loose and she folded her hands. The lid does not move any more.']]}]},
    after:[['Aurel Seam','I will keep leaving the handspan. Mercy that the Pit can steal is still mercy. It only needs watching.'],
      ['Ansa Fan','Edda Key has heard someone breathing through her own lock at dawn. Go to Hearthmere.']]},

  {id:'the-homeward-door',name:'The Homeward Door',region:'Hearthmere',requires:['the-close-grave'],
    lore:'A fugitive takes an hour to reach his own front door while the watch gains on him. The Lodger in Brass turns the key from inside. Each toll the man starts one house nearer, and he has spent the whole last hour with his cheek against the wood.',
    hazard:'Doors swing open on their own along the street. Never stand in a doorway when it closes.',
    before:[['Edda Key','I carry the key to every room in the hospice except my own. Someone turns that lock from inside at dawn. I have heard him breathing.']],
    floors:[
      ['mavis_latch','The First Host','Mavis was a doorkeeper whose ribs became hinged wooden shutters. A small pale face watches from behind the slats. She still asks every visitor to knock, and she will not open for anyone who runs.'],
      ['joss_ell','One Pane a Winter','Joss keeps a window waiting for a customer who can only afford one new pane a winter. The customer is the fugitive, and every pane he bought is now on the inside of his own door.'],
      ['fenn_kiver','The Warm Chimney','Fenn knows which closed houses are still occupied by the warmth of their chimney bricks. The fugitive’s house is warm, and nobody has lived in it for a century.'],
      ['the_lodger_in_brass','The Homeward Door','The Lodger in Brass fits his narrow hips between two doorposts, with a brass doorknob for one eye. His inverted halo hangs from his crooked horns like a knocker.']],
    after:[['Edda Key','The door is open. The man walked in and sat down at his own table, and the watch walked straight past the house. My own lock was quiet this morning.'],
      ['Ansa Fan','Iria Lens has found a tear left on her oldest lens. It belongs to a woman at a well. The Glass Witnesses are already standing round it.']]},

  {id:'the-witness-glass',name:'The Witness Glass',region:'Mirror-Salt Waste',requires:['the-homeward-door'],
    lore:'Dol Veyra found a tear left on Iria’s oldest lens. At each toll the woman who shed it stands at the well again, watching her brother sink. This time she sees through his eyes, and she can see her own hand drawing back from the rope.',
    hazard:'Salt panes catch the light and throw it back. Look away from the bright ones.',
    before:[['Iria Lens','I polish my lenses with tears from recovered patients. Through the oldest one every living face looks sick. One tear on it was never dry. It was the Princess, reading it.']],
    floors:[
      ['hira_talc','The Polished Mirror','Hira polishes mirrors on the Waste and wears a round one sewn into her jacket. In the one she is polishing tonight a woman stands at a well and will not look up.'],
      ['yevra_glass','The Seam Witness','Yevra heard a wagoner tap for help from the other side of the glass and traced the rhythm on her wrist. The rhythm on her wrist tonight is a rope, sliding.'],
      ['orxa_null','The Surgeon of Echoes','Orxa takes the pain out of a scream and leaves it in a familiar voice. She has the woman’s scream in a jar, and the voice she put it in is the brother’s.'],
      ['dol_veyra','The Witness Glass','Dol Veyra wears a blindfold of polished horn that reflects the viewer as a corpse. Six lidless eyes weep black oil above it, and her inverted halo swings on brass pivots round her long neck.']],
    after:[['Iria Lens','She saw the whole of it this time: her hand drew back because the rope was burning, not because she let go. Salt does not lie, and neither does a reflection, once you let it finish.'],
      ['Ansa Fan','One small mercy left on this road. Cyr Dial withheld a stroke of noon, and someone is lending it out in pieces.']]},

  {id:'the-unstruck-noon',name:'The Unstruck Noon',region:'Hearthmere',requires:['the-witness-glass'],
    lore:'Cyr Dial kept a girl alive by withholding the last stroke of noon, and her village has eaten breakfast in darkness ever since. The Lord of the Minute lends the withheld stroke out in pieces. A baker condemned at midday has lived the hour before his hanging so often that he can name every bird on the roof.',
    hazard:'Sixty small faces shout the minutes. Move on the silent ones.',
    before:[['Cyr Dial','I held one stroke back and a girl lived. I did not know where a stroke goes when nobody strikes it. It went to the Usurer, and he has been charging interest.']],
    floors:[
      ['halric_penn','The Late Pardon','Halric reads letters aloud at the pump and takes customers walking for private news. He has carried the baker’s pardon every day for a century. It always arrives one minute after noon.'],
      ['owey_rasp','The Mouth of the Queue','Owey’s jaw has divided into nested mouths, and he lets children through first. The queue he is marshalling tonight is the condemned baker’s, and it has not moved in a century.'],
      ['bess_arn','The Squeaking Pump','Bess keeps the squeak in one old pump so a blind neighbour can find it by sound. At noon the pump squeaks sixty times and stops on the last stroke, every day, without water.'],
      ['the_lord_of_the_minute','The Unstruck Noon','The Lord of the Minute stands in a long red robe empty below the waist. Sixty small faces ring his inverted halo, and a forked tongue moves from mouth to mouth as each one screams.']],
    choice:{prompt:'The stroke of noon is back in Cyr’s hands. Striking it ends the baker’s hour. It may also end the girl’s.',
      options:[
        {id:'strike-noon',label:'Strike noon, and trust the girl to the day',
          after:[['Cyr Dial','Noon struck. The baker was pardoned at the last stroke, a century late. The girl is grown, and she ate her lunch in sunlight.']]},
        {id:'keep-the-stroke',label:'Keep the stroke, and give the baker his own hour back',
          after:[['Cyr Dial','I keep the stroke, as I promised her. The baker has his hour now, a whole one, with no rope at the end of it. He is naming the birds for his grandchildren.']]}]},
    after:[['Cyr Dial','A held hour is a debt. I will carry it myself from now on.'],
      ['Ansa Fan','Every small mercy on this road is home. If the larger ones are home as well, come down to the Last Word.']]},

  // Strand of the larger mercies.
  {id:'the-flayed-choir',name:'The Flayed Choir',region:'Hollow Abbey',requires:['the-listening-stone'],
    lore:'Cera Loom unpicks one stitch from her own throat each night to keep speaking. Heth Ninefingers buys the thread. He sews a prisoner’s voice into the back of the friend who betrayed him, and at the toll a new mouth tears open under the friend’s shirt with every word of his confession.',
    hazard:'Threads cross the nave at throat height. Duck, and do not run.',
    before:[['Cera Loom','My thread closes any wound. I pull a stitch from my throat each night so I can go on talking to the patients. I thought the threads were burned. Somebody has been buying them.']],
    floors:[
      ['taney_bell','The Red Stitch','Taney uses one visible red stitch in every repair, so the next darnster can find the old tear. Every curtain in the choir has a red stitch tonight, and none of them are hers.'],
      ['ivo_nesset','The Smallest Pipe','Ivo tunes the smallest pipe first because the abbey mice always answer it. Tonight the smallest pipe answers in a man’s voice, confessing.'],
      ['polly_chimewell','The Swallowed Verse','Polly sings the discharge verse that frees a patient, and she swallowed it when the registrar pointed at her. It is still in her throat, and Heth wants it for his loom.'],
      ['heth_ninefingers','The Flayed Choir','Heth Ninefingers is a crimson hunchback with a tall black loom between his shoulder blades. His grin runs from his left temple to his throat, and a ninth finger turns the inverted halo that serves as his wheel.']],
    after:[['Cera Loom','Every thread he bought is back on my spindle. The friend’s back has closed. The prisoner’s voice is the prisoner’s again, and he has forgiven nobody, which is his right.'],
      ['Ansa Fan','Tomas Vane can still draw one square of clean air on his map, and the Marquis is renting it out. Go to Cinderward.']]},

  {id:'the-sealed-chimney',name:'The Sealed Chimney',region:'Cinderward',requires:['the-flayed-choir'],
    lore:'Avar Smoke rents the last square of clean air on Tomas Vane’s map to a miner who survived a shaft fire. Each toll the man can breathe for an hour while he watches his crew crowd the four edges. Avar has offered him another handspan in exchange for the mapmaker’s name.',
    hazard:'Smoke rolls down the flues in waves. Breathe in the gaps.',
    before:[['Tomas Vane','I map each fever by the way smoke leans. My last clean patch is the size of my daughter’s bed. If the Marquis gets my name, he gets the bed.']],
    floors:[
      ['tove_brail','The Night Listener','Tove holds a saucer of blue enamel to her ear and hears a darkroom full of people taking turns to breathe. One of them counts in the old way, and tonight he has stopped counting.'],
      ['keir_cobb','The Ember Porter','Keir stops halfway up the hill to warm the hands of whoever is waiting by the wall. The hands waiting tonight are a mining crew’s, and they are cold as a shaft.'],
      ['adra_pinch','The Violet Line','Adra painted a violet line beyond the last number on the gauge, for a pressure she felt in her chest. The needle is on the violet line and climbing.'],
      ['avar_smoke','The Sealed Chimney','Avar Smoke wears two flues on his shoulders like square horns. Soot rolls across his face in place of eyes, and his inverted halo hangs on his back with a single white shirt out to dry.']],
    after:[['Tomas Vane','The miner breathed with his crew all round him, not at the edges. The square is mine again. I have drawn it a little wider.'],
      ['Ansa Fan','Dane Crook has stopped counting the heads of his flock. The Baron of the Fold Below has been counting them for him.']]},

  {id:'the-fold-below',name:'The Fold Below',region:'Graven March',requires:['the-sealed-chimney'],
    lore:'Dane Crook knows the voices of his flock. Orrabas knows which names the Order has struck off. Every toll the Baron calls a dead shepherd back to the snowdrift where he lost his flock, and the sheep answer with the voices of his neighbours.',
    hazard:'Snow slides off the drifts in sheets. Stay on the windward slope.',
    before:[['Dane Crook','My flock gets larger after a burial. I know the voices. I stopped counting the heads because I did not want to know which ones were missing. The Baron counts them.']],
    floors:[
      ['rhea_oat','The Lost Fleece','Rhea can pick a lamb out of a flock by the feel of the wool it lost last spring. Every fleece in the drift tonight feels like a neighbour’s coat.'],
      ['jana_vetch','The Calling Pitch','Jana recognises stray dogs by the pitch that makes each one look up. The sheepdogs in the drift look up at every pitch she has, and none of them comes.'],
      ['iben_rusk','The Unmourned Patch','Iben keeps one patch of the graveyard for vegetables nobody is expected to mourn. The snow over it has drifted into the shape of a fold.'],
      ['orrabas','The Fold Below','Orrabas walks on two enormous knuckles under a split goat skull. His broad human mouth is full of grass, and his inverted halo is threaded through his nose like a bull ring.']],
    after:[['Dane Crook','I counted them myself. Every head, every voice, the shepherd’s too. The ones the Order struck off are back on my list, and my list is the one the flock answers to.'],
      ['Ansa Fan','One larger mercy left. Sister Sile’s basin, and the one patient it never remembered.']]},

  {id:'the-drowning-font',name:'The Drowning Font',region:'Sluice Chapel',requires:['the-fold-below'],
    lore:'Mother Ossua wants the name of the one patient who left no memory in Sister Sile’s basin. She keeps the other patients in her font, in the hour the sluice gave way. One woman breaks the surface each evening, and Ossua holds a dry towel just beyond her hands and asks her to guess a name.',
    hazard:'The sluice gates open and close on the chapel tide. Cross when the water draws back.',
    before:[['Sister Sile','My extra hands cup the basin even in sleep. Every patient leaves something in the water when I wash them, a little of who they were. One left nothing at all. The Abbess has been asking everyone else who it was.']],
    floors:[
      ['tella_pave','The Water Clock','Tella times coughs against the rise of the water and keeps the tally under her tongue. The clock has risen to the hour the sluice gave way and will not go past it.'],
      ['anka_mire','The First Note','Anka struck the forbidden hymn from the book but left its first note on the hinge. The hinge is singing the second note tonight, and the water is rising to meet it.'],
      ['len_hodges','The Rest Day Door','Len forgets to oil the door every rest day so it can sing. Tonight every door in the chapel is singing, and every one of them opens onto the font.'],
      ['mother_ossua','The Drowning Font','Mother Ossua is a squat horned nun with a baptismal font fused to her hips and frost along her sea-green gums. Nine wet braids pass through her inverted halo beneath the bowl.']],
    choice:{prompt:'The woman at the surface reaches for the towel. Ossua asks one last time for the name.',
      options:[
        {id:'give-her-the-towel',label:'Give the woman the towel, and leave the name unknown',
          after:[['Sister Sile','She dried her face on the chapel step. The patient with no memory stays nameless. That was always their choice, and I washed them anyway.']]},
        {id:'ask-the-basin',label:'Ask the basin to say the name, once, to the woman alone',
          after:[['Sister Sile','The basin told her, and she smiled, and she has told nobody else. The Abbess will never know it. Neither will I.']]}]},
    after:[['Sister Sile','The font is empty. Every patient she kept has climbed out of that hour and gone home wet and laughing.'],
      ['Ansa Fan','Every larger mercy on this road is home. If the smaller ones are home as well, come down to the Last Word. Esh has my fan.']]},

  {id:'the-last-amen',name:'The Last Word',region:'Smothered Kiln',requires:['the-unstruck-noon','the-drowning-font'],
    lore:'The stolen discharge roll reached Esh of the Last Word in the Smothered Kiln the morning after the Ninth Dimming. He pleads each name before the Pit in the dying person’s own breath, and at every answering toll their worst hour begins again. Ansa Fan has found a loose fold in his fan.',
    hazard:'The great paper fan opens and closes across the court. Move when it is shut.',
    before:[['Ansa Fan','I fold the last breath of each patient into a paper fan. Esh took the roll and made his own fan out of it. There is a loose fold. A living witness could breathe a different ending into it. The march has done it before, out on the roads.'],
      ['Hesta Lyle','The song is back on the kiln floor above you. We will keep singing while you are down here. Do not let him answer at the toll.']],
    floors:[
      ['missus_dread','The Court Silk','Missus Dread keeps the court silk of the Pit and has a throat of blue glass. She cut a tongue from the wrapping of Esh’s parcel, and it is still speaking.'],
      ['pith_adder','The Errand Imp','Pith Adder heard the cut tongue say his old name and carried it straight to the cooling pit. He wants to know what his name was. He will not ask politely.'],
      ['garn_of_the_quench','The Speaking Tongue','Garn of the Quench is the kiln warden, one white eye boiling under a heavy lid. He put the speaking tongue in his own mouth, and now it pleads for him.'],
      ['esh_of_the_last_amen','The Last Word','Esh of the Last Word is a spare, wingless devil in a black court gown, three lips pressed together under his thumb. His inverted halo spreads behind his shoulders into the ribs of a great paper fan made of the stolen discharge roll.']],
    choice:{prompt:'The fan lies open on the floor of the court. Every name on the stolen roll is in its folds.',
      options:[
        {id:'breathe-new-endings',label:'Breathe a new ending into every fold yourself',
          after:[['Ansa Fan','You breathed until the fan stopped moving. Every patient on the roll has a better last hour now, one the march gave them. Some will thank you. Some will wish it had been their own.']]},
        {id:'let-each-name-breathe',label:'Open the loose fold and let each name breathe its own ending',
          after:[['Ansa Fan','They chose their own endings. Not all of them are kind, and not all of them are brave. All of them are theirs.']]},
        {id:'close-the-fan',label:'Fold the fan shut and give it back to Ansa to keep',
          after:[['Ansa Fan','The fan is mine again and it is closed. Nobody pleads in their own breath any more. I will open it only to fold in new breaths, the way it was meant.']]}]},
    after:[['Esh of the Last Word','You have taken every hour we were keeping. All but one. The Pit was named for it before any of us knelt here.'],
      ['Ansa Fan','The ninth stroke. One bell, and nobody knows where it hangs. Every lord under the kiln has lost its hour except that one, and the Pit has started looking for the bell.']]},
];
