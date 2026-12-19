// Puzzles: the quiet work of the march, solved at the puzzle table in the
// quest book. Pure data and rules. A side quest names a puzzle by id in a
// {do:'puzzle', puzzle} step, and solving it reports {type:'puzzle', puzzle}.
//
// Three kinds:
//   bells   ring the bells in the right order. Each clue is written for the
//           player and also stated as a rule, so the tests can prove that
//           exactly one order fits every clue.
//   ledger  a column with one figure missing. Fill it so the column comes
//           to the stated total.
//   dial    turn each ring of a lock or a shutter until the rings read true.

// Rules a bell order can be held to. Each one is [kind, ...bell ids].
const rules={
  first:(o,a)=>o[0]===a,
  last:(o,a)=>o[o.length-1]===a,
  before:(o,a,b)=>o.indexOf(a)<o.indexOf(b),
  next:(o,a,b)=>o.indexOf(b)===o.indexOf(a)+1,
  apart:(o,a,b)=>Math.abs(o.indexOf(a)-o.indexOf(b))>1,
  at:(o,a,n)=>o.indexOf(a)===n,
};
export const ruleKinds=Object.freeze(Object.keys(rules));
export const fitsRules=(p,order)=>p.clues.every(c=>rules[c.rule[0]](order,...c.rule.slice(1)));

