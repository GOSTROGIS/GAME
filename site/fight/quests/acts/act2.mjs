// Act II. The Four Roads.
// The stolen discharge roll went down to the Kiln, and Esh pleads every name
// on it. Ansa Fan has found a loose fold in one of her fans: a living witness
// can breathe a different ending into it. Four roads leave Hollow Abbey, each
// with somebody on the roll. Every road opens after The Last Bed. Each one
// splits into two forks that rejoin at a climax; the fork not taken stays
// open, so nothing on a road can be missed.
// Floors: [opponent, name, lore, region if not the route's own].

export const act={id:'act-2',name:'The Four Roads',
  lore:'Ansa Fan has found a loose fold in her fan. A living witness can breathe a different ending into it. Four roads leave Hollow Abbey, and every one of them has somebody on the stolen roll.'};

export const known={};

// The Road of the Roll: Hearthmere, the Underways, Warden Reed and Dunmire.
// The register against the unregistered, the saint the Roll wanted, and the
// page a clerk left blank for her own daughter.
const roll=[
  {id:'the-blank-line',name:'The Blank Line',region:'Hearthmere',requires:['the-last-bed'],road:'roll',
    lore:'The first name on the stolen roll has no line on any slate in the registry vault. Maela Voss says that is not a clerk’s mistake. Somebody made room on purpose.',
    hazard:'Tally slates drop from the vault racks in rows. Step between them before they shatter.',
    before:[['Ansa Fan','The first witness on the roll was discharged by the pearl hospice and entered by nobody. Hearthmere has a line for every soul. Find out why it has none for her.'],
      ['Maela Voss','I keep six names under my gloves that the Ledger says never lived. If yours is a seventh, I will know her before the clerks do.']],
    floors:[
      ['ledger_crawler','A Line Large Enough','The crawler drags a municipal ledger chained through its ribs. It has been looking for a blank line big enough to climb into, and tonight it smells one.'],
      ['wicket_eater','The Waiting List','The last clerk swallowed the waiting list before the archive burned. The witness was on it, three places from the front.'],
      ['redaction_warden','Twelve Reports','The censors erased a guard from twelve reports until only the duty remained. The duty stands at the vault door and will not let a missing name past.'],
      ['smoke_notary','The Certificate the Fire Believed','The notary signed his own cremation certificate and the fire believed him. He keeps the stamp that made the witness disappear from the slates.']],
    after:[['Maela Voss','She was never struck out. She was never entered. A clerk left a page blank for her own daughter, and the witness on your roll is that daughter.'],
      ['Ansa Fan','Then two kinds of people will want her. The Roll, which can make her real by writing her down. And the Unentered, who have been hunting that page for years.'],
      ['Maela Voss','Walk with whichever you trust. The other road will still be there in the morning.']]},

  // Fork A: with the Roll.
  {id:'registry-vault',name:'The Registry Vault',region:'Hearthmere',requires:['the-blank-line'],road:'roll',fork:'roll',
    lore:'The Hearthmere Roll keeps a slate for every soul in the vault under the Seven Towers. To find who left a page blank, you have to be let in among the people who weigh the city’s bread.',
    hazard:'The flour scale tips on a slow count. Stand on the light side when it falls.',
    before:[['Avren Doss','I audit rations. I can tell you who eats and who is written down. They are not the same list, and I have kept them apart on purpose.']],
    floors:[
      ['avren_doss','Two Fractions','Avren alters ration fractions so two unregistered households are fed. Prove to him you will not take the fractions back to the Ledger.'],
      ['marda_fennel','Her Husband’s Share','Marda weighs the unclaimed flour at dusk and finds exactly her dead husband’s share. She knows the clerk who left the page blank. They weighed together.'],
      ['lewin_spall','One Loaf in Ten','Lewin filed the teeth off the tally wheel so a loaf in ten goes free. The clerk’s daughter has eaten the tenth loaf every week of her life.'],
      ['pyre_bailiff','The Fuel Tax','The old crematory’s collector still demands the fuel tax from every living hearth. He has an entry for the blank page: one hearth, unpaid since the night she was born.']],
    after:[['Marda Fennel','Her name was Ilde Marrow. She left her girl’s page blank so the Roll could never send her anywhere. Not to the mill, not to the muster, not to a ward.'],
      ['Avren Doss','The Roll will want the page now. A blank line is a debt it never collected.']]},

  {id:'saint-the-roll-wanted',name:'The Saint the Roll Wanted',region:'Hearthmere Underways',requires:['registry-vault'],road:'roll',fork:'roll',
    lore:'Hearthmere’s cathedral has sent a clerk below to register Saint Ossian, who carried forty children out of the flooded drains and did not come out of the forty-first trip. The drainmen and lamp-wardens will not let him be entered.',
    hazard:'Floodwater rises in the drain each time the lamps gutter. Climb to the next ribbon before it reaches you.',
    before:[['Neve Wren','Ossian is ours. The Roll never wrote down one of the forty. If the cathedral enters him now, the forty become the cathedral’s too.']],
    floors:[
      ['neve_wren','Ribbons Low Enough','Neve reties the path ribbons low enough for a child to follow with a hand on the wall. She will not show the clerk where the forty came out.'],
      ['lissi_dell','The Clear Stripe','Lissi paints a clear stripe across each lantern pane so a tired traveller can see the next stair. On Ossian’s night she paints forty.'],
      ['floodchain_haunt','The Forty-First Trip','A low water shape threaded with chain walks the drain where Ossian went down. It counts to forty and starts again.'],
      ['keeper_beneath_grate','The Key Through the Grate','The floodgate keeper locked himself below during a surge and handed the key up through the grate. The witness on your roll was the child who took it.','Hearthmere Underways']],
    after:[['Neve Wren','She was the forty-first. Ossian went back for her. She came out holding the key, and he did not come out at all.'],
      ['Lissi Dell','The cathedral can enter the saint if it likes. The lamp-wardens say forty names, and we will not say a forty-first for a clerk.']]},

  {id:'two-hearths-one-flour',name:'Two Hearths, One Flour',region:'Hearthmere',requires:['saint-the-roll-wanted'],road:'roll',fork:'roll',
    lore:'Two hearths have claimed the last measure of flour in the Roll Quarter. One is written on a slate. The other is the blank page, and it has been baking for twenty years.',
    hazard:'The ovens draw in turn. Keep clear of the open door that breathes.',
    before:[['Griff Thatcham','The guild weighs bread for written hearths. If the blank page can bake, every unwritten oven in the city will light tomorrow.']],
    floors:[
      ['griff_thatcham','The Lead Weights','Griff turned Batty out of the guild and hung lead weights from his own cuffs to prove the scale honest. His children still fetch bread from the seized kitchen.'],
      ['batty_latchford','The Seized Kitchen','Batty kept working in the kitchen the registrar seized. Every loaf carries the date of the Ninth Dimming pressed into the crust.'],
      ['alma_fenning','One Bowl for Seven','Alma charged a separated couple for one bowl for seven years. She knows which hearth the flour belongs to and wants paying before she says.'],
      ['una_dorr','The Open Loaf','Una leaves a loaf with an open centre on her doorstep for the morning birds. The clerk’s daughter has been taking the centre since she could walk.']],
    after:[['Una Dorr','Both hearths are hers. The written one was her mother’s. The other is the oven she built under my step, so she would have a hearth nobody could weigh.'],
      ['Griff Thatcham','Then the Roll owes her the flour. I will not be the one to tell the guild.']]},

  {id:'dusk-bell-circuit',name:'The Dusk Bell Circuit',region:'Hearthmere',requires:['two-hearths-one-flour'],road:'roll',fork:'roll',
    lore:'The Wardens of the Dusk Bell pass a single note round the Seven Towers every evening. Every hearth that hears it is counted. The note has started skipping one house.',
    hazard:'The note travels tower to tower. Stand where it falls or be counted absent.',
    before:[['Jora Linnet','When fog covers the sundial I let the rook choose the hour. Tonight the rook chose to skip a house. I would like to know why before the Roll does.']],
    floors:[
      ['jora_linnet','The Rook’s Hour','Jora lets the rook choose the hour when fog covers the dial. She will not ring a house the rook refuses.'],
      ['merrick_gull','The Forbidden Note','The rook eats from Merrick’s hand only when he whistles the Abbey’s forbidden note. He has been whistling it under the blank page’s window.'],
      ['alda_rime','The Extra Beat','The cadence in Alda’s late mother’s hand carries an extra beat that can only be heard underground. It counts a house the towers cannot see.'],
      ['dusk_toll_collector','One Warm Memory','It comes when a settlement rings late and collects a warm memory for every missed beat. The skipped house owes it twenty years.']],
    after:[['Alda Rime','The extra beat was always hers. My mother rang it so the girl would be counted somewhere, even if only under the street.'],
      ['Jora Linnet','The Roll has her house now. It needs her page.']]},

  // Fork B: with the Unentered.
  {id:'forty-names',name:'The Forty Names',region:'Hearthmere Underways',requires:['the-blank-line'],road:'roll',fork:'unentered',
    lore:'On Saint Ossian’s day the lamp-wardens walk the Underways all night and say the forty names. This year a forty-first voice answered from the drains, and nobody in the Underways will say it is wrong.',
    hazard:'Old arches settle as you pass. Listen for the second sound and move.',
    before:[['Otto Lint','A settling arch and a rat behind the mortar sound the same until you wait for the second sound. The forty-first name has a second sound. Wait for it with me.']],
    floors:[
      ['otto_lint','The Second Sound','Otto listens at the brick seams with a cup and tapered corks. He will not let you past until you can hear the difference.'],
      ['elior_thimble','The Spare Pin','Elior hides a spare pin for every grate within reach of the drain cleaner. One grate has two spare pins, and one is a child’s hairpin.'],
      ['juna_hem','Three Flood Lines','Juna has marked three flood lines on the inside of her own door. The highest was the night Ossian went down, and a small hand is pressed beside it.'],
      ['evan_truss','The Dated Beam','Evan chalks the date on every beam he taps. One beam over Ossian’s drain carries two dates twenty years apart, both in the same child’s hand.']],
    after:[['Juna Hem','The forty-first answers every year. The Underways keep their own book of names, and she has been in it since the flood.'],
      ['Otto Lint','The Unentered want her page. Down here we do not think she needs one.']]},

  {id:'true-names-roll',name:'The True Names Roll',region:'Hearthmere Underways',requires:['forty-names'],road:'roll',fork:'unentered',
    lore:'The map that drew itself is the True Names Roll in a jet case. It holds the real name of every passage, hidden from the city’s surveyors, and each family keeps it for a year. This year’s family has lost it.',
    hazard:'Washhouse steam fills the row in waves. Move when it thins.',
    before:[['Elske Fray','We count kin at supper. Anyone who answers twice gets two bowls. Last night the case answered twice from an empty chair.']],
    floors:[
      ['elske_fray','The Second Knock','Elske insists the second knock at the washhouse came from inside her pleated folds. The jet case is in there with it.'],
      ['burt_flet','Knuckles in His Sleep','Burt knocks in his sleep whenever Elske dreams of home. Tonight he is knocking out the name of a passage that is not dug yet.'],
      ['fira_clove','Paw Prints on Flour','Fira knows the cellar cats by their paw prints on flour sacks. One set of prints leads to a cellar with no door on any map.'],
      ['damar_root','Wet Ceramic','Damar traces broken drains by the sound of wet ceramic against wet brick. Behind the doorless cellar he hears a whole street.']],
    after:[['Damar Root','The new passage on the Roll is her street. It appears the night before it is dug, and she has been digging it alone.'],
      ['Elske Fray','Two bowls, then. One for the girl, and one for the street she is making.']]},

  {id:'rootshade',name:'Rootshade',region:'Hearthmere Underways',requires:['true-names-roll'],road:'roll',fork:'unentered',
    lore:'The Choir Beneath the Roots sing into the hanging roots of a garden that grows upside down. Their fruit talks. One pear has started saying the name of a girl nobody wrote down.',
    hazard:'Roots drop from the ceiling where the singing stops. Keep under a voice.',
    before:[['Ulla Spadeley','I heard a pear call my mother once and put it back in the earth. This one calls a girl. I will not bury it until I know whose she is.']],
    floors:[
      ['ulla_spadeley','The Pear Put Back','Ulla stands over the talking pear with her horn spade. She will bury it before she lets the Unentered hear what it says.'],
      ['jonquil_berrin','Six Voices from a Thorn','Jonquil grafted the talking pear to a thorn and drew six different voices. One of them is the clerk who left the page blank.'],
      ['davy_ettle','Through a Gap in His Teeth','Davy bit the fruit before it spoke. Now he whispers its answers through the gap in his teeth, and the answers are an address.'],
      ['hester_morrel','Both Sides of a Confession','Hester cuts every apple across its equator to hear both sides of a confession. She cuts the pear and hears a mother and a daughter.']],
    after:[['Hester Morrel','The mother said: leave her out of every book. The daughter said: then put me in yours. We did. The choir has sung her name into the roots for twenty years.'],
      ['Ulla Spadeley','The Unentered will not like that. They think nobody wrote her down. We did, only not in ink.']]},

  {id:'the-unentered',name:'The Unentered',region:'Hearthmere',requires:['rootshade'],road:'roll',fork:'unentered',
    lore:'Every birth no register would take walks with the Unentered. They hunt the page a clerk left blank on purpose, because a blank page is proof that someone was meant to be written and was kept out.',
    hazard:'Clay tablets orbit the absence. Step through the gaps in their circle.',
    before:[['Roa Nullstreet','I feed my street’s address to an Unwritten Road each census night so nobody can tax it. The Unentered do the same with their dead. Do not call them monsters to their faces.']],
    floors:[
      ['roa_nullstreet_seventh_tenant','The Seventh Tenant','Roa speaks for households left off Hearthmere’s maps. The blank page could make Nullstreet count, or make it easy to find. He will not choose until you have fought him for it.'],
      ['ilse_crow','The Heir Who Burned the Proof','Ilse runs night rations to households struck from the Ledger. She burned the proof that she is heir to the office, and knows what a blank page costs.'],
      ['iva_pell','Six Copied Names','Iva kept copies of the six names Maela erased and uses them as leverage. She wants the blank page for the same purpose.'],
      ['bera_claymother','The Wet Clay','Bera makes memorial tablets for the dead. Some speak while the clay is wet. One tablet on her bench is for a girl who is not dead, and it is already talking.']],
    after:[['Bera Claymother','The Unentered are waiting at the vault door. They do not want her page to write her in. They want it to prove that the Roll knew how to keep a person out.'],
      ['Roa Nullstreet','Then the page settles it either way. Bring it to the vault.']]},

  // The climax: either fork brings the march to the vault.
  {id:'the-blank-page',name:'The Blank Page',region:'Hearthmere',any:['dusk-bell-circuit','the-unentered'],road:'roll',climax:true,
    lore:'The page Ilde Marrow left blank for her daughter lies open in the registry vault. The Roll and the Unentered have both come for it. The Hearthmere Roll must decide whether a person nobody wrote down can inherit anything.',
    hazard:'A towering absence draws the slates towards it. Keep a column between you and its pull.',
    before:[['Maela Voss','She is standing in the vault with her mother’s pen. If she writes herself in, she inherits a hearth and a debt. If she does not, she stays free and owns nothing.'],
      ['Ansa Fan','And she is a witness on the roll either way. Whatever she decides, she has to be alive to breathe it into the fold.']],
    floors:[
      ['davren_holt_widower_of_unrecorded_wife','The Unrecorded Wife','Davren’s grief is the last evidence of a marriage the Ledger erased. His wife asked to be forgotten. He guards the vault so nobody else is written against their will.'],
      ['kessa_pale_absence_clerk','The Absent Queue','Kessa clerks the queue of absences and cannot prove which dependant was once her own shadow. She wants the blank page counted in her queue.'],
      ['tesse_amble_shadow_midwife','A First Record','Tesse delivers children whose first civic record calls them damage. She will fight for a first record that says something kinder.'],
      ['the_unentered','A Towering Absence','The Unentered rise in the vault, a towering absence made of everyone who died outside Hearthmere’s records. Clay tablets orbit the place where its head should be.']],
    choice:{prompt:'The girl holds her mother’s pen over the blank page. The Roll and the Unentered both wait for your word.',
      options:[
        {id:'write-her-in',label:'Let her write herself into the Roll and inherit her mother’s hearth',
          after:[['Maela Voss','She wrote one line, her own name, and nothing under it. The Roll owes her a hearth. The Unentered say it took twenty years to admit she existed.']]},
        {id:'keep-the-page-blank',label:'Keep the page blank and enter her in the Underways book instead',
          after:[['Juna Hem','The vault page stays blank. Ours has her name, in a lamp-warden’s hand. The Roll will argue it for a generation, and she will be alive the whole time it does.']]}]},
    after:[['Ansa Fan','She breathed into the fold. One name on the roll has a different ending now. Esh will feel it in the Kiln.'],
      ['Maela Voss','The Unentered did not scatter. They went down to Dunmire. Somebody there has stopped paying the bog.']]},

  {id:'empty-seventh-stone',name:'The Empty Seventh Stone',region:'Dunmire',requires:['the-blank-page'],road:'roll',
    lore:'Dunmire families owe the causeway one stone a year, because the bog is never full, and walkers leave a tin coin on the seventh stone in fog. Tonight a walker found no coin, and the bog has started collecting in its own way.',
    hazard:'Fog banks roll across the causeway. Keep to the stones you can still see.',
    before:[['Rin Waymark','Somebody moves the markers on moonless nights. I have started to think it is me. The seventh stone was bare when I woke.']],
    floors:[
      ['rin_waymark','Markers Moved in Sleep','Rin keeps the route markers above the blackwater and moves them herself in her sleep, guided by a drowned copy of the causeway.'],
      ['fog_loaner','More Shapes Than the Settlement','A mire-worker promised the morning fog more shapes than Dunmire had. The fog has come to collect the shortfall.'],
      ['tess_fen','The Grave That Speaks','Tess buried a living Reed Witch, who now speaks through every grave Tess digs. The witch says the coin was taken, not forgotten.'],
      ['sexton_below','Graves Beneath the Causeway','The parish sexton kept digging after the cemetery drowned. He opens graves under the causeway and collects the coins the walkers stopped leaving.']],
    after:[['Tess Fen','The Unentered took the coin. A tin coin on the seventh stone pays for a walker nobody counted. They were paying their own way across.'],
      ['Rin Waymark','They have gone on to Rushlight Fen. The Post sends every word entrusted to it, and they want to send one.']]},

  {id:'heron-night',name:'Heron Night',region:'Warden Reed',requires:['empty-seventh-stone'],road:'roll',
    lore:'A man-tall heron taught the first wardens the channels, and its feather is kept in the fen hall. On Heron Night the Rushlight Post rolls messages into rushlights and each word rises in smoke. Tonight one of the words is a name from the roll.',
    hazard:'Rushlights flare along the channel in sequence. Duck the smoke when it rises.',
    before:[['Dorcas Wrenlow','I swore to deliver every word entrusted to me. The oil took the word every. Now I deliver the ones it leaves.']],
    floors:[
      ['dorcas_wrenlow','Every Word','Dorcas wears a crown of brass lamp caps and will not let a word leave the Post unless she can deliver all of it.'],
      ['bran_lowrush','Only the Word Open','Bran left with an order to open the floodgate. Only the word open arrived. He carries the Unentered’s message the same way, one word at a time.'],
      ['mera_wold_keeper_borrowed_sight','Borrowed Sight','Mera keeps the causeway legible without letting clear air expose the hidden households beside it. She counts every reflection as a separate borrower, and the fog is owed.','Warden Reed'],
      ['pel_reed_safe_cell_keeper','The Safe Cell','Pel keeps the reed cells and lets fog loaners change places without letting anyone vanish from the count. One cell is sized for his missing sister and has never been given to anyone.']],
    after:[['Pel Reed','The word in the rushlight was my sister’s name. She is on your roll. The Unentered carried it here so somebody alive would say it.'],
      ['Ansa Fan','Then say it into the fan. Two witnesses from one road. Hearthmere has done its part.']]},
];


