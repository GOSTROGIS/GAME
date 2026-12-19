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

export const routes=[...roll];
