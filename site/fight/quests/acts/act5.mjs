// Act V. The Ninth Stroke.
// The ninth stroke is one bell. Everyone who keeps it hears the same note at
// the same moment, wherever they are on the march, and nobody has found where
// it hangs. The Pit wants it, because the Pit is named for it. The march goes
// looking first, along two strands in either order: the Pit lords who still
// hold the last of the saints' hours, and the great wanderers who heard the
// bell from places that no longer exist. Both lead to the Second Fever and
// then to where the bell hangs. The story finds where the stroke comes from
// and never gives it a second voice. Choices change the scenes that follow and
// never what can be played.
// Floors: [opponent, name, lore, region if not the route's own].

export const act={id:'act-5',name:'The Ninth Stroke',
  lore:'Every lord under the Smothered Kiln has lost its hour except the one the Pit is named for. The ninth stroke is one bell, heard by everyone at once, and nobody knows where it hangs. The Pit has started looking. The march has to find it first.'};

export const known={};

export const routes=[
  {id:'the-ninth-stroke',name:'The Ninth Stroke',region:'Mirror-Salt Waste',requires:['the-last-amen'],
    lore:'The Black Signal keeps its gallery on the Mirror-Salt Waste, where every sound comes back from the salt a little late. Brenz Gloam tunes the late bells there, and he delays the ninth stroke by the length of a vigil word. If anyone knows where the stroke comes from, it is the man who holds it back.',
    hazard:'The salt answers every footstep a moment late. Move on the echo, not the step.',
    before:[['Hesta Lyle','The song is whole again, and the Vigil is singing it on every kiln floor. But at the ninth hour the bricks still warm a little. The Pit is listening for the bell as hard as we are.'],
      ['Ansa Fan','Esh said the Pit was named for it before any of them knelt there. Brenz Gloam holds the stroke back by a vigil word’s length every night. Ask him what he is holding.']],
    floors:[
      ['sable_trine','The Blue Return','Sable Trine can taste rain on a dozen tongues at once. She has tasted the ninth stroke on all of them at the same instant, and she will not say where it fell first.'],
      ['iven_coil','The Lower Gallery','Iven Coil keeps a mouthful of other people’s last words for weddings. One of them is a word somebody said as the ninth stroke rang, and it is the only clue he will not give away.'],
      ['drex_vanta','The Black Stair','Drex Vanta lets the captives count the stairs on the way out. He knows how many stairs there are between the gallery and the stroke, and the number changes every night.'],
      ['brenz_gloam','The Late Bell Tuner','Brenz Gloam has a crescent of smoked glass lodged behind one ear. He delays the ninth stroke by the length of a vigil word, and his sister has been trying to reach the last word since winter.']],
    after:[['Brenz Gloam','I hold the stroke back. I have never seen the bell. Everyone hears it at the same moment, so nobody can follow the sound. But the Pit lords each kept a piece of an hour, and every lost place on the march heard the bell before it was lost. Ask them where it was.'],
      ['Ansa Fan','Two roads, then. The Pit lords who still hold the last of the saints’ hours, and the great wanderers who carry the lost places. Take them in either order.']]},

  // The last hours the Pit still holds.
  {id:'the-answer-beat',name:'The Answer Beat',region:'Hollow Abbey',requires:['the-ninth-stroke'],
    lore:'Elian Toll muffles one beat of the morning rounds. Gorath of the Glove puts a second beat inside it. A widow hears her wedding bells and is back at the instant the tower fell, lifting the last stone at the very moment the wedding starts again.',
    hazard:'The great bell swings low over the nave. Duck on the beat.',
    before:[['Elian Toll','I ring the morning rounds and muffle one beat, so the sick can sleep through it. The Sexton has been ringing inside my silence. I can feel his beat in the rope.']],
    floors:[
      ['ysol_knot','The Silent Test','Ysol tests a new bell rope in silence before he trusts it with a funeral. The rope he is testing tonight rings on its own, twice for every pull.'],
      ['sel_ard','The Matching Slates','Sel sets aside slates that ring on the same note, for a roof above the rehearsal room. Every slate on the Abbey roof is ringing the Sexton’s note tonight.'],
      ['memory_carillonneur','The Six Small Bells','Six small bells hang inside the Carillonneur’s open ribs, each holding a remembered fighting style. One of them holds a wedding.'],
      ['gorath_of_the_glove','The Answer Beat','Gorath of the Glove has a crooked belfry for one shoulder and a huge gloved hand between his knees. His little pink face looks out through a slit in the palm, framed by his inverted halo.']],
    after:[['Elian Toll','The widow lifted the stone and her husband stood up, and the wedding went on without a second beat. My silence is my own again.'],
      ['Gorath of the Glove','I ring inside other people’s bells. I have never rung inside the ninth. It has no inside. It is one beat and nothing else, all the way through.']]},

  {id:'the-bitter-road',name:'The Bitter Road',region:'Salt Waste',requires:['the-answer-beat'],
    lore:'On the salt road a physician traded the last dose for gold. At the toll Mardek Twice Paid lets him buy it back with a tooth. He has spent a century pulling the same molar while the fever climbs in the next room, and Pella Salt hears the root crack whenever her pans come level.',
    hazard:'Salt crust breaks under weight. Step where the caravan stepped.',
    before:[['Pella Salt','I once weighed medicine against gold. My scale balances now only when both pans hold the same tooth. I hear it crack every time. I would like to stop hearing it.']],
    floors:[
      ['yule_appen','The Road Drummer','Yule beats out the true direction for the muleteers. Tonight the drum keeps beating towards the room where the fever is climbing.'],
      ['innis_dove','The Moved Wreck','Innis keeps moving the wreck so the train will steer clear of it. The wreck he moved tonight is the physician’s wagon, and the medicine chest is still locked.'],
      ['coryn_flint','The Hidden Cups','Coryn has left cups along the hidden path for anyone who needs to drink. Every cup on the path is full of medicine, and none of them can be lifted.'],
      ['mardek_twice_paid','The Bitter Road','Mardek Twice Paid walks sideways on stork legs, the same chipped tooth in every socket of his grin. Two dishes hang from the tips of his inverted halo.']],
    after:[['Pella Salt','The physician paid once, with the dose, to the patient. The fever broke. My pans are level and silent.'],
      ['Mardek Twice Paid','I weigh everything. The ninth stroke weighs the same everywhere it falls. Only a thing that has no place can do that. Look for where the light has no place.']]},

  {id:'the-lower-crossing',name:'The Lower Crossing',region:'Dunmire',requires:['the-bitter-road'],
    lore:'Nabroth gives a drowned boatman an hour to row his passengers to shore. Each trip the bank comes a little closer. For forty years he has been close enough to hear his wife calling, and the devil has offered to take Iolan Reed’s acorn in payment for the whole boat.',
    hazard:'Blackwater rises and falls with the oars. Cross on the dry strokes.',
    before:[['Iolan Reed','A child paid her fare with an acorn. I still make the crossing each dusk in case she wants it back. The Lord of the Lower Crossing wants it for a whole boat of drowned. It is not mine to give.']],
    floors:[
      ['lev_mote','The Cracked Scoop','Lev once kept a ferry afloat with his scoop for an entire night. The boat he is bailing tonight has been sinking for forty years, and it is still a handspan from the bank.'],
      ['las_marr','The First Plank','Las tests the first plank with his full weight and the last with just a touch. The last plank of the jetty is in the boatman’s hand.'],
      ['moth_winn_surname_ferryman','The Surname Ferryman','Moth Winn tests kinship by flood duties. He has tested the boatman’s wife on the bank every night for forty years, and she has passed every time.'],
      ['nabroth','The Lower Crossing','Nabroth stands ankle-deep in his own shadow, a broad tar-black ferryman with oak plugs for teeth. His cheeks swell with coins, and his inverted halo is the prow on his chest.']],
    after:[['Iolan Reed','The boat reached the bank. The wife caught the rope. I still have the acorn, and tonight I will make the crossing anyway.'],
      ['Nabroth','I take fares. I tried to take a fare from the ninth stroke once. It was already paid, long ago, by somebody who gave up a whole sun for it.']]},

  {id:'the-burnt-parish',name:'The Burnt Parish',region:'Hearthmere Underways',requires:['the-lower-crossing'],
    lore:'For nineteen winters Bel Surn has saved the ends of Mara Wick’s promises. She lights one for a discharged cooper whose house burned while he was ill. Each time the bell sounds he runs back inside, and she lets him carry his wife all the way to the door before the weight in his arms turns to hot wax.',
    hazard:'Wax runs down the cellar walls. Keep off the soft floor.',
    before:[['Mara Wick','I have burned the same candle for nineteen winters. The wick gets shorter whenever I make a promise at a bedside. The Chandler has been saving the ends.']],
    floors:[
      ['rolm_thaw','The Ice Block','Rolm leaves a small block of ice for the apothecary whenever a burn comes in. Tonight he has carried every block in the cellar towards one burning house, and none of them reach it.'],
      ['porla_jenk','The Listening Bowl','Porla’s clay bowls each keep one sentence. One bowl keeps the cooper’s wife saying his name from the top of the stairs, and Porla will not break it.'],
      ['kessa_dulm','The Iron Keys','Kessa wears a skirt stitched with iron keys and evicted a family at the worst time of year. One of the keys opens the burnt house, and it has gone hot in its stitches.'],
      ['bel_surn','The Burnt Parish','Bel Surn grows candle stubs like teeth along her long red scalp. Her face has run to one side in soft yellow folds, and the points of her inverted halo pierce the wax above her collarbones.']],
    after:[['Mara Wick','The cooper carried his wife out of the door and into the street, and she was still warm. My candle is a little taller tonight.'],
      ['Bel Surn','I burn what the merciful leave over. I tried to light the ninth stroke once. It is not wax. It is the last of a noon somebody kept, and noon does not burn.']]},

  {id:'the-inverted-crown',name:'The Inverted Crown',region:'Graven March',requires:['the-burnt-parish'],
    lore:'Zaroth the Gardener grows the Pit’s halos from filings swept out of Orel Thorn’s grafting room. A quarryman wakes at each toll under the stone that broke his wrist. Zaroth heals the hand around the stone until the fingers grow through it, then asks the man to make the sign of mercy.',
    hazard:'Stones shift on the march walls. Step through where the wall has a gap.',
    before:[['Orel Thorn','My first graft grew round a broken wrist. I still wear it under my cuff to remember what a cure felt like. The Gardener has been sweeping my floor at night.']],
    floors:[
      ['amos_bracken','The Loose Stone','Amos builds one loose stone into every low wall so a hedgehog can get through. Every loose stone on the march has come out tonight and gone to the quarry.'],
      ['eris_holt','The Moved Boundary','Eris knows a boundary stone has moved when the grass on its north face turns brown. Every stone in the quarry has moved one handspan towards the quarryman.'],
      ['perrin_lark','The Space at the End','Perrin leaves a space at the end of every inscription for the living to add something later. On the quarryman’s stone the space is filling itself in, in a hand made of fingers.'],
      ['zaroth_the_gardener','The Inverted Crown','Zaroth the Gardener bows under an orchard of hooked horns. His lower face blooms into five fleshy petals around a human tongue, and his inverted halo takes root in his joined palms.']],
    after:[['Orel Thorn','The stone is off his wrist and the hand is his own, crooked and healed the slow way. He made the sign of mercy because he wanted to.'],
      ['Zaroth the Gardener','I grow halos from what is swept up. I never found a filing of the ninth stroke. Nothing was ever cut from it. It was cast whole, all at once, out of one hour.']]},

  {id:'the-stifled-mass',name:'The Stifled Mass',region:'Hearthmere',requires:['the-inverted-crown'],
    lore:'A discharged singer hears his own mother calling from the second mouth of a mask. He remembers the smoke in the loft and the hour he had to choose between singing the alarm and saving his breath. Sister Orra makes him sing until his lungs split, and Nerin Veil has sewn the mouth shut three times.',
    hazard:'Smoke gathers under the loft. Stay low and breathe in the clear.',
    before:[['Nerin Veil','Behind every linen mask I stitch a second mouth. One has started asking for its mother. I have sewn it shut three times, and it knows the harmony now.']],
    floors:[
      ['orven_tack','The Mute Drummer','Orven beats his warnings silently on two stretched rib membranes, and others feel them through the soles of their feet. Tonight every warning he beats is the alarm the singer did not sing.'],
      ['jeth_bow','The Two Cups','Jeth’s belly has grown into a cracked black vessel with a narrow breathing spout. He sets out two cups at dusk. Tonight the spout is singing.'],
      ['night_physician','The Night Physician','The Night Physician decided the building was the patient and let it teach him treatment. The building has taught him to hold a singer’s breath for him.'],
      ['sister_orra','The Stifled Mass','Sister Orra is tall as a choir loft, a black habit over a white rib cage. Her smooth face has a seam of infant teeth, and her inverted halo cradles a pair of scarlet bellows at her back.']],
    after:[['Nerin Veil','He sang the alarm, and everyone in the loft got out, and his mother answered from the street. The mask has one mouth again.'],
      ['Sister Orra','I make them sing. I could never make the ninth stroke sing. It already sang, once, at the end of the last noon, and it has been holding that one note ever since.']]},

  {id:'empty-rooms',name:'Empty Rooms',region:'Smothered Kiln',requires:['the-stifled-mass'],
    lore:'Orrin Wake once signed a living ward empty. The Long Father teaches other wardens the trick. At the toll each must walk the corridor again, listening to familiar voices behind the doors while a plague cart waits outside. The quicker they sign, the longer he lets them hear the cart on the stones.',
    hazard:'Doors open along the kiln corridor as the cart passes. Keep moving and never look inside.',
    before:[['Orrin Wake','I signed a ward empty while there were people in it. I have been the warden of empty corridors ever since. The Confessor has been teaching my trick to younger wardens, and I would like to unteach it.']],
    floors:[
      ['hobbis_wax','The Seal Tester','Hobbis Wax tests the seals of the Pit, two gold eyes in a scarlet palm. She has found a human fingerprint on every door in the corridor, under the wax, signing it empty.'],
      ['verret_the_slim','The Tower Rubble','Verret the Slim keeps the rubble of fallen towers and changes one stone each time someone lifts it. He has been building a corridor out of it, one door at a time.'],
      ['merrit_knoxall','The Last Breath of Furnaces','Merrit buys the last breath of failing furnaces and keeps it in jars. The jar under his bed has started coughing in the voices behind the doors.'],
      ['the_long_father','Empty Rooms','The Long Father’s black goat muzzle parts down the middle on a kindly old man’s smile. His elbows reach the floor, and he rocks an inverted halo between them on scarlet cords. He was the chief stoker who banked the fires. This is what the Pit made of him.']],
    choice:{prompt:'The corridor is quiet. The Long Father kneels, and for a moment he is only an old stoker with burned hands.',
      options:[
        {id:'thank-the-stoker',label:'Thank the stoker for banking the fires',
          after:[['The Long Father','Nobody ever came back to say it. The halo is heavy. I think I will put it down.']]},
        {id:'make-him-walk',label:'Make him walk the corridor and open every door himself',
          after:[['Orrin Wake','He opened every door, and every room had someone in it, and he said each name aloud. So did I. The corridor has never been so full.']]}]},
    after:[['Orrin Wake','No warden on the march signs a room empty now without opening the door first. That is the whole of the trick unlearned.'],
      ['The Long Father','I stoked the kiln for forty years and I know every sound fire makes. The ninth stroke is not a fire sound. It is a cold sound, from a place where noon stands still. If the wanderers are done, ask the Second Fever.']]},

  // The great wanderers who carry the lost places.
  {id:'the-bell-without-a-tower',name:'The Bell Without a Tower',region:'Graven March',requires:['the-ninth-stroke'],
    lore:'A great bell walks the march on the remembered arms of every ringer crushed when its tower fell. It has heard every bell on the march ring at once, and it is the only bell anyone could mistake for the ninth.',
    hazard:'The ground shakes each time the bell takes a step. Keep your footing between them.',
    before:[['Ansa Fan','Everyone thinks the ninth stroke is this one. It is not. But it has been walking towards the sound for longer than anyone has been listening.']],
    floors:[
      ['olan_vey','The Ruined-Bell Survey','Olan Vey catalogues bells destroyed in the denied war, and he can hear bells before they exist. He has heard the walking bell coming for a hundred years.'],
      ['bram_caul','The Misreported Route','Bram Caul wants to be the hero he thinks Torren was, and he takes tithe money to misreport routes. He has reported the walking bell as a church, and the bell believes him.'],
      ['ropewalker','The Ropewalker','A ringer remembered as callused hands and a length of weather-black rope. It pulls on nothing, and the walking bell answers every pull.'],
      ['bell_without_tower','The Bell Without a Tower','The Bell Without a Tower walks on the remembered arms of every ringer crushed when its tower fell. It is enormous and patient and very tired.']],
    after:[['Ansa Fan','It has stopped walking. It sat down in a field and rang once, for the ringers, and nobody mistook it for the ninth.'],
      ['Olan Vey','It was walking west and south the whole time, towards the salt. Every lost bell on the march has been walking the same way.']]},

  {id:'the-parish-that-walks',name:'The Parish That Walks',region:'Dunmire',requires:['the-bell-without-a-tower'],
    lore:'The drowned parish of Dunmire locks arms around its chapel bell and rises as one many-legged body. It has carried that bell through the mire since the foundations failed, and every ninth hour it stops and listens.',
    hazard:'The parish wades in a wide circle. Keep outside its reach.',
    before:[['Ysra Pell','My brother’s knock answers from beneath Hollow Abbey and from the drowned parish both. The parish stops at the ninth hour. So does he.']],
    floors:[
      ['hilde_briar','The Fever House','Hilde Briar wears a crown of nettles and will only lance a swelling in the hour before the bell. She has lanced nothing for a week, because the parish keeps moving the hour.'],
      ['osa_kemp','The Drowned Teeth','Osa Kemp’s eldest leech spits out drowned teeth when a storm is coming. It has spat out a whole choir’s teeth, all facing the same way.'],
      ['tide_sacristan','The Tide Sacristan','The sacristan refused to put out the chapel lights when blackwater came in. He is still holding the candle up for the parish, and it is still lit.'],
      ['parish_that_walks','The Parish That Walks','The Parish That Walks is a whole drowned congregation with its arms locked round the chapel bell, rising out of the mire as one many-legged body.']],
    choice:{prompt:'The parish has stopped. It is waiting to be told where to set the bell down.',
      options:[
        {id:'set-it-down-here',label:'Set the bell down in the mire and let the parish rest',
          after:[['Ysra Pell','They set it down and let go of each other, one by one. My brother knocked once, gently, and then not again.']]},
        {id:'carry-it-home',label:'Help the parish carry the bell back to its chapel',
          after:[['Ysra Pell','They carried it home to the old foundations and hung it from what was left. It rings at the right hour now, and it is not the ninth.']]}]},
    after:[['Ysra Pell','The parish stopped every ninth hour to listen for the same thing everyone listens for. It always turned its face towards the salt.']]},

  {id:'the-river-that-remembers-backward',name:'The River That Remembers Backward',region:'Sluice Chapel',requires:['the-parish-that-walks'],
    lore:'The estuary below the Sluice Chapel kept too many final reflections and mistook reversal for mercy. It runs uphill at night, carrying the drowned back to the moment before. It remembers the ninth stroke backward, which no one else can.',
    hazard:'The river runs the wrong way in surges. Cross when it slows.',
    before:[['Sister Sile','The chapel water clock runs backward when the river does. Once, only once, it ran back past the ninth stroke, and Tella says it heard the bell before it rang.']],
    floors:[
      ['arda_ducket','The Lower Sluice','Arda opened every gate just far enough when the chapel took her dam. Tonight every gate she opened is closing, the wrong way round.'],
      ['kiva_meade','The Old Singers','Kiva seats the old singers nearest the door so the tune can find its way home. The tune has found its way home backward, and the singers are getting younger.'],
      ['upstream_widow','The Upstream Widow','A widow followed her partner’s reflection upriver after the funeral boat reached the sea. She is still following it, and the river is helping.'],
      ['river_remembers_backward','The River That Remembers Backward','The River That Remembers Backward rises out of the estuary carrying every final reflection it ever kept, mistaking reversal for mercy.']],
    after:[['Sister Sile','The river runs downhill tonight, and the drowned are where they were. Before it settled it gave Tella one thing it remembered: the ninth stroke, heard backward, ends in a noon.']]},

  {id:'the-king-of-ash',name:'The King of Ash',region:'Cinderward',requires:['the-river-that-remembers-backward'],
    lore:'The King of Ash Without a Country carries legal endings for destroyed places. His ash crown holds one surviving citizen from each lost place, all awake, none agreeing on his right to rule. Every one of them heard the ninth stroke on the day their place was lost.',
    hazard:'Ash drifts in from the dead furnaces. Keep to the swept stones.',
    before:[['Mayor Sile Rusk','Cinderward elected me by its chimneys, to end inherited loss. The King of Ash says he speaks for the places that cannot. Eri Cinderglass says he does not speak for hers.']],
    floors:[
      ['eri_cinderglass_descendant_in_dispute','The Descendant in Dispute','Eri Cinderglass contests the King’s right to speak for extinct places. She is living proof that one of them is not extinct, and the King would like her to stop being proof.'],
      ['orris_pale','The Ash Examiner','Orris Pale identifies bodies burned into foundry slag, and he cannot always tell their memories from his own. Every memory in the King’s crown remembers the same bell.'],
      ['teth_varo','The Royal Prohibitions','Teth Varo keeps the old royal orders, and he wrote the order that sealed Cinderward. He has one more order in his case, sealed, about the ninth stroke.'],
      ['king_ash_without_country','The King of Ash','The King of Ash Without a Country wears a crown of ash with one awake citizen of every lost place inside it, arguing.']],
    choice:{prompt:'The crown lies open. Every citizen inside it is waiting to be asked.',
      options:[
        {id:'ask-the-crown',label:'Let every citizen in the crown speak for their own place',
          after:[['Eri Cinderglass','They spoke one at a time, each for their own place, and nobody spoke for anyone else. The King listened. He looked relieved.']]},
        {id:'keep-the-custodian',label:'Leave the King as custodian, and give each place the right to refuse him',
          after:[['Mayor Sile Rusk','He keeps the endings, and every lost place can tell him no. Mine already has. He thanked it.']]}]},
    after:[['Teth Varo','The sealed order says the bell was cast at the White Meridian, in the old world, and that no crown may ever ring it. I wrote the other orders. I did not write that one.']]},

  {id:'thirteen-throats',name:'Thirteen Throats',region:'Gloamharbor',requires:['the-king-of-ash'],
    lore:'The Prince of Thirteen Throats has come to Gloamharbor to sell surrendered voices on the harbour wall. Twelve of his throats are stolen. The thirteenth belongs to the vanished sun, and it knows the last word that was said at the last noon.',
    hazard:'Storm lamps swing on the harbour wall. Keep in their light.',
    before:[['Sava Quiet','I counted his voices at the Parliament. Twelve refused. The thirteenth never spoke. I think it was waiting for someone to ask it a question it could answer.']],
    floors:[
      ['faron_lusk','The Quay Tunes','Faron sings a different tune for each quay so the unloaded sacks never get mixed up. The Prince has bought every one of his tunes, and the sacks are going to the wrong ships.'],
      ['tess_drail','The Hidden Split','Tess finds hidden splits by tapping the hull. She has tapped the Prince, and there is a split in him, low down, where a thirteenth voice is coming out.'],
      ['enna_hake','The Warm Stones','Enna puts warm stones in her satchel before she answers a night call. She has been called to the harbour wall to deliver a voice, and the stones have gone cold.'],
      ['prince_thirteen_throats','Thirteen Throats','The Prince of Thirteen Throats speaks in twelve stolen voices at once. The thirteenth throat is silent, and it is older than the dimming.']],
    after:[['Sava Quiet','The twelve voices went home to their owners. The thirteenth spoke once, in the voice of a sun that is not there. It said: I gave my last noon to the bell, so that somebody would always hear it.'],
      ['The Prince of Thirteen Throats','There. Now you know as much as I do. It has never done me any good.']]},

  {id:'nine-masks',name:'Nine Masks',region:'Warden Reed',requires:['thirteen-throats'],
    lore:'Veksa of the Nine Masks wears nine masks, each remembering a different bargain with the drowned, because none of them trust the others. One of the masks remembers a bargain struck on the ninth stroke, and the other eight have been trying to steal it.',
    hazard:'Rushlights gutter along the fen path. Keep to the lit side.',
    before:[['Nima Reed','I replace the coven’s charms with harmless ones. Veksa’s masks do not trust each other, which means each of them will tell you what the others are hiding.']],
    floors:[
      ['petra_doff','The Word Sieve','Petra strains the lamp oil for names that fell into it. Tonight the sieve has caught nine names, and all of them are Veksa.'],
      ['wendell_vick','The Intact Seals','Wendell found six intact letters that should not have survived. The seventh is a bargain sealed on the ninth stroke, and its wax is still warm.'],
      ['matty_wickes','The Lamp Filler','Matty measures the oil after each delivery. Nine lamps on the post have been burning a different oil each, and he cannot tell which mask filled them.'],
      ['veksa_nine_masks','Nine Masks','Veksa of the Nine Masks wears all nine at once, because none of them trust the others.']],
    after:[['Nima Reed','The ninth mask came off by itself. Its bargain was with nobody: it promised to listen for the ninth stroke on the salt and never to ring it. It kept the promise.']]},

  {id:'the-house-that-cares',name:'The House That Cares',region:'Hearthmere',requires:['nine-masks'],
    lore:'When quarantine ended, the shuttered ward refused discharge and took its routines into the street. The House That Cares makes its rounds at every hour, and at the ninth it closes all its shutters and listens.',
    hazard:'Shutters slam along the street on the hour. Keep clear of the windows.',
    before:[['Sister Calve','I treat the angelic and the altered alike. The House is the only patient I have never been able to discharge. It still thinks it is keeping people safe.']],
    floors:[
      ['sheet_orderly','The Sheet Orderly','The final orderly kept doing rounds after every ward bell was sealed. He is doing them in the street now, and he has given every passer-by a bed.'],
      ['wax_nurse','The Wax Nurse','A caregiver promised that no patient would die cold, and the ward took the promise literally. Every bed in the street is warm, and nobody can get up.'],
      ['matron_empty_beds','The Matron of Empty Beds','The Matron marked every patient discharged after death and can no longer accept an occupied bed. She is very confused by the street.'],
      ['house_that_cares','The House That Cares','The House That Cares is a whole shuttered ward walking its rounds through the streets of Hearthmere, refusing to be discharged.']],
    after:[['Sister Calve','The House went home and opened its shutters and let everyone out. Then it asked to be discharged itself. I signed the slip.'],
      ['Sister Calve','At the ninth hour it always turned its shutters south and west, towards the salt. It said that was where the last patient of the old world was.']]},

  {id:'destination-erased',name:'Destination Erased',region:'Salt Waste Frontier',requires:['the-house-that-cares'],
    lore:'Officials sent a convoy to a refuge on the salt frontier, then removed the refuge from every map. Destination Erased is what the road became. It has been carrying the convoy towards a place that is not there ever since, and the place is the closest to the bell anyone has ever come.',
    hazard:'The road forgets itself in places. Walk where the ground remembers.',
    before:[['Vellin the Unwritten','My maps erase places after I leave. I did not erase this one. Somebody else did, and the road has been angry about it for a hundred years.']],
    floors:[
      ['pavo_silt','The Forgotten Wells','Pavo lowers a weighted string into wells the maps have forgotten. One well on the erased road has no bottom, and the string comes up cold.'],
      ['uma_serr','The Night-Road Guide','Uma guides travellers free if they teach her something. The convoy taught her the way to the refuge, and she has been trying to walk it ever since.'],
      ['esme_clast','The Mirage Diarist','Esme draws every mirage twice, once when it appears and once when it is gone. She has drawn the refuge a thousand times, and it was never a mirage.'],
      ['destination_erased','Destination Erased','Destination Erased is a road that was sent somewhere and then told the somewhere was never there.']],
    choice:{prompt:'The road can see the refuge again. It is a small walled place with a dial field, half a day short of the White Meridian.',
      options:[
        {id:'put-it-back-on-the-map',label:'Put the refuge back on every map',
          after:[['Vellin the Unwritten','It is on every map now, including mine, and it stays when I leave. The convoy arrived. They are tired, and they are home.']]},
        {id:'let-the-road-arrive',label:'Let the road arrive, and leave the maps as they are',
          after:[['Vellin the Unwritten','The road arrived and lay down. Nobody else can find the refuge. The people in it say that suits them very well.']]}]},
    after:[['Vellin the Unwritten','From the refuge wall you can see the White Meridian, and the socket where the great gnomon used to stand. At the ninth hour the socket hums.']]},

  {id:'the-second-fever-returns',name:'The Second Fever Returns',region:'Hollow Abbey',requires:['empty-rooms','destination-erased'],
    lore:'In the Ninth Dimming a bell answered beneath Hollow Abbey. Vathriel lay under the travelling ward with his mouth to a floorboard and learned what the saints do with a fever. Now he steals names from the discharge book and gives the illness back at every answering toll. He was driven out of the ward once. Tonight the fever is back under the boards, and it has brought a choirmaster to keep its tempo.',
    hazard:'The ward floor heats and cools with the fever. Cross on the cool boards.',
    before:[['Vesper Cant','I can hear a man begging me to cool his pillow. His grave is nineteen miles behind the ward. The Prince of the Second Fever has come back to the Abbey, and he is listening at the floor again.']],
    floors:[
      ['avice_carrow','The Night Orderly','Avice saw Vesper move between both sleepers without waking either. Tonight she sees the floorboards moving between the beds, listening.'],
      ['maisy_kepp','The Warm Pillowcase','Maisy carried eleven clean pillowcases to the beds, and one came back warm. Tonight all eleven are warm, and they are begging.'],
      ['fenn_docket','The Double Booking','Fenn booked the warm bed twice to see who would complain. Vathriel has booked every bed in the ward twice, once for the patient and once for the fever.'],
      ['choirmaster_without_lungs','The Second Fever Returns','The Choirmaster Without Lungs is a conducting shadow that steals breath from anything that follows its tempo. Vathriel has set it over the ward, and every patient is breathing in time with the fever.']],
    after:[['Vesper Cant','The pillows are cool. The man nineteen miles behind the ward has stopped begging.'],
      ['Vathriel','The saints have driven me out of this ward before. I lay with my mouth to the floor and heard the bell answer. It was an echo, coming the long way round, under the march, from the salt. The bell itself is at the White Meridian. I was going to take it. Go on, then. You are going to anyway.']]},

  {id:'where-it-hangs',name:'Where It Hangs',region:'White Meridian',requires:['the-second-fever-returns'],
    lore:'The great noon gnomon of the White Meridian once cast no shadow at all, and the dial-wardens pulled it out before anyone could ask why. Under the socket where it stood is a shaft, and at the bottom of the shaft the ninth stroke hangs: the last noon of the old sun, cast into a bell when the old world took its sun apart, so that somebody would always hear it.',
    hazard:'The noon light falls straight down the shaft. Stand in your own shadow.',
    before:[['Brenz Gloam','I have held this stroke back by the length of a vigil word every night of my life, and I have never once seen the bell. My sister has been trying to reach the last word since winter. It is down there.'],
      ['Hesta Lyle','The whole Vigil is singing on the kiln floor, every line. Whatever you find, we are listening.']],
    floors:[
      ['nara_shale','The Hollow Slab','Nara can hear a hollow in a salt slab big enough to shelter a lizard. She has heard a hollow under the dial field big enough to shelter a noon.'],
      ['rik_vial','The Dew Trap','Rik leaves his best dew trap for the smallest camp. The trap he set over the socket fills every night at the ninth hour, with water that tastes of daylight.'],
      ['gannet_olvey','The Lost Tack','Gannet keeps the tack of lost caravans. One harness has no caravan at all. It was made to lower something very heavy down a shaft, a long time ago.'],
      ['sahr_the_red','Where It Hangs','Sahr the Red unfolds four ink-stained arms beside the bell, his lower eyelids trailing to the ground in strips of parchment. The Scrivener of Open Wounds has come to write the ninth stroke a second voice, and he has brought the Pit’s whole court to hear it.']],
    choice:{prompt:'The bell hangs in the shaft, plain and dark and very old. It is not ringing. It is waiting for the ninth hour, the way it always has.',
      options:[
        {id:'keep-the-watch',label:'Leave it hanging, and let the Vigil keep its watch',
          after:[['Hesta Lyle','It rang at the ninth hour, one note, and everyone heard it at once. The Vigil sang the next line. The bricks stayed cold. They will stay cold as long as someone is listening.']]},
        {id:'let-it-ring-out',label:'Let it ring its one note all the way out, once, for everyone',
          after:[['Brenz Gloam','I did not hold it back. It rang out the whole of the last noon, once, and every shadow on the march stood straight under its owner for the length of it. Then it was quiet. It will ring again tomorrow, the same note.']]},
        {id:'tell-nobody',label:'Seal the shaft, and tell nobody where it hangs',
          after:[['Brenz Gloam','The shaft is sealed and the gnomon is back in its socket. Everyone will still hear the stroke at the same moment. Only we will know where it comes from.']]}]},
    after:[['Brenz Gloam','My sister reached the last word. It was the sun’s. She will not tell me what it was, and I find I do not need to know.'],
      ['Ansa Fan','One bell, one voice, heard by everyone at once. Nobody gave it a second, and nobody ever will. The march is still dark, and it is still kept. That was always the work.']]},
];