// The Road of the Unclaimed: the Graven Road, Graven March, Cairnmarket and
// Gloamharbor. The dead nobody claims, the letters they never sent, and a
// drover the whole road buried while he was still walking it.
const unclaimed=[
  {id:'ninth-mile-table',name:'The Ninth Mile Table',region:'The Graven Road',requires:['the-last-bed'],road:'unclaimed',
    lore:'Every Graven Road drover carries a silver coin in his collar, scratched with his mark and home, so the Ninth Mile Inn can name him. Edrin Sowle’s coin turned up in a widow’s tureen. His name is on the stolen roll, discharged alive, and the inn has already laid him a place among the dead.',
    hazard:'Plates slide down the long table in a rush. Step aside from the stream of crockery.',
    before:[['Ansa Fan','The second witness is a drover. The hospice sent him home, and the road says he never arrived. Start where the road keeps its missing.'],
      ['Dolly Warmwell','I laid supper for my husband and thirty strangers took his seat. One of them left a collar coin in the stew. The mark on it is Edrin Sowle’s.']],
    floors:[
      ['selda_ditch','Empty Seats by Name','Selda calls the empty seats by name with her chipped tureen. One answered from under the floorboards with Edrin’s home and nothing else.'],
      ['mort_tagley','Cuts That Healed','Mort carves a place for every guest in the table edge. Edrin’s cut healed over in a night, as if the table refused to keep him dead.'],
      ['horace_gild','Forty Suppers','Horace has spent forty suppers waiting to recognise the woman at the door. He saw Edrin eat here, after the coin was found.'],
      ['emmie_hobnail','The Spoon’s Milestone','Emmie found a milestone number stamped inside a silver spoon and walked there after closing. The number is the mile where Edrin’s carts went off the road.']],
    after:[['Horace Gild','He ate. He paid in pennies, not silver. Then he asked the way to the Unclaimed Fields, and somebody else asked the way to the harbour in the same voice.'],
      ['Dolly Warmwell','Two roads out of here, then. The Company carries the dead nobody claims, letters and all. The Drowned Pilots carry whatever goes by sea. Follow either. The other will wait.']]},

  // Fork A: with the Company of Unclaimed Dead.
  {id:'eleven-carts',name:'Eleven Carts',region:'Graven March',requires:['ninth-mile-table'],road:'unclaimed',fork:'company',
    lore:'The Company of Unclaimed Dead carries the war’s unclaimed bodies and the letters they never sent. Eleven of their carts went off the road at Emmie’s milestone. The manifest says eleven bodies. The ditch held ten, and a pair of drover’s boots.',
    hazard:'Burial carts roll downhill without their teams. Keep out of the ruts.',
    before:[['Vesta Shore','I issued forty shrouds for a skirmish the court says cost seven. I am used to counts that do not agree. Eleven carts and ten dead is the first one that made me afraid.']],
    floors:[
      ['noll_brace','The Cracked Axle','Noll hears a cracked axle long before the wheel wobbles, and mends it while the mourners walk. He mended the eleventh cart with its passenger sitting up.'],
      ['ansel_pry','Seven Officers at Dice','Ansel found seven officers the court called dead playing dice in the next village. He knows what a living man looks like on a dead man’s list.'],
      ['vesta_shore','Forty Shrouds','Vesta keeps the white sheets. One of hers came back folded, unused, with a drover’s mark pinned to the hem.'],
      ['tally_corpse','The Count That Became a Corpse','A mortuary clerk counted the same unnamed casualty until count and corpse were one. Tonight it is counting Edrin, and it will not stop at once.']],
    after:[['Ansel Pry','He rode the eleventh cart as far as the orchard, wrapped in a shroud so the patrols would let him pass. A dead man is not stopped on the March.'],
      ['Vesta Shore','And the letters in his cart were not his. He was carrying the Company’s post, every letter we could not deliver. He means to deliver them himself.']]},

  {id:'orchard-below',name:'The Orchard Below',region:'Graven March',requires:['eleven-carts'],road:'unclaimed',fork:'company',
    lore:'The first grave grove found that names decay slower when they are shared through roots. Under the Graven March the pallid roots feed the living and remember the dead, and the drover went down among them with a cart of letters.',
    hazard:'Pale roots surface where the ground is warm. Keep moving or be held.',
    before:[['Arden Pike','I gave my own legal name to the roots to keep the harvest going. If your drover asks them for a name, they will give him mine. Find him before he answers to it.']],
    floors:[
      ['arden_pike_orchard_sexton','The Orchard Sexton','Arden keeps the Pallid Root harvest beneath neglected graves, and cannot prove he is the man who accepted the job.','Graven March'],
      ['nerve_gardener','Pruned by Signals','An abbey gardener grafted grave roots by touch until the signals began pruning him. He has grafted a letter onto a root, and the root is reading it.'],
      ['communion_walker','The Hymn Uninterrupted','A funeral procession sheltered beneath one tree and was taken in without breaking the hymn. Edrin walked through it, and it sang him a verse.'],
      ['orchard_below','The First Grave Grove','The Orchard Below rises, a grove that shares names through its roots so they decay slower. It has been sharing Edrin’s since the day he was buried in word only.']],
    after:[['Arden Pike','The roots kept his name warm because nobody ever buried a body to go with it. They knew he was alive before the road did.'],
      ['Ansa Fan','Then the roots are witnesses too. Follow him north. He was asking about a regiment nobody admits existed.']]},

  {id:'unreported',name:'Unreported',region:'Graven March',requires:['orchard-below'],road:'unclaimed',fork:'company',
    lore:'The Ninth Blank regiment was removed from history before it died. Its marshal stays alive because the state will not admit his defeat. Some of the letters in Edrin’s cart are addressed to men of the Ninth Blank.',
    hazard:'Sealed dispatches flutter down the trench like blades. Step between the volleys.',
    before:[['Garran Low','I wake deserters on purpose. Their testimony finds me more graves. Your drover woke a whole trench reading out letters to men who were never on the rolls.']],
    floors:[
      ['garran_low','Unreported Pits','Garran locates the battle pits nobody reported, and wants the Ninth Blank to have proof it existed. The letters are proof. He wants them.'],
      ['captain_ninth_blank','The Empty Banner','The captain’s banner is empty because the regiment was removed before it died. He will not take a letter until it calls him by his rank.'],
      ['command_leech','The Final Command','A field marshal sealed his last command with wax full of a camp parasite. It has crawled into the post bag looking for orders to rewrite.'],
      ['marshal_vesk_unreported','Sealed Dispatches','Marshal Vesk stands in armour made of sealed dispatches, immortal while the state refuses to admit his defeat. One letter in the cart admits it.']],
    after:[['Garran Low','He read the marshal his own defeat out loud, and the armour came apart like wet paper. The Ninth Blank exists now. It took a drover to say so.'],
      ['Vesta Shore','He has gone to the muster. The veterans drink the rye from the Unclaimed Fields once a year, and he owes them the last of the post.']]},

  {id:'muster-cask',name:'The Muster Cask',region:'Graven March',requires:['unreported'],road:'unclaimed',fork:'company',
    lore:'Every autumn the rye of the Unclaimed Fields is brewed into one cask for the veterans’ muster, still brewed for the first muster of four hundred. What the veterans do not drink is poured back on the fields. This year somebody poured it before the muster sat down.',
    hazard:'The cask tips and floods the yard with rye ale. Get to high ground before the second wave.',
    before:[['Kell Oren','I have measured hay for forty years and I still check my own stack twice. I checked the cask twice. It was full at dawn and empty by noon, and the drover was the only one near it.']],
    floors:[
      ['kell_oren','Measured Twice','Kell will not let anyone near the muster yard until the cask is measured again. He suspects the drover. He wants to be wrong.'],
      ['receipt_soldier','Every Denied Meal','A starving private demanded proof of every meal he was denied until the receipts replaced him. He wants a receipt for the poured rye.'],
      ['trench_waif','Out of History','A camp follower hid in a drainage cut while the regiment marched out of history. She saw who poured the cask: four hundred men, for the first time in years.'],
      ['armistice_giant','Two Truces','Two envoys signed truces that cannot both be true on either side of the same blank banner. The giant they became stands between the veterans and the empty cask.']],
    after:[['Trench Waif','He gave them the letters, and they poured the cask for the men in them. Then he took the coin road west, to the inn, to sit down for once.'],
      ['Kell Oren','He left a cart for the harbour too. Not every letter went by land.']]},

  // Fork B: with the Drowned Pilots.
  {id:'penny-for-a-name',name:'A Penny for a Name',region:'Cairnmarket',requires:['ninth-mile-table'],road:'unclaimed',fork:'pilots',
    lore:'At Cairnmarket a penny buys a mourner, and a second penny buys a name for the dead to travel under. Edrin paid two pennies at the Penny Mourners’ door and asked them to mourn a living man, so he could take ship under another name.',
    hazard:'Mourners’ stools are dragged across the floor in a ring. Step through the gaps.',
    before:[['Belda Strake','I rent five seats and keep one for a debtor who paid ahead. Your drover paid ahead. He wants his own wake held while he is out of the room.']],
    floors:[
      ['belda_strake','The Sixth Stool','Belda keeps the sixth stool with a collar of black keys. The drover’s pennies are still warm on it.'],
      ['marn_bodkin','A Wake Paid For','Marn paid for his own wake, missed it through illness and wants his fee back. He thinks the drover stole his wake.'],
      ['ewan_prell','The Bent Penny','Every morning the same bent coin appears in Ewan’s till, smelling of coal. This morning there were two, and one smelled of the sea.'],
      ['iva_suttle','The Sixth Cup','Iva pours a sixth cup on credit. In winter it freezes before the kettle boils. Tonight it is warm, and the drover’s new name is written in the steam.']],
    after:[['Iva Suttle','He travels as Nobody Sowle. The mourners laughed, and then they mourned him properly, because a penny is a penny.'],
      ['Belda Strake','He took the packet road to Gloamharbor. Only a dead pilot can take a ship past the black reef. He went to find one.']]},

  {id:'black-reef',name:'The Black Reef',region:'Gloamharbor',requires:['penny-for-a-name'],road:'unclaimed',fork:'pilots',
    lore:'Only a pilot who died in Gloamharbor’s harbour can take a ship past the black reef, and each keeps a living apprentice to bargain for the fare. Edrin has gone down to the mud to ask the dead what the fare is for a man who is only dead on paper.',
    hazard:'The tide drains and returns across the flats. Stand on the ribs of the old wreck.',
    before:[['Trema Vail','I sound the channel with my foot and know a new wreck by its temperature. Your drover is not a wreck. He is warm. The pilots do not know what to charge him.']],
    floors:[
      ['trema_vail','The Mud Channel','Trema walks the mud channel in a deep canvas hood. She will not take anyone down to the pilots who cannot keep their feet in the cold.'],
      ['paul_dornay','The Low Tide Bell','Paul rings only when the mud is bare. Something below rings back through the flood, and tonight it rang a drover’s name.'],
      ['roderick_guile','The Smell of Supper','Roderick serves the departed the smell of supper. His passengers have started asking for salt. The drover brought them some.'],
      ['gwen_skerry','Pearls Overboard','Gwen counts souls aboard with a belt of pearl counters, and slips one overboard for children whose parents need another night. She counted Edrin twice.']],
    after:[['Gwen Skerry','The fare is a letter. Every pilot past the reef carries one sealed letter the sea never delivered. He bought his passage with the Company’s post.'],
      ['Trema Vail','He is out past the reef now, with purple sails on a boat that sank before I was born.']]},

  {id:'purple-sails',name:'Purple Sails',region:'Gloamharbor',requires:['black-reef'],road:'unclaimed',fork:'pilots',
    lore:'A ship with purple sails has been seen past the bar three nights running. Arthur Pennel sounded the return call for his wife from her deck, and seven other women turned around. The drover is aboard, sorting the post.',
    hazard:'The deck rolls in the swell. Brace when the horn sounds.',
    before:[['Arthur Pennel','I sounded the return call for my wife and seven others came home. I never sounded it for anyone who was still alive. Your drover asked me to.']],
    floors:[
      ['arthur_pennel','The Return Call','Arthur stands at the rail with his long brass horn. He will not sound the call again until he knows who it is for.'],
      ['ida_swanne','Without a Token','Ida claims to be Arthur’s first wife. She travels without a token and wants the drover’s letters to prove herself.'],
      ['nim_tremain','Two Ships Under One Name','Nim logged two ships passing under one name. The purple sails are the second ship, and the drover’s pennies paid her mooring.'],
      ['dessa_cawl','Two Copies','Dessa made two copies of the harbour marriage book. At flood tide one of them comes aboard, and it lists the drover as a widower whose wife is not dead.']],
    after:[['Dessa Cawl','His wife thinks he is dead. She married again under the second book. He does not want her back. He wants her to know he did not leave.'],
      ['Arthur Pennel','I sounded the call. Not for him to go home. For his letter to.']]},

  {id:'figurehead',name:'The Figurehead',region:'Gloamharbor',requires:['purple-sails'],road:'unclaimed',fork:'pilots',
    lore:'The packet boat’s figurehead, a woman holding a sealed letter, washed into Gloamharbor three tides after the wreck. She stands on the harbour wall facing the bar, and Ludo Quay touches her hand before each drowned letter he delivers. Tonight her letter has come unsealed.',
    hazard:'Waves break over the harbour wall. Move between the swells.',
    before:[['Ludo Quay','I keep the key to a locker that washed out to sea, and its owner still sends letters. I touch her hand before every one I deliver. Tonight her hand was open.']],
    floors:[
      ['ludo_quay','The Locker at Sea','Ludo carries a bandolier of mismatched key tags. One tag fits the figurehead’s sealed hand.'],
      ['sana_blot','The First Signal Flag','Sana will not wash the last faded stripe from a ship’s first signal flag. The packet boat’s flag spells a drover’s mark.'],
      ['nerin_quay_diver_missing_toll','The Missing Toll','Nerin keeps the drowned bell floor. The last ringer abandoned the bell and lived, and Nerin knows what it is to be called a martyr by mistake.'],
      ['mora_quay_dry_berth_steward','Forty Dry Notches','Mora keeps one forty-place emergency manifest, every place singular. The drover is on it twice, once alive and once drowned, and Mora will not allow it.']],
    after:[['Ludo Quay','The letter in her hand was his, to his wife, from the year the packet sank. It says he was alive and coming home. It went down before it could say so.'],
      ['Ansa Fan','He has gone back to the inn. Every letter the land and the sea kept from their people is on the table there.']]},

  // The climax: either fork brings the post to the Ninth Mile Inn.
  {id:'unsent-letters',name:'The Unsent Letters',region:'The Graven Road',any:['muster-cask','figurehead'],road:'unclaimed',climax:true,
    lore:'Edrin Sowle has laid every undelivered letter of the Company, the pilots and the packet boat on the Ninth Mile table. He has to be alive to deliver them, and the road has spent years making sure he is dead.',
    hazard:'Letters lift from the table in a gale. Keep low under the paper storm.',
    before:[['Edrin Sowle','The hospice sent me home. My coin got there first, and they buried it. Every one of these is somebody’s coin. I am going to carry them all.'],
      ['Dolly Warmwell','Then sit down first. You have walked past this table nine years without eating.']],
    floors:[
      ['yvette_knot','Bindings Cut for a Fee','Yvette’s blankets pull sleepers towards home. She cuts the bindings for a fee, and the drover never paid.'],
      ['aster_coldbed','Paired by What They Forget','Aster pairs lost travellers by the places they are trying to forget. She paired Edrin with his own grave, and he has not forgiven her.'],
      ['dilan_mire','Bells a Note Apart','Dilan casts pack bells a note apart so a separated mule can find its mate. The drover’s mule has been ringing at the inn door for nine years.'],
      ['warehouse_one_body','Never Refuse Remains','The royal charnel house was ordered never to refuse remains and gave up its outside walls. It has come up the road to collect the body Edrin never left.','Graven March']],
    choice:{prompt:'The letters lie on the table. Some will break hearts that have healed. Edrin asks you how they should go out.',
      options:[
        {id:'read-them-aloud',label:'Read them aloud at the inn, so the whole road hears who was alive',
          after:[['Selda Ditch','He read every one, and I called the seats. Half the empty chairs answered. The road knows now how many it buried early.']]},
        {id:'deliver-them-sealed',label:'Deliver them sealed, one door at a time, and let each family decide',
          after:[['Edrin Sowle','Sealed, then. I know every door on this road. Some will open and some will not, and both are their right.']]}]},
    after:[['Ansa Fan','He breathed into the fold: alive, and carrying the post. Another ending on the roll has changed. The Kiln is warmer tonight than it was.'],
      ['Dolly Warmwell','He left one letter on the table, addressed to the hills. The cairns on the March have started walking, and somebody needs to tell them why.']]},

  {id:'antlered-cairn',name:'The Antlered Cairn',region:'Graven March',requires:['unsent-letters'],road:'unclaimed',
    lore:'The cairn herds of the Graven March sleep warm under their stones. Hunters took one walking hill of fused beasts for terrain and crowned it with their own grave markers. Since the letters went out, the hill has started walking towards the inn.',
    hazard:'Warm stones shift underfoot as the herd turns. Step onto cold ground.',
    before:[['Marn Upland','I read the warmth in the cairns. Every stone that moved was a stone somebody took from a grave. The letters told the families where their dead were really buried. The cairns are going home.']],
    floors:[
      ['marn_upland','Rearranged Cairns','Marn rearranges cairns to steer the beasts towards deserter camps. He would rather steer this one than stop it.'],
      ['barrow_listener','The King’s Attendants','A vixen slept above a king whose attendants kept knocking after burial. She hears the letters being read in every house on the March.'],
      ['graveheat_matron','A Winter Litter','The oldest hound carries enough warm stone to hatch a winter litter. She will not let a cold hand near her cairn.'],
      ['antlered_cairn','A Walking Hill','The Antlered Cairn rises, beasts fused into a hill and crowned with the grave markers of the hunters who mistook it for land.']],
    after:[['Marn Upland','It lay down on the Unclaimed Fields, where the rye grows, and the markers on its head turned to face the families. It will sleep there now.'],
      ['Dolly Warmwell','One more thing on this road, and it is the oldest. The droving ended. Ask the last drover why.']]},

  {id:'last-drove',name:'The Last Drove',region:'The Graven Road',requires:['antlered-cairn'],road:'unclaimed',
    lore:'The last drove ended two hundred years of droving down the canyon. The drovers still have their boots resoled at the Ninth Mile Inn every hundred miles, and nail the worn soles to the rafters. Edrin Sowle has taken his soles down.',
    hazard:'Old soles rain from the rafters when the beams shake. Keep to the walls.',
    before:[['Edrin Sowle','The record is forty-one soles, held by a drover nobody living remembers. I want to walk the old canyon road once more, to the end, and put my soles beside his.']],
    floors:[
      ['clara_tuff','One Face Clean','Clara cleans only one face of certain milestones, because the moss on the other side shows the old road. She will show the drover which side to read.'],
      ['tollin_fern','The Packhorse Tuft','Tollin keeps a tuft from a retired packhorse woven into his picking hook. He knows the last drove by its wool.'],
      ['vela_shale_surveyor_owns_no_ground','Owns No Ground','Vela holds title to a handspan of ground at every crossing, enough to sue any outcome she dislikes. She owns a handspan at the canyon mouth.'],
      ['oathstone_boar','Vows Under the Boar Trail','Deserters buried their vows under a boar trail, and the herd ate every stone but the consequences. The boar stands at the canyon mouth where the last drove turned back.','Graven March']],
    after:[['Edrin Sowle','The forty-one soles were the last drover’s. He turned back at the canyon because the road was full of men walking home from the war, and there was no room for cattle. I nailed mine beside his.'],
      ['Ansa Fan','Then the Graven Road has given what it had. Wherever the other roads stand, they still have names on the roll.']]},
];