export const puzzles=Object.freeze([
  {id:'morning-rounds',kind:'bells',title:'The Morning Rounds',region:'Hollow Abbey',
    lore:'Elian Toll rings the hospice awake each morning in one fixed order, so the sick know the hour by ear. His apprentice has the order on a slip, and the slip got wet.',
    bells:[{id:'gate',label:'Gate bell',pitch:392},{id:'treble',label:'Treble',pitch:523},{id:'tenor',label:'Tenor',pitch:262},{id:'sick',label:'Sick-bell',pitch:330}],
    clues:[{text:'The gate bell rings first, so the porters wake before anyone else.',rule:['first','gate']},
      {text:'The sick-bell rings last, and muffled.',rule:['last','sick']},
      {text:'The treble never follows the tenor.',rule:['before','treble','tenor']}],
    order:['gate','treble','tenor','sick']},
  {id:'change-of-watch',kind:'bells',title:'The Change of Watch',region:'Smothered Kiln',
    lore:'At the Vigil of Cold Ash every watcher has a handbell, and the watch changes in one order so the song never misses a line. The order is never written down. Tonight the newest watcher has to ring it from what the others tell her.',
    bells:[{id:'hesta',label:'Hesta’s bell',pitch:440},{id:'dissy',label:'Dissy’s bell',pitch:494},{id:'brammel',label:'Brammel’s bell',pitch:392},{id:'luthra',label:'Luthra’s bell',pitch:349},{id:'keir',label:'Keir’s bell',pitch:587}],
    clues:[{text:'Hesta rings first, before any line of the song.',rule:['first','hesta']},
      {text:'Keir rings last. He never sleeps anyway.',rule:['last','keir']},
      {text:'Dissy rings straight after Hesta, to fail the warm blankets.',rule:['next','hesta','dissy']},
      {text:'Brammel rings before Luthra, so the sleepers are folded away before she kneels on the crack.',rule:['before','brammel','luthra']}],
    order:['hesta','dissy','brammel','luthra','keir']},
  {id:'drowned-peal',kind:'bells',title:'The Drowned Peal',region:'Dunmire',
    lore:'The drowned parish rang six bells before the foundations failed. Ysra Pell has heard them all knock back from under the mire, one at a time, and wants them rung once in the old order so they can rest.',
    bells:[{id:'nave',label:'Nave bell',pitch:262},{id:'font',label:'Font bell',pitch:294},{id:'choir',label:'Choir bell',pitch:330},{id:'vestry',label:'Vestry bell',pitch:349},{id:'lych',label:'Lych bell',pitch:392},{id:'sanctus',label:'Sanctus bell',pitch:440}],
    clues:[{text:'The lych bell, at the gate, opened every peal.',rule:['first','lych']},
      {text:'The sanctus closed it.',rule:['last','sanctus']},
      {text:'The font bell rang straight after the nave bell, the way the people walked.',rule:['next','nave','font']},
      {text:'The choir bell rang third.',rule:['at','choir',2]},
      {text:'The vestry bell answered the lych bell straight away, because the sexton stood between the two ropes.',rule:['next','lych','vestry']}],
    order:['lych','vestry','choir','nave','font','sanctus']},
  {id:'roll-rations',kind:'ledger',title:'The Ration Column',region:'Hearthmere',
    lore:'Avren Doss audits the Ember Ledger’s rations. One line of the bread column has been scraped off the slate, and the bakers will not bake again until the column agrees with what they sent.',
    rows:[{label:'Washhouse Kin',value:14},{label:'The Underways book',value:9},{label:'Kiln Rows',value:null},{label:'Pump Lane',value:11}],
    total:{label:'Loaves the bakers sent',value:47},unit:'loaves',
    clue:'Every loaf the bakers sent went to one of these four households.',answer:13},
  {id:'weigh-house-balance',kind:'ledger',title:'The Assize Balance',region:'Pale Measure',
    lore:'At the Weigh House testimony goes in one pan and the speaker’s seal in the other. Merrin Dale has hidden one weight in the testimony pan, and the clerk wants to know what it weighs before the court sits.',
    rows:[{label:'A word sworn at the door',value:4},{label:'A word sworn at the bench',value:7},{label:'The hidden weight',value:null}],
    total:{label:'The seal pan, which stands level with it',value:20},unit:'ounces',
    clue:'The balance stands level, so the testimony pan weighs what the seal pan weighs.',answer:9},
  {id:'twentieth-tower',kind:'ledger',title:'The Salt Watch Count',region:'Salt Watch',
    lore:'The Salt Watch keeps a count of the men on each tower so the relief boat brings enough bread. The count for one tower has worn off the board.',
    rows:[{label:'The first five towers',value:31},{label:'The middle ten towers',value:58},{label:'The last four towers',value:22},{label:'The twentieth tower',value:null}],
    total:{label:'Men on the Watch, by the relief roll',value:117},unit:'men',
    clue:'Every man on the relief roll stands on one of the twenty towers.',answer:6},
  {id:'abbey-shutter',kind:'dial',title:'The Shutter Clause',region:'Hollow Abbey',
    lore:'The monks copy the binding sentence on the insides of the shutters. One shutter has three carved rings, and it only closes when the rings read the rule the Abbey keeps.',
    rings:[{label:'The first ring',faces:['Read','Close','Keep']},{label:'The second ring',faces:['the light','the door','the sentence']},{label:'The third ring',faces:['aloud','at dawn','in the dark']}],
    clue:'Nothing in the Abbey is ever read aloud. The monks keep what they copy, and what they copy is the binding sentence. It is only ever finished in the dark.',
    answer:[2,2,2]},
  {id:'kiln-lock',kind:'dial',title:'The Kiln Gate Lock',region:'Smothered Kiln',
    lore:'The old gate into the Smothered Kiln has a three-ring number lock. The Vigil set it from things every watcher knows, so that no stranger could open it.',
    rings:[{label:'The first ring',faces:['0','1','2','3','4','5','6','7','8','9']},{label:'The second ring',faces:['0','1','2','3','4','5','6','7','8','9']},{label:'The third ring',faces:['0','1','2','3','4','5','6','7','8','9']}],
    clue:'The first ring is the stroke the Pit is named for. The second ring is the number of masks Veksa wears. The third ring is the number of demons kneeling under the kiln, divided by ten.',
    answer:[9,9,2]},
  {id:'ferry-dial',kind:'dial',title:'The Ferry Dial',region:'Dunmire',
    lore:'The lower crossing has a painted dial on the jetty post that tells the ferryman where to land. Iolan Reed set it for the child with the acorn and wants it set back.',
    rings:[{label:'Bank',faces:['the reed bank','the causeway','the chapel steps','the bog lantern']},{label:'Hour',faces:['dawn','noon','dusk','the ninth hour']}],
    clue:'He makes the crossing each dusk, in case she wants her fare back. She always waited where the one unlit lamp stands at the end of the causeway.',
    answer:[3,2]},
  {id:'second-census',kind:'ledger',title:'The Second Census',region:'Hearthmere',
    lore:'The shadows the noon wound took have queued at Kessa Pale’s census office. Her column counts them street by street, and the line for Nullstreet has been left blank on purpose by whoever filled it in before her.',
    rows:[{label:'Ash Row',value:17},{label:'Tallow Court',value:9},{label:'Nullstreet',value:null},{label:'Lamp Yard',value:12}],
    total:{label:'Shadows in the queue this morning',value:52},unit:'shadows',
    clue:'Every shadow in the queue came from one of these four streets.',answer:14},
  {id:'rib-doors',kind:'dial',title:'The Rib Door',region:'Dunmire',
    lore:'Parn Exit-Law has fitted the first door inside Mother Nacre with a three-ring dial. It will only let someone out when the rings read the law he wrote for it.',
    rings:[{label:'Who it opens for',faces:['the one leaving','Mother','the wall']},{label:'When',faces:['at dawn','when asked','when the storm passes']},{label:'What it says',faces:['go well','stay','come back']}],
    clue:'The door belongs to whoever is leaving, not to Mother and not to the wall. It opens whenever they ask, storm or no storm. It may say one thing only, and it is not a call back.',
    answer:[0,1,0]},
  {id:'foundry-quiet',kind:'bells',title:'The Tuning of the New Bell',region:'Hollow Abbey',
    lore:'Ader Coil cannot hear the bell he cast, so he tunes it by touch. Each part of it has to be struck once, in the order the bellwrights’ wage-book sets down, before the bell is paid for.',
    bells:[{id:'crown',label:'The crown',pitch:523},{id:'tongue',label:'The tongue',pitch:392},{id:'lip',label:'The lip',pitch:262},{id:'waist',label:'The waist',pitch:330}],
    clues:[{text:'The crown is struck first, where the bell hangs from.',rule:['first','crown']},
      {text:'The waist is struck last, because it carries the silence that pays.',rule:['last','waist']},
      {text:'The lip answers the tongue at once, the way a mouth does.',rule:['next','tongue','lip']}],
    order:['crown','tongue','lip','waist']},
  {id:'forty-place-manifest',kind:'ledger',title:'The Forty-Place Manifest',region:'Gloamharbor',
    lore:'Mora Quay keeps the emergency manifest for the three waterlines. Four boats take ten each and the rest go up on the dry gantry. The gantry line has run in the wet.',
    rows:[{label:'The first boat',value:10},{label:'The second boat',value:10},{label:'The third boat',value:10},{label:'The fourth boat',value:10},{label:'The dry gantry',value:null}],
    total:{label:'Residents of the three waterlines',value:52},unit:'people',
    clue:'Every resident is either in one boat or on the gantry, and nobody is in two places.',answer:12},
  {id:'service-dark',kind:'dial',title:'The Service Dark',region:'Pale Measure',
    lore:'Meret Spall darkens one ring of the dawn engine at a time to mend a cracked law of light. Her dial sets which ring goes dark first and for how long.',
    rings:[{label:'The ring',faces:['the first ring','the second ring','the third ring','the fourth ring','the fifth ring','the sixth ring','the seventh ring']},{label:'The dark',faces:['one minute','seven minutes','no minute at all']}],
    clue:'The crack runs from the outermost ring, the seventh, so that one goes dark first. Each ring may be dark for exactly one minute, no more, and never not at all.',
    answer:[6,0]},
  {id:'unwalked-steps',kind:'bells',title:'The Calendar of Unwalked Steps',region:'Graven March',
    lore:'Dara Kest keeps a stone for each season of the Graven March and strikes them in the year’s order, so the cairns know when the cold is coming. She has lost the order since the mourners came back.',
    bells:[{id:'frost',label:'Frost stone',pitch:262},{id:'thaw',label:'Thaw stone',pitch:294},{id:'sowing',label:'Sowing stone',pitch:330},{id:'reaping',label:'Reaping stone',pitch:392},{id:'fallow',label:'Fallow stone',pitch:440}],
    clues:[{text:'The frost stone begins the year, because the cairns breed in it.',rule:['first','frost']},
      {text:'The sowing stone is struck third.',rule:['at','sowing',2]},
      {text:'The thaw comes before the sowing.',rule:['before','thaw','sowing']},
      {text:'The fallow stone follows the reaping stone at once, with no season between.',rule:['next','reaping','fallow']}],
    order:['frost','thaw','sowing','reaping','fallow']},
  {id:'breath-ledger',kind:'ledger',title:'The Breath Ledger',region:'Ember Gate',
    lore:'Kell Argo keeps the Ember Gate’s twelve intake sleeves on one slate. The Union of Last Breaths keeps the cold centre shut, and the line for it has been rubbed out.',
    rows:[{label:'Sleeves open on the north side',value:5},{label:'Sleeves open on the south side',value:4},{label:'Sleeves held shut over the cold centre',value:null}],
    total:{label:'Intake sleeves on the furnace',value:12},unit:'sleeves',
    clue:'Every sleeve is either open on one side or held shut by the Union.',answer:3},
  {id:'oven-addresses',kind:'ledger',title:'The Peel of Lost Addresses',region:'Hearthmere',
    lore:'Alma Tern etches every oven she has built on her iron peel. The ward wants the count of ovens whose houses no longer carry the address she wrote, and that line of the peel is worn smooth.',
    rows:[{label:'Ovens in Ash Row, address unchanged',value:7},{label:'Ovens in Kiln Rows, address unchanged',value:5},{label:'Ovens under rebuilt houses',value:null}],
    total:{label:'Ovens etched on the peel',value:19},unit:'ovens',
    clue:'Every oven on the peel either kept its address or lies under a rebuilt house.',answer:7},
  {id:'dusk-cadence',kind:'bells',title:'Alda Rime’s Mother’s Cadence',region:'Hearthmere',
    lore:'Alda Rime’s late mother wrote the defensive cadence with one beat too many. Her notes on the order of the bells have been half washed out, and what is left is below.',
    bells:[{id:'treble',label:'Treble',pitch:587},{id:'second',label:'Second',pitch:523},{id:'third',label:'Third',pitch:440},{id:'tenor',label:'Tenor',pitch:349},{id:'ground',label:'The ground beat',pitch:220}],
    clues:[{text:'The treble opens the cadence, as every warden knows.',rule:['first','treble']},
      {text:'The ground beat closes it, the one only the drains can hear.',rule:['last','ground']},
      {text:'The tenor sits in the middle, the third strike.',rule:['at','tenor',2]},
      {text:'The second is struck before the third.',rule:['before','second','third']}],
    order:['treble','second','tenor','third','ground']},
  {id:'erased-names',kind:'ledger',title:'Under Maela’s Gloves',region:'Hearthmere',
    lore:'Maela Voss has six erased names tattooed under her gloves. The Ledger lists why each was struck off, and one line of the reasons has been scraped away.',
    rows:[{label:'Struck off in the plague year',value:2},{label:'Struck off after the flour riot',value:1},{label:'Struck off for debt',value:null},{label:'Struck off for asking why',value:1}],
    total:{label:'Names under the gloves',value:6},unit:'names',
    clue:'Each of the six was struck off for exactly one of these reasons.',answer:2},
  {id:'courier-route',kind:'dial',title:'Kett Sable’s Road',region:'Hearthmere',
    lore:'Kett Sable’s road is fading off the map. His route card has three rings, and the road only comes back into ink when the card is set the way he walks it.',
    rings:[{label:'Where he starts',faces:['Lamp Yard','Pump Lane','Tallow Court']},{label:'How he turns',faces:['left at the pump','right at the bell','straight on']},{label:'When he arrives',faces:['before the bell','at the bell','after dark']}],
    clue:'Kett starts at the pump with the squeak, never turns off his road, and is always home before the bell.',
    answer:[1,2,0]},
  {id:'grate-pins',kind:'dial',title:'The Hidden Spare Pin',region:'Hearthmere Underways',
    lore:'Elior Thimble hides one spare pin for each grate. Her card for the canal grate has two rings, and the grate only takes its spare when the card is set to where she hid it.',
    rings:[{label:'Which grate',faces:['the Pump Lane grate','the canal grate','the chapel grate']},{label:'Where the pin hides',faces:['under the lip','in the hinge','within reach of the cleaner']}],
    clue:'It is the canal grate, where the boy was shut in. She always hides a spare where only someone trapped inside could reach it.',
    answer:[1,2]},
  {id:'flood-lines',kind:'ledger',title:'The Lines on Juna’s Door',region:'Hearthmere Underways',
    lore:'Juna Hem has chalked three flood lines on the inside of her door. The ward wants the gap between the second and third lines, and that measure has run in the damp.',
    rows:[{label:'Floor to the first line',value:22},{label:'First line to the second',value:9},{label:'Second line to the third',value:null}],
    total:{label:'Floor to the third line',value:43},unit:'inches',
    clue:'The three gaps, stacked, reach from the floor to the third line.',answer:12},
  {id:'listening-bowls',kind:'bells',title:'A Quarrel in Five Bowls',region:'Hearthmere Underways',
    lore:'Each of Porla Jenk’s listening bowls keeps one sentence of the last quarrel she had with her wife. Somebody knocked the shelf. Strike them in the order the quarrel happened.',
    bells:[{id:'accusation',label:'The accusation',pitch:440},{id:'denial',label:'The denial',pitch:392},{id:'silence',label:'The silence',pitch:262},{id:'apology',label:'The apology',pitch:330},{id:'laugh',label:'The laugh',pitch:523}],
    clues:[{text:'It started, as they always do, with an accusation.',rule:['first','accusation']},
      {text:'It ended with a laugh.',rule:['last','laugh']},
      {text:'The apology came straight after the silence.',rule:['next','silence','apology']},
      {text:'The denial came before the silence.',rule:['before','denial','silence']}],
    order:['accusation','denial','silence','apology','laugh']},
  {id:'causeway-markers',kind:'dial',title:'The Moved Marker',region:'Dunmire',
    lore:'Rin Waymark keeps a card for every route marker on the causeway. One marker moves on moonless nights, and the card has to be set to where it belongs before she can put it back.',
    rings:[{label:'Which stone',faces:['the first stone','the seventh stone','the last stone']},{label:'Which side',faces:['the bog side','the water side']},{label:'How high',faces:['at the ankle','at the knee','above the blackwater']}],
    clue:'It is the marker by the stone where walkers leave a tin coin in fog. It stands on the water side, where boats can see it, and always above the blackwater.',
    answer:[1,1,2]},
  {id:'hour-caller',kind:'bells',title:'The Hours Bodil Calls',region:'Dunmire',
    lore:'Bodil Knell calls the day’s hours but leaves one out. The town has made her a set of hand chimes for the hours she can say. Ring them in the order she calls them.',
    bells:[{id:'first-light',label:'First light',pitch:262},{id:'market',label:'Market',pitch:294},{id:'noon',label:'Noon',pitch:330},{id:'lamp',label:'Lamp-lighting',pitch:392},{id:'ninth',label:'The ninth hour',pitch:440}],
    clues:[{text:'First light is the first hour she calls.',rule:['first','first-light']},
      {text:'The ninth hour is the last she will call.',rule:['last','ninth']},
      {text:'Noon is the third chime.',rule:['at','noon',2]},
      {text:'The market opens before the lamps are lit.',rule:['before','market','lamp']}],
    order:['first-light','market','noon','lamp','ninth']},
  {id:'river-vote',kind:'ledger',title:'The Dam Deed',region:'Dunmire',
    lore:'The dam deed Sarette Plash found under the swan lists every vote on the mill dam. The line for the river has been rubbed by the swan’s feathers.',
    rows:[{label:'Votes held by the mill shareholders',value:6},{label:'Votes held by the bank farms',value:4},{label:'Votes held by the river',value:null}],
    total:{label:'Votes on the dam, by the deed',value:13},unit:'votes',
    clue:'Every vote on the dam is held by the mill, the farms or the river.',answer:3},
  {id:'rushlight-letters',kind:'ledger',title:'The Heron Night Count',region:'Warden Reed',
    lore:'Dorcas Wrenlow keeps the count of every letter rolled into rushlight on Heron Night. The line for the letters lost to the oil has burned through the page.',
    rows:[{label:'Letters delivered whole',value:23},{label:'Letters delivered one word at a time',value:11},{label:'Letters lost to the oil',value:null}],
    total:{label:'Letters rolled into rushlight',value:40},unit:'letters',
    clue:'Every letter came out of the rushlight whole, in pieces, or not at all.',answer:6},
  {id:'ninth-mile-seats',kind:'ledger',title:'The Seats of the Ninth Mile',region:'The Graven Road',
    lore:'Selda Ditch counts the places carved in the edge of the Ninth Mile table. The line for the strangers’ seats has worn off her slate.',
    rows:[{label:'Seats with a living guest',value:11},{label:'Seats called by name for the missing',value:14},{label:'Seats kept for strangers',value:null}],
    total:{label:'Places carved in the table edge',value:30},unit:'seats',
    clue:'Every carved place is held by a guest, a missing name, or a stranger.',answer:5},
  {id:'milestone-faces',kind:'dial',title:'The Two Faces of a Milestone',region:'The Graven Road',
    lore:'Clara Tuff washes only one face of certain milestones. Her card for the stretch above the canyon tells her which face to scrub and which to leave mossy.',
    rings:[{label:'Scrub clean',faces:['the face towards the inn','the face towards the canyon']},{label:'Leave the moss on',faces:['the face towards the inn','the face towards the canyon']}],
    clue:'Travellers read the face that looks towards the inn. The moss that shows the old road grows on the canyon face.',
    answer:[0,1]},
  {id:'pack-bell-pair',kind:'bells',title:'The Mule String',region:'The Graven Road',
    lore:'Dilan Mire’s pack bells go in pairs, a note apart, so a mule can follow its mate. Ring the string in the order the mules walk, so each pair finds the other.',
    bells:[{id:'lead',label:'The lead mule',pitch:392},{id:'lead-mate',label:'The lead mule’s mate',pitch:440},{id:'tail',label:'The tail mule',pitch:262},{id:'tail-mate',label:'The tail mule’s mate',pitch:294}],
    clues:[{text:'The lead mule walks first.',rule:['first','lead']},
      {text:'Its mate walks straight behind it.',rule:['next','lead','lead-mate']},
      {text:'The tail mule’s mate brings up the rear.',rule:['last','tail-mate']}],
    order:['lead','lead-mate','tail','tail-mate']},
  {id:'hay-count',kind:'ledger',title:'Kell Oren’s Two Counts',region:'Graven March',
    lore:'Kell Oren measures the muster’s winter hay and checks every stack twice. His slate for the western stack has been smudged by a wet sleeve.',
    rows:[{label:'Bales in the eastern stack',value:48},{label:'Bales in the barn loft',value:31},{label:'Bales in the western stack',value:null}],
    total:{label:'Bales cut from the muster meadows',value:112},unit:'bales',
    clue:'Every bale cut from the meadows is in one of the three places.',answer:33},
  {id:'stray-whistle',kind:'bells',title:'Jana Vetch’s Whistles',region:'Graven March',
    lore:'Jana Vetch calls each stray by the pitch that makes it look up. She whistles her rounds in one order so every dog on the March knows its turn. Whistle them in her order.',
    bells:[{id:'collie',label:'The old collie',pitch:523},{id:'lurcher',label:'The lurcher',pitch:440},{id:'terrier',label:'The terrier',pitch:587},{id:'hound',label:'The cairn hound',pitch:220},{id:'pup',label:'The pup',pitch:659}],
    clues:[{text:'The old collie is called first. She has earned it.',rule:['first','collie']},
      {text:'The cairn hound is called last, from the stones.',rule:['last','hound']},
      {text:'The pup comes straight after the terrier, always on its heels.',rule:['next','terrier','pup']},
      {text:'The lurcher is called second.',rule:['at','lurcher',1]}],
    order:['collie','lurcher','terrier','pup','hound']},
  {id:'compass-north',kind:'dial',title:'The Survey’s North',region:'Graven March',
    lore:'Rowan Glass keeps north for the Far Mile Survey. His compass card has two rings, and the Survey’s maps can only be ruled once it is set to where north really lies.',
    rings:[{label:'North lies',faces:['at the sleeping chair','at the pole star','at the long table']},{label:'Off by',faces:['nothing','three degrees','half an inch']}],
    clue:'True north is found from the stars, not from anyone asleep, and the old chair was three degrees off it.',
    answer:[1,1]},
  {id:'six-stools',kind:'ledger',title:'The Mourners’ Stools',region:'Cairnmarket',
    lore:'Belda Strake rents the mourners’ stools by the wake. Her book for the month has lost the line for the stools kept for debtors who paid ahead.',
    rows:[{label:'Stools rented at wakes',value:23},{label:'Stools lent free to widows',value:4},{label:'Stools kept for debtors who paid ahead',value:null}],
    total:{label:'Stool-nights in the book this month',value:30},unit:'stool-nights',
    clue:'Every stool-night was rented, lent, or kept.',answer:3},
  {id:'water-rent',kind:'ledger',title:'Perris Hake’s Rent Book',region:'Sluice Chapel',
    lore:'Perris Hake collects water rent by the inch the flood stands in each part of the chapel. The font line ran the night the bride signed.',
    rows:[{label:'Inches standing in the nave',value:14},{label:'Inches standing in the aisle',value:9},{label:'Inches standing in the font',value:null}],
    total:{label:'Inches the chapel owes for',value:30},unit:'inches',
    clue:'Every inch the chapel owes for stands in the nave, the aisle or the font.',answer:7},
  {id:'hinge-notes',kind:'bells',title:'Len Hodges’s Four Doors',region:'Sluice Chapel',
    lore:'Every door in the Sluice Chapel sings a note of Anka’s lullaby. Tune the hinges in the order that lets them sing it together.',
    bells:[{id:'vestry',label:'The vestry door',pitch:392},{id:'choir',label:'The choir door',pitch:440},{id:'west',label:'The west door',pitch:494},{id:'font',label:'The font door',pitch:330}],
    clues:[{text:'The vestry door gives the first note. Len always starts there.',rule:['first','vestry']},
      {text:'The font door gives the last note, where the lullaby settles.',rule:['last','font']},
      {text:'The west door answers straight after the choir door.',rule:['next','choir','west']}],
    order:['vestry','choir','west','font']},
  {id:'heel-map',kind:'dial',title:'Cale Pinner’s Heel Map',region:'Hollow Abbey',
    lore:'Cale Pinner cuts the way out of the hospice into the heel of every shoe left behind. Set the two rings to where the hidden novice lies.',
    rings:[{label:'Ward',faces:['the east ward','the west ward','the cellar ward']},{label:'Bed',faces:['the first bed','the twelfth bed','the last bed']}],
    clue:'Hewin built the bed beneath in the west ward, under the last bed in the row.',
    answer:[1,2]},
  {id:'gate-rain',kind:'ledger',title:'Mateo Spelt’s Rain Ledger',region:'Hollow Abbey',
    lore:'Mateo Spelt measures the gate rain by the bucket. The Order wants to know how much leaves for the garden beyond the seal.',
    rows:[{label:'Buckets run off the gate tower gutter',value:12},{label:'Buckets kept in the abbey cistern',value:20},{label:'Buckets carried past the seal to the garden',value:null}],
    total:{label:'Buckets of rain on the gate in a storm',value:41},unit:'buckets',
    clue:'Every bucket that falls on the gate runs off, is kept, or goes to the garden.',answer:9},
  {id:'pearl-count',kind:'ledger',title:'Gwen Skerry’s Pearl Belt',region:'Gloamharbor',
    lore:'Gwen Skerry counts souls aboard with a belt of pearl counters. The belt is short one pearl and she does not remember spending it.',
    rows:[{label:'Pearls on the belt now',value:27},{label:'Pearls Gwen remembers slipping overboard',value:4},{label:'Pearls gone without her',value:null}],
    total:{label:'Pearls the belt was strung with',value:32},unit:'pearls',
    clue:'Every pearl strung on the belt is still on it, or went overboard with or without her.',answer:1},
  {id:'signal-flag',kind:'dial',title:'Sana Blot’s First Flag',region:'Gloamharbor',
    lore:'Sana Blot keeps the faded stripe of a ship’s first signal flag. Set the frame to the stripe and the colour that say who the ship was before anyone named her.',
    rings:[{label:'Stripe',faces:['the top stripe','the middle stripe','the bottom stripe']},{label:'Colour',faces:['cobalt','faded red','white']}],
    clue:'A first flag’s oldest stripe sits lowest, where the halyard rubs, and red fades first.',
    answer:[2,1]},
  {id:'quay-tunes',kind:'bells',title:'Faron Lusk’s Quay Tunes',region:'Gloamharbor',
    lore:'Faron Lusk’s tunes came back from the Prince’s throats out of order. Sing the quays back in the order the porters walk them.',
    bells:[{id:'fish',label:'The fish quay',pitch:330},{id:'salt',label:'The salt quay',pitch:392},{id:'timber',label:'The timber quay',pitch:440},{id:'packet',label:'The packet quay',pitch:523}],
    clues:[{text:'The packet quay is sung last, where the boats come in from the reef.',rule:['last','packet']},
      {text:'The salt quay comes straight after the fish quay.',rule:['next','fish','salt']},
      {text:'The timber quay is sung third.',rule:['at','timber',2]}],
    order:['fish','salt','timber','packet']},
  {id:'north-dial',kind:'dial',title:'Polly Ven’s North',region:'Salt Waste',
    lore:'Polly Ven sings north and the caravan needle follows her. Set the needle to the octave and the bearing she sings when the captain asks about home.',
    rings:[{label:'Octave',faces:['low','middle','high']},{label:'Bearing',faces:['north','east','west']}],
    clue:'Home is north, sung an octave high, and only when Garth asks.',
    answer:[2,0]},
  {id:'spring-cups',kind:'ledger',title:'Coryn Flint’s Cups',region:'Salt Waste',
    lore:'Coryn Flint leaves cups along the hidden path to her spring. Some went out on the road with the physician’s cure.',
    rows:[{label:'Cups on the hidden path',value:18},{label:'Cups at the spring',value:6},{label:'Cups gone out on the road',value:null}],
    total:{label:'Cups Coryn owns',value:35},unit:'cups',
    clue:'Every cup Coryn owns is on the path, at the spring, or out on the road.',answer:11},
  {id:'kitchen-door',kind:'dial',title:'Kilda Merren’s Kitchen Door',region:'Salt Waste Frontier',
    lore:'Kilda Merren charts the White Wells waterline on her mother’s kitchen door. Set the rings to the mark that rose instead of falling.',
    rings:[{label:'Row',faces:['the top row','the middle row','the bottom row']},{label:'Mark',faces:['the first mark','the second mark','the third mark']}],
    clue:'The marks fall down the door year by year, so the newest sit in the bottom row, and the one that rose was the first of three.',
    answer:[2,0]},
  {id:'rod-measure',kind:'ledger',title:'Berm Collet’s Measuring Rod',region:'Salt Waste Frontier',
    lore:'Berm Collet shortened the White Wells measuring rod by a hair every market day. The council has the old rod to compare.',
    rows:[{label:'Hairs shortened on ordinary market days',value:52},{label:'Hairs shortened the day after Tamsin',value:2},{label:'Hairs still on the rod',value:null}],
    total:{label:'Hairs the rod measured when it was cut',value:300},unit:'hairs',
    clue:'Every hair of the rod as it was cut is still on it, or was shortened away.',answer:246},
  {id:'star-order',kind:'bells',title:'Uma Serr’s Star Names',region:'Salt Waste Frontier',
    lore:'Uma Serr guides travellers by the stars they taught her names for. Sing them in the order they rise over the erased road.',
    bells:[{id:'cup',label:'The Cup',pitch:262},{id:'drover',label:'The Drover',pitch:330},{id:'refuge',label:'The Refuge Star',pitch:392},{id:'needle',label:'The Needle',pitch:494},{id:'shade',label:'The Shade',pitch:440}],
    clues:[{text:'The Cup rises first, low in the east.',rule:['first','cup']},
      {text:'The Refuge Star rises last, after everything else is up.',rule:['last','refuge']},
      {text:'The Shade follows straight after the Needle.',rule:['next','needle','shade']},
      {text:'The Drover rises second.',rule:['at','drover',1]}],
    order:['cup','drover','needle','shade','refuge']},
  {id:'seven-bunks',kind:'ledger',title:'Skalt Bolt’s Off-Cuts',region:'Veil Coast',
    lore:'Skalt Bolt keeps every off-cut from the bunks he builds. Osse wants enough for a cradle.',
    rows:[{label:'Planks in the six ordinary bunks',value:36},{label:'Planks in the seventh bunk',value:8},{label:'Planks left for the cradle',value:null}],
    total:{label:'Planks Skalt bought for the bunk room',value:49},unit:'planks',
    clue:'Every plank Skalt bought went into a bunk or is left for the cradle.',answer:5},
  {id:'gate-ages',kind:'ledger',title:'Orvis Cole’s Arrivals',region:'Ember Gate',
    lore:'Orvis Cole keeps the arrival book at Ember Gate. The census wants to know how many arrivals came back younger than they went in.',
    rows:[{label:'Arrivals who came back the same age',value:58},{label:'Arrivals who came back older',value:7},{label:'Arrivals who came back younger',value:null}],
    total:{label:'Arrivals through the gate this year',value:83},unit:'arrivals',
    clue:'Every arrival came back the same age, older, or younger.',answer:18},
  {id:'glass-beads',kind:'dial',title:'Gorse Waylan’s Ten Beads',region:'Ember Gate',
    lore:'Gorse Waylan strings a numbered glass bead for each test a guild apprentice passes. Set the rings to the bead he stamped twice.',
    rings:[{label:'Bead',faces:['the first bead','the fifth bead','the tenth bead']},{label:'Stamp',faces:['stamped once','stamped twice','not stamped']}],
    clue:'He filled the empty last place by stamping it twice.',
    answer:[2,1]},
  {id:'appeal-order',kind:'bells',title:'Olo Bestwick’s Appeals',region:'Salt Watch',
    lore:'Olo Bestwick carries five appeals in his sack. Hear them in the order that keeps the strongest from being spoiled by the weakest.',
    bells:[{id:'well',label:'The well thief',pitch:262},{id:'tear',label:'The tear tax debtor',pitch:294},{id:'wheel',label:'The wheelwright',pitch:330},{id:'shadow',label:'The fever shadow',pitch:392},{id:'widow',label:'The salt widow',pitch:440}],
    clues:[{text:'The weakest case, the well thief, is heard first, while the captain is still hungry.',rule:['first','well']},
      {text:'The fever shadow is heard last, the strongest of all.',rule:['last','shadow']},
      {text:'The wheelwright is heard straight after the tear tax debtor.',rule:['next','tear','wheel']},
      {text:'The salt widow is heard fourth.',rule:['at','widow',3]}],
    order:['well','tear','wheel','widow','shadow']},
]);