// The Road of Salt: the Salt Waste and its Frontier, Salt Watch, the
// Mirror-Salt Waste and the White Meridian. Salt does not lie, and neither
// does a reflection. A shadow that strayed at noon has come back straight.
const salt=[
  {id:'the-blind-serai',name:'The Blind Serai',region:'Salt Waste',requires:['the-last-bed'],road:'salt',
    lore:'Glare takes the guides’ eyes on the Salt Waste, and a string of hollow gourds leads the Blind Caravan instead. Tamsin Penhale crossed with them after the hospice discharged her. At noon on the Meridian her shadow strayed, and the dial-wardens sent her beyond the last dial.',
    hazard:'The glare flares off the salt in waves. Turn your back to it when it whitens.',
    before:[['Ansa Fan','The witness on the salt road was sent home cured, and her own shadow walked off her at noon. The dial-wardens exiled her for it. Begin where the blind keep the road.'],
      ['Garth Mora','I steered east for seven years after the sun took my sight. She walked beside the mules and never once asked where we were. People who know where they are going do not ask.']],
    floors:[
      ['garth_mora','Seven Years East','Garth captains the noon train with skin flaking under a hammered eye shade. He will not let anyone ask about Tamsin until they have walked his gourd line blind.'],
      ['polly_ven','North an Octave High','Polly sings north an octave high whenever the captain asks about home. She sang it for Tamsin, and Tamsin’s shadow turned towards the sound.'],
      ['saela_ryne','Seven Horizons','Saela has seen the same abandoned wagon on seven different horizons. On the seventh, a woman sat on its tongue with her shadow lying the wrong way.'],
      ['dovet_clove','Clear Glass Safe','Dovet made a fortune declaring clear glass safe for the crossing. He sold Tamsin a pair, and her eyes are why she can still see her shadow at all.']],
    after:[['Polly Ven','She left the serai with two roads ahead of her. One to the Glass Witnesses, who swear by reflections. One back to the exiles beyond the last dial.'],
      ['Garth Mora','The court would make her case. The exiles would make her welcome. Walk whichever you like. Salt keeps.']]},

  // Fork A: with the Glass Witnesses.
  {id:'the-bitter-guard',name:'The Bitter Guard',region:'Salt Watch',requires:['the-blind-serai'],road:'salt',fork:'witnesses',
    lore:'The Bitter Guard taste a pinch from every sack before it goes to the winter kitchens. They say salt does not lie. Tamsin’s exile papers came through the Salt Watch gate in a sack of salt, and the examiner tasted something in them.',
    hazard:'Brine vats boil over on the gate floor in turn. Stay clear of the one that hisses.',
    before:[['Calder Vestry','I can taste a prisoner’s sweat in a bushel of white salt. Her papers taste of a woman who was telling the truth. Exile papers never do.']],
    floors:[
      ['calder_vestry','A Bushel of Salt','Calder holds the gate with one pale eye under a peaked hat. He wants the papers tasted by someone with less to lose.'],
      ['bolette_venn','Swapped Samples','Bolette swaps Calder’s samples when a household pays its tax in tears. She swapped Tamsin’s, and wants to know if she was right to.'],
      ['ilva_garth','The Bloodstained Spoke','The last nine wagons through the gate carried the same wheel with a fresh bloodstain on one spoke. One of them carried Tamsin’s papers.'],
      ['olo_bestwick','The Captain’s Dinner','Olo times his appeals to spoil the captain’s dinner. He has Tamsin’s appeal in his sack and will not let it go to a full stomach.']],
    after:[['Olo Bestwick','Her appeal says her shadow strayed because her fever was still in it. The hospice took the fever out of her body and forgot the shadow.'],
      ['Calder Vestry','Then the dial-wardens exiled a fever, not a woman. Take it to the Glass Witnesses. They will want it sworn.']]},

  {id:'the-twentieth-tower',name:'The Twentieth Tower',region:'Salt Watch',requires:['the-bitter-guard'],road:'salt',fork:'witnesses',
    lore:'The Salt Watch became a line of towers over the brine pans. Each sweeps its stretch of wall walk, and the last tower standing also sweeps the cliff edge where the twentieth stood. Tamsin sheltered in the twentieth’s cellar, under the edge everyone sweeps.',
    hazard:'Brine spray rises off the cliff in gusts. Keep to the inside of the wall walk.',
    before:[['Vara Oss','I trade return routes for drinking water. I cannot remember my own route home, and by law I am part of the still that took it. She traded hers for one cup, at the twentieth.']],
    floors:[
      ['vara_oss_stiller_last_returns','The Still That Took It','Vara exchanges reachable return routes for water and keeps the travellers alive. She holds Tamsin’s route in a stoppered jar.'],
      ['brin_oss_return_water_carrier','Rejected Brine','Brin walks the three source loops and returns rejected brine to its exact intake. His tongue says one source has vanished, the spring under the twentieth tower.'],
      ['neris_cade','The Clear Vat','Neris’s strong vats boil clear only when a condemned person wins an appeal. One vat has been clear since Tamsin came down the cliff path.'],
      ['wilma_gale','The Spoilt Dinner','Wilma saves every spoilt dinner for the prisoner who won it. She has been leaving them at the twentieth for a woman nobody has convicted.']],
    after:[['Wilma Gale','She ate every one. She said a prisoner who has won should eat like it, even before anyone tells her so.'],
      ['Vara Oss','Her route home is in the jar. She would not take it back until a court said she could. The Glass Witnesses sit at the Mirror-Salt Court.']]},

  {id:'salt-does-not-lie',name:'Salt Does Not Lie',region:'Mirror-Salt Waste',requires:['the-twentieth-tower'],road:'salt',fork:'witnesses',
    lore:'The Glass Witnesses stand salt panes around a disputed site. Each petitioner chooses a reflection and swears to what it saw. Tamsin chose the pane that shows her shadow, and the shadow has sworn against the dial-wardens.',
    hazard:'Salt panes turn to catch the light. Step out of the reflected glare.',
    before:[['Stellan Kay','My reflection took an oath of silence before I arrived at this court. Hers took an oath to speak. I have never heard a shadow testify.']],
    floors:[
      ['stellan_kay','The East Pane','Stellan keeps the east pane with silver thread sewn through one brow. He will not turn it towards a petitioner until it is fought for.'],
      ['elsa_mink','Three Confessions','Elsa has translated the same clenched fist as three confessions. Tamsin’s shadow clenches its fist at noon, and Elsa is afraid of the translation.'],
      ['pavel_keat','Margins for His Sister','Pavel records every finger movement in the margins for his blind sister. He has written the shadow’s whole testimony and cannot read it aloud.'],
      ['idra_keat','Raised Ink','Idra reads raised ink with blank white eyes. She reads Pavel’s margins and smiles, because the shadow has a date in it.']],
    after:[['Idra Keat','The shadow swears it strayed on the day the hospice discharged her, at the hour the fever left. It went looking for the fever, not away from her.'],
      ['Stellan Kay','There is one witness the court trusts more than a shadow. The judge’s own brother, who knows what it is to be ruled against.']]},

  {id:'sunnivas-brother',name:'Sunniva’s Brother',region:'Mirror-Salt Waste',requires:['salt-does-not-lie'],road:'salt',fork:'witnesses',
    lore:'Justice Sunniva judged by noon light and ruled against her own brother on her first day. The Glass Witnesses keep that ruling as the proof that the court measures without favour. Tamsin’s case needs the man who was measured first.',
    hazard:'Wedding mirrors swing on their chains in the gallery. Duck as each one passes.',
    before:[['Gailen Fitz','I know what lies beyond the east pane and I refuse to look. I shared a cell with Sunniva’s brother. He looked. Ask him what the law is for.']],
    floors:[
      ['gailen_fitz','Bare Glass at His Neck','Gailen wears a square of bare glass at his neck and stands between the gallery and the east pane. He will not let a shadow’s case look past it.'],
      ['suvi_brant','Four Reflections','Suvi has seen the same groom marry four reflections. Sunniva’s brother married one of them, and Suvi keeps the mirror.'],
      ['ulan_wroth','A Shade Easier','Ulan makes every replacement pane a shade easier to strip. He made the one that held the brother’s conviction.'],
      ['cyr_malvek','The Mirror Bailiff','Cyr makes the accused face a salt pane until their reflections confess, and takes the reflection home. He has the brother’s, and he brought it to the hearing.']],
    after:[['Suvi Brant','The brother says: she ruled against me, and it was right, and she has never forgiven the law for making her do it. Ask her whether a law can forgive. Do not ask the law.'],
      ['Ansa Fan','Then the case goes back to the Meridian. The dial-wardens will have to say it to her face.']]},

  // Fork B: with the Exiles of Noon.
  {id:'white-wells',name:'White Wells',region:'Salt Waste Frontier',requires:['the-blind-serai'],road:'salt',fork:'exiles',
    lore:'White stones buy back the thirst of a traveller who dies on the road, and the Keepers of the White Wells measure every draw. The exiles water here at night, when nobody counts shadows. Tamsin drew from the first slab and paid in white stones she did not owe.',
    hazard:'The measuring rod drops into the well on a slow beat. Stand clear of the rim when it falls.',
    before:[['Vesta Sill','I let the council draw before the rod goes in. A woman with a crooked shadow drew after it, and the rod came up a hair longer than when it went down.']],
    floors:[
      ['vesta_sill','The First Bucket','Vesta keeps the first bucket under a draped copper veil. She will not let the exiles draw until the rod is explained.'],
      ['kilda_merren','The Kitchen Door','Kilda has charted the falling waterline on her mother’s kitchen door. One mark rises instead of falling, the night Tamsin drank.'],
      ['merek_tin','Two Bottoms','Merek’s newest cup has two bottoms and a hollow handle. He made it for Tamsin, so her shadow could drink too.'],
      ['berm_collet','A Hair Shorter','Berm shortens the rod by a hair every market day. He shortened it by two the day after Tamsin, and nobody saw why.']],
    after:[['Berm Collet','She paid stones for a dead traveller’s thirst. Her own, from the hospice fever. She thinks the fever died on the road and she walked on without it.'],
      ['Vesta Sill','The exiles took her in. They are camped where the mirrors close, east of here.']]},

  {id:'closed-mirrors',name:'Closed Mirrors',region:'Salt Waste Frontier',requires:['white-wells'],road:'salt',fork:'exiles',
    lore:'At the centre of the waste, thousands of mirrors face inward around something venerated for never appearing. The Saint of Closed Mirrors keeps a fourth shutter closed for the horizon nobody has lost yet. The exiles hid Tamsin’s shadow behind it.',
    hazard:'Mirrors open in a ring and throw light inward. Keep behind the closed backs.',
    before:[['Elian Brine','I opened a mirror’s seal at its own request and called the birth an accident to protect it. I know a hiding place when I see one. The fourth shutter is not empty.']],
    floors:[
      ['sealed_mirror_bearer','Behind the Mirror','The bearer swore never to see what travels behind the mirror strapped to its face. Tamsin’s shadow travels there.'],
      ['eastward_witness','One Side of a Face','A boundary witness changed his testimony so often that truth retreated to one side of his face. He tells the exiles one thing and the wardens another.'],
      ['brine_oracle','Tears Willingly Given','She reads futures in salt crystals grown from travellers’ tears. Tamsin gave her tears freely, and the crystal shows her shadow straightening.'],
      ['saint_of_closed_mirrors','The Fourth Shutter','The Saint of Closed Mirrors keeps a fourth shutter closed for a horizon nobody has lost yet. Tonight it opens, and a shadow steps out.']],
    after:[['Elian Brine','The shadow came out standing straight under her. It had been waiting behind the shutter for the fever to finish dying in it.'],
      ['Ansa Fan','An exile with a straight shadow. The dial-wardens will not know what to do with her. Take her to the last dial.']]},

  {id:'beyond-the-last-dial',name:'Beyond the Last Dial',region:'White Meridian',requires:['closed-mirrors'],road:'salt',fork:'exiles',
    lore:'At the White Meridian a shadow must stand directly beneath its owner at noon. Those whose shadows stray live beyond the last dial. The exiles there have their own toll and their own signs, and they want to know why one of them is coming back.',
    hazard:'Noon falls in a line across the field. Stay on the shaded side of it.',
    before:[['Altan Beech','I let a shadow pass free if it can name its first tree. Hers named a fig at White Wells. That is not her first tree. It is the shadow’s.']],
    floors:[
      ['altan_beech','The Toll Stripe','Altan keeps the toll stripe with yellow eyes under a flat hat. He will not let a shadow cross back towards the dial without a fight.'],
      ['janna_gooden','Signs That Point Home','Every sign Janna paints points home at the hour the gates are shut. She painted one for Tamsin that points the other way.'],
      ['mott_sumner','The Empty Cart','An empty cart follows Mott on the far side of the horizon. Tamsin’s shadow rode in it for a year.'],
      ['bree_aspen','Between Them and the Sky','Bree keeps the missing owners warm by standing between them and the sky. She has been standing between Tamsin and the noon.']],
    after:[['Bree Aspen','We are not sending her back. She is going because she wants the wardens to look at her. Let her.'],
      ['Janna Gooden','The great gnomon once cast no shadow at all. The wardens pulled it out before anyone could ask why. Ask them now.']]},

  {id:'gnomon-without-shadow',name:'The Gnomon Without a Shadow',region:'White Meridian',requires:['beyond-the-last-dial'],road:'salt',fork:'exiles',
    lore:'The great noon gnomon once cast no shadow at all, and the dial-wardens pulled it out before anyone could ask why. It lies in the dial field under a sheet. Tamsin wants it put back, because a dial that once had no shadow cannot exile a woman for having the wrong one.',
    hazard:'The sun-clocks swing their shadows round the field. Step across each line as it passes.',
    before:[['Corin Wyre','I am the blade of the sundial. I left the dial at noon, and my keeper still stands there waiting for one. I know what it is to be the shadow that left.']],
    floors:[
      ['corin_wyre','Blade of the Sundial','Corin is a black wedge in a white wool coat. He will not let the gnomon go back into the dial unless he goes with it.'],
      ['lida_parry','The Shortest Road','Lida left her owner asleep on the Meridian and walked off under the gate. She guards the sheet over the gnomon.'],
      ['dov_hearn','Three Noons','Dov has carried the same clock between three towns that cannot agree when noon begins. He will not let anyone set the gnomon until they agree.','White Meridian'],
      ['meridian_widow','Both Directions','A surveyor’s widow walked one meridian searching east and west for the same grave. She found the gnomon’s pit and lay down in it.']],
    after:[['Corin Wyre','It went back in. At noon it cast no shadow, and neither did I. The wardens saw it and said nothing for an hour.'],
      ['Ansa Fan','Then the law has to answer for itself. The wardens are waiting at the dial.']]},

  // The climax: either fork brings Tamsin back under the noon.
  {id:'the-returned-shadow',name:'The Returned Shadow',region:'White Meridian',any:['sunnivas-brother','gnomon-without-shadow'],road:'salt',climax:true,
    lore:'Tamsin Penhale stands on the White Meridian at noon, and her shadow stands straight beneath her. The dial-wardens have to say whether the law forgives or only measures.',
    hazard:'The still hour stretches and holds. Move before the dial’s hand comes round.',
    before:[['Tamsin Penhale','My shadow went looking for the fever the hospice took out of me. It found it dead on the road and came home. I did nothing wrong, and I do not need to be forgiven. I need to be measured again.'],
      ['Ansa Fan','And to be alive when they do it. Whatever they say, you breathe into my fan after.']],
    floors:[
      ['odinel_vossik','The Still Hour','Odinel holds an hour open for inspection with a pink hand circling the dial in his chest. He keeps people inside it to see who turns on the rest.','White Meridian'],
      ['horizon_kneeler','The Only Direction','A penitent followed a promised shrine until kneeling became the only direction left. He kneels across the noon line and will not move.'],
      ['eastmost_penitent','A Marker From His Hand','The oldest pilgrim reached the eastmost marker and found another growing from his hand. He has planted it on the Meridian.'],
      ['caravan_of_one','The Caravan of One','A single bent pilgrim carries the luggage, bones and shadows of a whole vanished caravan. He has come to collect one more shadow, and finds it standing straight.']],
    choice:{prompt:'The dial-wardens wait for the word. The law can forgive her for straying, or it can only measure her as she stands now.',
      options:[
        {id:'law-forgives',label:'Ask the wardens to forgive the exile and strike it from the dial book',
          after:[['Tamsin Penhale','They forgave me for something I did not do. It is a strange kindness. I will take it, and so will every exile who comes back after me.']]},
        {id:'law-measures',label:'Ask the wardens to measure her again and let the dial say it',
          after:[['Corin Wyre','They measured her at noon and the shadow fell true. No pardon, no mercy, just the dial. The exiles beyond the last dial heard, and some of them are walking towards it.']]}]},
    after:[['Ansa Fan','She breathed into the fold. Another ending on the roll has changed, and this one came home standing straight.'],
      ['Tamsin Penhale','The Black Signal has been selling the light off the Mirror-Salt panes as a play. My shadow was in it. I want to see the last act.']]},

  {id:'the-reflection-play',name:'The Reflection Play',region:'Mirror-Salt Waste',requires:['the-returned-shadow'],road:'salt',
    lore:'At the Mirror-Salt Theatre, cyan light carries the touch of a hundred distant hands. The Black Signal has been staging reflections stolen from the court as a play. Tonight’s bill is a woman whose shadow walked off at noon.',
    hazard:'Stage lights sweep the boards in cyan. Keep out of the lit circle.',
    before:[['Tamsin Penhale','They sold my shadow to an audience while I was beyond the dial. I want it to take a bow and then never go on again.']],
    floors:[
      ['asta_splice','The False Dawn','Asta invited the widows to watch the sunrise in the glass, and each saw a different man walk home. She plays Tamsin’s noon the same way.'],
      ['zella_krait','Dancer in the Wire','Zella rehearses on an empty stage while six injured workers stumble in time behind a locked door in Cinderward. She danced Tamsin’s shadow.'],
      ['loxley_nix','Begging in Pairs','Loxley teaches the caged voices to beg in pairs so their families can afford to ransom only one. He has Tamsin’s voice and her shadow’s.'],
      ['vira_axil','Borrowed Hands','Vira conducts a quartet with debtors’ hands, and every wrong note costs the players a memory. She conducts the last act, and the shadow is first violin.']],
    after:[['Tamsin Penhale','It took its bow. The audience did not clap. They went home and checked their own shadows at noon.'],
      ['Garth Mora','One more crossing, then. The pilgrims are still walking towards a city that was never there. Somebody should tell them where they are.']]},

  {id:'destination-without-land',name:'Destination Without Land',region:'Salt Waste Frontier',requires:['the-reflection-play'],road:'salt',
    lore:'Generations have crossed the waste towards a city copied from one dying cartographer’s memory. It has no land under it. The Blind Caravan never went there, because the blind ask no directions. Tamsin wants to walk them to the edge and show them the salt.',
    hazard:'False horizons fold over the road. Walk towards the one that does not move.',
    before:[['Saela Ryne','I have seen the same wagon on seven horizons. The pilgrims have seen the same city on all of them. Tell me how to stop them walking without stopping them hoping.']],
    floors:[
      ['direction_eater','Burned Signs','A crossroads keeper burned every sign in a salt storm and breathed in their destinations. He holds the city’s directions in his chest.'],
      ['salt_compass','Four Guides','Four guides died pointing four ways around the same vanished caravan. They point at the city, and none of them agree where it is.'],
      ['latitude_abductor','Every False Latitude','A royal survey split one prisoner across every latitude it falsely recorded. He stands on all of them at once, and the city sits on each.'],
      ['destination_without_land','A City From Memory','Destination Without Land rises, the city copied from a dying cartographer’s memory, with no ground beneath it and a road that never ends.']],
    after:[['Tamsin Penhale','They saw the salt where the city should be. Some turned back. Some kept walking, but now they know they are walking for the walk.'],
      ['Ansa Fan','The salt road is done. Whatever the other roads have given, this one gave a shadow back.']]},
];


// The Road of Fire and Sea: Ember Gate, Cinderward, Anchor Field, the Veil
// Coast and its Frontier. A light kept for someone not yet home, in the pits
// and on the water.
const fire=[
  {id:'the-trappers-door',name:'The Trapper’s Door',region:'Ember Gate',requires:['the-last-bed'],road:'fire',
    lore:'A trapper is the child who sits in the dark at an air door and opens it for every passing tub, so the seam can breathe. Tobiah Halloway kept the door on the fourth level the night the lava broke in. He is on the stolen roll, discharged alive, and the Porters of the Ember Gate say he came back through the gate older than he went down.',
    hazard:'Ash falls from the gate arch in sheets. Step under the porters’ baskets when it comes.',
    before:[['Ansa Fan','The fourth witness kept a door in the dark. The hospice sent him home, and the gate he came home through does not agree how old he is.'],
      ['Mirla Seton','I carried a sleeping child through this gate once and set down an old woman. The fee is one story, told on the way. He paid me with half of one.']],
    floors:[
      ['mirla_seton','The First Basket','Mirla carries the first basket at Ember Gate with one massive shoulder under a red pad. She will not tell the rest of Tobiah’s story until you have carried a load through the ash.'],
      ['orvis_cole','The Blank Age Column','Orvis has left the age column blank since his mother came through younger than he is. He wrote Tobiah’s age and crossed it out three times.'],
      ['lysa_odd','The Old Woman’s Laugh','Lysa delivered a child last week and knew the old woman’s laugh in it. She knows the gate gives back what it is owed, and Tobiah is owed years.'],
      ['ferris_noon','Birthday Cards Home','Ferris carries birthday cards back through the gate one year at a time. He has a stack for Tobiah, from the years he spent at the air door after it should have been shut.']],
    after:[['Ferris Noon','He stayed at the door after the lava came, opening it for men who were still coming up. The gate counted every hour he held it. That is the age he came back with.'],
      ['Mirla Seton','He finished the story two ways, depending who asked. To the colliers he said the fire. To the coast he said the light. Both are true. Pick a half and walk it.']]},

  // Fork A: with the colliers.
  {id:'lava-night',name:'Lava Night',region:'Ember Gate',requires:['the-trappers-door'],road:'fire',fork:'colliers',
    lore:'The Ember Gate pit smith cuts a nick in his anvil for every pick he sharpens, and the stretch left smooth on the night the lava broke into the fourth level has never been struck since. Tobiah’s door was on that level. The colliers want to know who sent him down to keep it.',
    hazard:'Molten seams glow through the floor in turn. Cross on the black rock.',
    before:[['Githa Sway','One of my canes sprouted leaves in an old woman’s hand. I kept a cutting. I lent the boy a cane when he came up, and it burned in his grip like a fuse.']],
    floors:[
      ['githa_sway','The Leafing Cane','Githa lends walking sticks from a rack, and keeps a cutting from the one that leafed. She will not lend another until she knows why the boy’s burned.'],
      ['pello_march','Cards in the Ash','Pello found a lifetime of birthday cards between two layers of ash. Some are Tobiah’s, written to him by a mother who thought he was dead.'],
      ['kell_argo_steward_shared_exhale','The Shared Exhale','Kell keeps the district warm while every breath stays paid labour. His lung tissue became the furnace’s first intake, and it heard the trapper breathing behind the door.'],
      ['etty_glasswick','The Glass Gauge','Etty breaks any lamp glass that slips through her gauge, because thin glass cracks in firedamp. The lamp sent down to the fourth level that night passed the gauge. She wants to know who swapped it.']],
    after:[['Etty Glasswick','The thin glass went down on the Lung-Tax’s orders. They were charging the pit for every lamp, so the counting house sent cheap ones. The door held. The glass did not.'],
      ['Kell Argo','The Lung-Tax Office is gone. Its office is not. Go and ask it what a boy’s breath was worth.']]},

  {id:'the-lung-tax',name:'The Lung-Tax',region:'Cinderward',requires:['lava-night'],road:'fire',fork:'colliers',
    lore:'Cinderward once made air royal property. When the Lung-Tax fell, the workers carried the assessor’s iron chair to the Rivet Hospice. The office itself outlived the kingdom that claimed it, and it still keeps an account in Tobiah’s name.',
    hazard:'Exhaust vents breathe out in order down the counting hall. Hold your breath and move between them.',
    before:[['Kell Argo','The office survived the kingdom. It still keeps accounts, and the boy owes it nine years of breathing at a door it never paid him to keep.']],
    floors:[
      ['voice_assessor','Songs by Length','A levy clerk taxed songs by their length until singers paid with their voices. He has assessed the trapper’s breathing as a song.'],
      ['exhale_rag','A Final Warning','A signal caller breathed his last warning into the rag over his mouth. It still warns, and it warned Tobiah to leave the door.'],
      ['ninth_breath_collector','Exempted Eight Times','The chief collector exempted his own household eight times, and the ninth account collected him. He holds Tobiah’s account open in his chest.'],
      ['lung_tax_office','The Office That Outlived Its King','The Lung-Tax Office rises, a counting house that turned air into royal property and kept collecting after the kingdom died.']],
    after:[['Kell Argo','The account is closed. A boy who held a door so other men could breathe does not owe the air anything.'],
      ['Ansa Fan','He went on to the Kiln Rows. Nine pourers died in the great spill, and the boy wants to stand where they stood.']]},

  {id:'the-great-spill',name:'The Great Spill',region:'Cinderward',requires:['the-lung-tax'],road:'fire',fork:'colliers',
    lore:'In the great spill nine pourers died at Cinderward, and every pourer since has paid a coin a week to their families. Tobiah paid nine coins at the Kiln Rows on the day he came out of the hospice, and nobody there had ever seen him.',
    hazard:'Molten metal runs down the pouring channels. Step over each channel before it fills.',
    before:[['Theron Clout','I add one job each week to Orik’s commissions so he will never finish and leave. The boy left nine coins and a job for me to add: tell the families the trapper is alive.']],
    floors:[
      ['theron_clout','Dead Commissions','Theron keeps the dead commissions in a coat of order slips. He will not add the trapper’s job until someone proves it is real.'],
      ['pella_lusk','Six Signets in the Ash','Pella found six signet impressions in the sifted ash. None of her bathers could afford a ring. One impression matches the boy’s mother’s.'],
      ['yorn_brisk','Letters for Coal','Yorn trades the hottest coal for letters from the workers’ families, then burns the envelopes. He kept one unburned, addressed to a trapper.'],
      ['slag_foreman','A Shift Beneath the Furnace','The foreman still measures every trespasser for a shift under the furnace. He measured Tobiah and found him already worked to the end.']],
    after:[['Yorn Brisk','His father was the tenth pourer. He was on the shift and never counted, because he went down the gate road to look for his boy instead. The nine coins were for the nine who stayed.'],
      ['Theron Clout','The job is added. The families know. One more thing in the Kiln Rows will not let the boy go: the knight who sealed the foundry.']]},

  {id:'the-kiln-knight',name:'The Kiln Knight',region:'Cinderward',requires:['the-great-spill'],road:'fire',fork:'colliers',
    lore:'The foundry’s last knight sealed himself inside furnace armour with the royal Cinder Seal. The order to seal Cinderward’s workers inside was obeyed by men who wear it still. Tobiah’s father is behind the seal.',
    hazard:'Furnace doors slam open along the hall. Pass each one while it is shut.',
    before:[['Dain Coal','I obeyed the sealing order because my own family had already got out. I would like to undo one thing in my life. Let it be this door.']],
    floors:[
      ['sava_quench','Every Death in the Blade','Sava hears every death a weapon caused when she quenches it. She quenched Rusk’s sword and heard a man calling for his son.'],
      ['dain_coal','The Sealing Order','Dain atones at the furnace for sealing workers inside. He stands between the trapper and the seal, afraid of what the boy will find.'],
      ['crucible_centurion','Bearer and Burden','Four guards carried the royal crucible until a command fused bearer and burden. They guard the corridor to the knight.'],
      ['kiln_knight_rusk','The Cinder Seal','Rusk, the Kiln Knight, rises in furnace armour sealed with the royal Cinder Seal. Behind him the foundry door is warm, and something is knocking.']],
    after:[['Dain Coal','The seal broke. His father was not there. Only his father’s boots, set side by side, pointing up the gate road, the way you leave them for someone coming home.'],
      ['Ansa Fan','The boy has gone to the coast. Someone there keeps a light for those not yet home.']]},

  // Fork B: with the kept light.
  {id:'bryonys-stair',name:'Bryony’s Stair',region:'Anchor Field',requires:['the-trappers-door'],road:'fire',fork:'light',
    lore:'In the great storm Anchor Field’s tower stair collapsed, and Bryony Hask, eleven, climbed the tower to relight the lamp with a rag doll buttoned inside her coat. The widow’s walk lamp has never been put out before dawn in a hundred years. Tobiah climbed Bryony’s stair the night he came out of the hospice, and the lamp went dim.',
    hazard:'The storm drives rain through the broken stair. Hold the rail when the gust comes.',
    before:[['Tesk Marrow','I count people and ballast in the same manifest and refuse to price them alike. The boy came up the stair and the lamp went down to an ember. That has never happened.']],
    floors:[
      ['tesk_marrow_ebb_counter','The Ebb Counter','Tesk keeps the refuge afloat one more season at a time. He holds the stair until he knows whether the boy is ballast or a passenger.'],
      ['balin_fluke','The Chain Toll','Balin keeps the chain toll with a box locked round his middle. He charged the boy a wedding ring he did not have, and the boy paid in years.'],
      ['cormac_muirfin','Rings Under the Water','Cormac finds rings under the water. He found one with the boy’s mother’s mark on it, at the foot of Bryony’s tower.'],
      ['numa_stile','Listed as Cargo','Numa listed the drowned cabin guests as cargo, and one has since claimed her office. She lists the boy as cargo too, to keep him from climbing.']],
    after:[['Tesk Marrow','The lamp dimmed because it was looking for someone. It found him on the stair and burned for him. It has never had to burn for someone who was already home.'],
      ['Cormac Muirfin','The ring came from the drowned boat off the anchor chains. His mother went looking for him by sea.']]},

  {id:'down-the-chains',name:'Down the Chains',region:'Anchor Field',requires:['bryonys-stair'],road:'fire',fork:'light',
    lore:'The Chain Divers walk down the anchor chains with sailcloth tied over their mouths. The Fallow lies flooded below, kept from the insurance men by a boatwright’s son. Somebody laid six places in an airy cabin down there, and one is set for a trapper.',
    hazard:'The chain swings with the tide. Move when it is still.',
    before:[['Damra Kite','My third descent found an airy cabin with six places laid. I counted the plates the day the boy came up the stair. There were seven.']],
    floors:[
      ['damra_kite','Six Places Laid','Damra’s canvas harness is still wet from the cabin. She will not take anyone down until they can hold their breath through a fight.'],
      ['gill_yander','The Flooded Fallow','Gill sleeps aboard the flooded Fallow to keep the insurance men from finding its new tenants. He knows who laid the seventh place.'],
      ['tris_cleary','Breakfast Through the Window','At low tide Tris takes breakfast orders through the drowned cabin window. The seventh order was for a boy who likes his bread burnt.'],
      ['istel_hake','The Scuttled Boat','Istel scuttled her own salvage boat to keep a sky anchor in public hands. She scuttled it over the cabin, so the tenants would be left in peace.']],
    after:[['Istel Hake','The tenants are drowned families who would not stop waiting. His mother was one. She is not in the cabin now. She went ashore to the Mothers of the Ebb with the tide.'],
      ['Gill Yander','The Mothers keep a register of everyone the sea gives back. Ask them for her line.']]},

  {id:'the-drowned-register',name:'The Drowned Register',region:'Veil Coast',requires:['down-the-chains'],road:'fire',fork:'light',
    lore:'The Mothers of the Ebb tie a second knot for anyone the sea sends back, and they keep a register of every caller who comes ashore. The tide brought Tobiah’s mother in last month. She came ashore asking for a son the register says is dead.',
    hazard:'The ebb runs out fast across the strand. Keep above the wrack line.',
    before:[['Renna Vale','I turned away six drowned men who knew the cooper’s childhood name. I let the woman in, because she did not know her son’s name any more. Only that he was keeping a door.']],
    floors:[
      ['renna_vale','Six Turned Away','Renna receives the callers under three layers of lace. She will not open the register to anyone who cannot get past her.'],
      ['osse_bellam','Callers Expected','Osse came ashore laughing with a list of callers he expects tomorrow. The trapper’s name is at the top.'],
      ['tammie_bolt','Wet Outlines','Tammie found six wet outlines on the upstairs bunks. The seventh is small, and warm, and has been there since the hospice let the boy go.'],
      ['skalt_bolt','The Seventh Bunk','Skalt built a seventh bunk long enough for his missing wife. He has lent it to a mother waiting for her son.']],
    after:[['Tammie Bolt','She is waiting at the Rime Lanterns. She says the boy will come in by the lights, because a trapper always walks towards the open door.'],
      ['Renna Vale','Her line in the register says found. It does not say who found whom.']]},

  {id:'rime-lanterns',name:'Rime Lanterns',region:'Veil Coast Frontier',requires:['the-drowned-register'],road:'fire',fork:'light',
    lore:'The Rime Lanterns, cut from blue ice and fed with whale oil, keep ships in a line across the winter shelf. The keepers have cut the lanterns into a line that runs inland tonight, from the shelf to the ward door at Hollow Abbey.',
    hazard:'Ice lanterns crack and flare along the cliff. Pass each one before it bursts.',
    before:[['Minda Lap','I still set out Harlowe’s boots, and the tower wears them thin. Tonight I set out a second pair, small, by the inland lanterns. The boy’s mother asked me to.']],
    floors:[
      ['minda_lap','Harlowe’s Boots','Minda keeps the keeper’s widow’s watch in a veil studded with ice pearls. She guards the boots set out for the boy.'],
      ['petrel_wick','Shoal Depths','Petrel sang the shoal depths at a funeral instead of the hymn. Only the cabin boy understood. She sings the inland route, and a trapper would understand that too.'],
      ['nel_hartwood','A Burner Below the Waterline','Nel’s copper pipe feeds a second burner below the waterline. She lit it for the inland line, and the ice is melting into the road.'],
      ['unna_rend','Six Rungs Cut','Unna cuts six rungs from the cliff ladder each winter so no visitor sees the red lantern. She has left them for once, and the red lantern is lit.']],
    after:[['Minda Lap','He came down the line of lanterns with his eyes shut, the way you walk to an open door in the dark. His mother stood at the end and did not call out.'],
      ['Ansa Fan','They are going to the widow’s walk at Anchor Field. The lamp there has never been put out before dawn. Tonight it is waiting for someone.']]},

  // The climax: either fork brings the trapper to the widow's walk.
  {id:'the-kept-light',name:'The Kept Light',region:'Anchor Field',any:['the-kiln-knight','rime-lanterns'],road:'fire',climax:true,
    lore:'A light kept for someone not yet home is the oldest faith on the coast and in the pits. The widow’s walk lamp at Anchor Field has burned every night for a hundred years. Tobiah Halloway has come to it, and the light does not know whether to stay lit for a boy who is home.',
    hazard:'The lamp swings its beam across the walk. Stay out of its glare and keep moving.',
    before:[['Tobiah Halloway','I kept a door open in the dark for men who were coming up. Nobody kept one for me. The hospice opened it. I want to know if I am allowed to close mine now.'],
      ['Ansa Fan','You are allowed to breathe first. Into the fan, while you are alive to do it.']],
    floors:[
      ['elspie_mull','Breathing Backwards','Elspie kisses sea air out of sailors who come ashore breathing backwards. The boy breathes like a door opening and shutting, and she wants to fix it.','Anchor Field'],
      ['sorel_vane_pilot_dry_anchors','A Fleet That Never Landed','Sorel speaks for a fleet refused at every coast. He wants the kept light to stay lit for them, not for one boy who already landed.'],
      ['willow_quay','A Ladder Back to the Sea','Willow knots severed kelp into a ladder back to the sea. She has tied one to the widow’s walk, for the dead who want to follow the light out.','Anchor Field'],
      ['reefwife_karra','The Living Reef','Karra wears the living reef where her drowned village keeps building new rooms. She has climbed the widow’s walk to see who the light is for.','Anchor Field']],
    choice:{prompt:'Dawn is coming. The widows ask Tobiah whether the lamp should burn past dawn tonight, for once, for the ones still coming, or go out at dawn as it always has, because he is home.',
      options:[
        {id:'burn-past-dawn',label:'Keep the lamp burning past dawn for everyone still not home',
          after:[['Minda Lap','It burned into the morning for the first time in a hundred years. Nobody came up the road, and nobody minded. It was not for anyone in particular.']]},
        {id:'out-at-dawn',label:'Let the lamp go out at dawn, because the boy is home',
          after:[['Tobiah Halloway','It went out at dawn and I watched it. I had never seen a light go out because it had finished. Only because it was put out.']]}]},
    after:[['Ansa Fan','He breathed into the fold. Another ending on the roll has changed, and this one came home through a door he held for others.'],
      ['Tesk Marrow','The sea has started coming inland. A drowned admiral is sailing a current through the soil, looking for the bell that sent the sea away.']]},

  {id:'the-inland-tide',name:'The Inland Tide',region:'Veil Coast Frontier',requires:['the-kept-light'],road:'fire',
    lore:'A drowned admiral sails a ship-shaped current through the soil, looking for the bell that commanded the sea to retreat. The kept light showed him the way inland. The coast villages hear surf in their cellars.',
    hazard:'The ground runs like a tide underfoot. Stand on the ridges as the wave passes.',
    before:[['Sivert Coil','I swam from the first wreck with the orders sewn under my tongue. I know the admiral’s orders. He is not looking for land. He is looking for a bell.']],
    floors:[
      ['coral_reeve','Only Penalties','A drowned reeve’s law tablets became a reef that kept only the penalties. It sails ahead of the admiral, charging the fields for being dry.'],
      ['undertow_harpooner','A Line Tied to a Current','A hunter whose line is tied to a current, not a boat. He has harpooned the inland tide and is being dragged with it.'],
      ['captain_under_keel','Forbidden From Sinking','The captain chose to go down beneath a ship the harbour records forbade from sinking. He sails under the admiral’s keel.'],
      ['admiral_of_the_inland_tide','The Admiral of the Inland Tide','The Admiral rises, a drowned commander sailing a current through soil, searching for the bell that ordered the sea back.']],
    after:[['Sivert Coil','He did not find the bell. He found the lamp, and the lamp was enough to anchor by. The tide lies down in the low fields like a lake that always meant to be there.'],
      ['Ansa Fan','A bell that commands the sea. Remember that. Every bell on this march will matter before the end.']]},

  {id:'the-fleet-in-one-shadow',name:'The Fleet in One Shadow',region:'Veil Coast Frontier',requires:['the-inland-tide'],road:'fire',
    lore:'The refused fleet lashed its anchor shadows together when no coastline would take its dead. It has lain off the Frontier in one shadow ever since. With the inland tide quiet, the shadow has started drifting towards the kept light.',
    hazard:'Anchor shadows sweep across the ice. Keep to the sunlit gaps.',
    before:[['Jackel Vint','I counted all three hulls as one for the inquiry. It was easier. Now the whole fleet is one shadow and it wants to come ashore, and I am the magistrate who said it was one ship.']],
    floors:[
      ['jackel_vint','Three Hulls as One','Jackel stands in lofty cork pattens on the ice. He will not let the shadow land until somebody makes him count the hulls again.'],
      ['sivert_coil','Orders Under His Tongue','Sivert swam from the first wreck with the orders under his tongue. The orders refused the fleet. He wants them read before it lands.'],
      ['quarantine_bosun','Anchors Raised','A bosun ordered the crew to raise anchor after every living hand had left the deck. He raises them now, one shadow at a time.'],
      ['fleet_one_shadow','The Refused Fleet','The Fleet in One Shadow rises, a refused fleet lashed together by its anchor shadows, carrying the dead no coastline would accept.']],
    after:[['Sorel Vane','The refusal signal was issued for political deserters before any plague was found. Read aloud on the ice, it came apart. The shadow is three shadows again, and each one has a harbour.'],
      ['Ansa Fan','Whatever the other roads have given, this one has given what a light is for. Fire and sea are done.']]},
];

export const routes=[...roll,...unclaimed,...salt,...fire];