export const puzzleById=id=>puzzles.find(p=>p.id===id)??null;
export const puzzleKinds=Object.freeze(['bells','ledger','dial']);

// Is this answer right? bells: an array of bell ids. ledger: a number.
// dial: an array of face indices, one per ring.
export function checkAnswer(p,answer){
  if(!p)return false;
  switch(p.kind){
    case 'bells':return Array.isArray(answer)&&answer.length===p.bells.length
      &&new Set(answer).size===answer.length&&answer.every(b=>p.bells.some(x=>x.id===b))&&fitsRules(p,answer);
    case 'ledger':{const n=typeof answer==='string'?Number(answer.trim()):answer;return Number.isInteger(n)&&n===p.answer;}
    case 'dial':return Array.isArray(answer)&&answer.length===p.rings.length&&answer.every((v,i)=>v===p.answer[i]);
    default:return false;
  }
}

// What the clues prove about a bell puzzle: every order that fits them.
export function bellOrders(p){
  const out=[],ids=p.bells.map(b=>b.id);
  const walk=(left,acc)=>{
    if(!left.length){if(fitsRules(p,acc))out.push(acc);return;}
    for(const id of left)walk(left.filter(x=>x!==id),[...acc,id]);
  };
  walk(ids,[]);
  return out;
}

// A content check, run by the tests: throws on the first bad puzzle.
export function checkPuzzles(list=puzzles){
  const ids=new Set();
  for(const p of list){
    if(!p.id||ids.has(p.id))throw Error('Puzzle id missing or repeated: '+p.id);
    ids.add(p.id);
    if(!puzzleKinds.includes(p.kind))throw Error(p.id+' has an unknown kind');
    if(!p.title||!p.region||!p.lore)throw Error(p.id+' needs a title, region and lore');
    if(p.kind==='bells'){
      for(const c of p.clues)if(!ruleKinds.includes(c.rule[0])||!c.text)throw Error(p.id+' has a bad clue');
      const fits=bellOrders(p);
      if(fits.length!==1)throw Error(p.id+' has '+fits.length+' orders that fit its clues');
      if(fits[0].join()!==p.order.join())throw Error(p.id+' stores the wrong order');
    }
    if(p.kind==='ledger'){
      if(p.rows.filter(r=>r.value===null).length!==1)throw Error(p.id+' must hide exactly one figure');
      const sum=p.rows.reduce((s,r)=>s+(r.value??0),0);
      if(sum+p.answer!==p.total.value||!(p.answer>0))throw Error(p.id+' does not balance');
    }
    if(p.kind==='dial'){
      if(p.answer.length!==p.rings.length||p.answer.some((v,i)=>!(v>=0&&v<p.rings[i].faces.length)))throw Error(p.id+' has an answer off its rings');
      if(p.answer.every(v=>v===0))throw Error(p.id+' opens without turning a ring');
    }
  }
  return true;
}
