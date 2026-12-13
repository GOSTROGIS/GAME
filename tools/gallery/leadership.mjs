import assert from 'node:assert/strict';

// Bracketed register keys become links bearing the current name of the officeholder.
// Each deposition also appears in the other party’s list of witnesses.
const testimony = {
  order_of_the_last_bed: ['vesper_cant', 'First physician',
    'The Saints chose Vesper by passing a basin round the ward. Hers were the only hands still warm at the far end. On the night of the theft she asked [bell_wardens] for a breath of silence between strokes. In that breath a patient finished telling her how he wished to be buried. Now [ninth_hour] offers her a whole evening with him if she will say where the other nineteen sleep.'],
  ninth_hour: ['vathriel', 'Celebrant of the inverted mass',
    'His first congregation came willingly. He let the bereaved sit up one more night with their dead. Then he shut the doors and made the dying choose which relative should be made to watch again. The other nineteen knelt when he made a mother beg to take her child’s place and granted her both places. He still needs [order_of_the_last_bed] to answer the prayers. The only soul ever to leave the mass did so inside [charnel_night].'],
  charnel_night: ['mother_nacre_open_rib', 'Host of the innermost village',
    'At the election the princes put an ear to each candidate’s ribs. In Nacre they heard a schoolroom reciting the names of the months. A fugitive from the kiln has since taught those children a thirteenth month, in which nobody dies. She has asked [league_of_remaining_hands] to date a schoolbook for them. The answer would cost her the love of an entire village.'],
  league_of_remaining_hands: ['enoch_last_lamplighter', 'Chair for the hours of darkness',
    'Enoch won by three gloves. Each belonged to a village his own lamp advised him to abandon before the first frost. He carries their oil allowance up the empty road every dusk. Yesterday [noon_exiles] met him halfway with a lantern that cast three separate shadows. He has asked [pale_assize] to try the election before the next allotment, while there is still enough oil to walk home by.'],
  noon_exiles: ['lida_parry', 'Speaker beneath the dial',
    'The free shadows chose Lida at noon by sheltering her bare feet. She keeps their lantern turned to the wall at night so they can walk the old roads in peace. One road ends at the smoked glass of [lucent_synod]. She can read her former owner’s inventory there, down to the little mark he made beside her name each winter she survived.'],
  lucent_synod: ['arch_lumen_seraphel_orr', 'Steward of the captive dawn',
    'Orr once promised [charnel_night] a sunrise so gentle that a child could sleep through it. He tests each smaller sun on a handful of barley and writes the losses down as failures of seed. When [noon_exiles] scratched a year into his glass he remembered an entire winter spent learning to hold a spoon in the hand of the man whose face he wears. He has stopped the sowing in secret.'],

  bell_wardens: ['torren_vale', 'Captain of the seven ropes',
    'The captains gave Torren the last rope after he held it through a night of false alarms with his wound open. His successor must learn when to let go. The page he cut out of the bell was folded round a wet length of hair. He took it to [the_afterward], who asked him to knock on the bronze before he ever rang it again. Someone inside knew the drill.'],
  the_afterward: ['mavis_latch', 'Keeper of the supper door',
    'Mavis settled the first quarrel of the Kin by letting the face behind her shutters cast a vote against her. The two have kept the keys on alternate nights ever since. On the face’s night a party of twenty came in dripping wet, ate nothing and left by the drain. [root_choir] found the keys next morning in the flesh of a pear. One still turned in the lock.'],
  root_choir: ['ulla_spadeley', 'Mother of the hanging orchard',
    'Ulla taught the pickers to leave a fruit alone if it called them by a family name. They gave her the pruning rights when the hungry winter ended. Now the buried pear has sent a root up into the bakehouse of [ember_ledger]. Its little hands press the same mark into every loaf. To cut it loose she would have to recognise which finger wears her daughter’s ring.'],
  ember_ledger: ['maela_voss', 'Keeper of the winter measure',
    'Maela took office with a loaf baked from the last flour in her own house. She divides one just like it at every hearing. When a street struck from the rolls paid tax in warm bread, she ate a slice before [pelt_court] could seal it. For one mouthful she knew every door on the street. She has sent the heel to [bitter_guard] with a request for directions.'],
  pelt_court: ['maud_trefoil', 'First justice on circuit',
    'Maud still carries the registrar’s mittens into every appeal. This time she must wear them herself. Under the lens of [pale_assize] she saw six tiny hoofprints arranged around the whorl of her own thumb. She remembers warming the wax. Who held her paw still? She has yielded the scales and summoned [penny_mourners] to identify whoever bought a funeral for the entire bench. The receipt bears the same whorl.'],
  pale_assize: ['ursella_finch', 'Presiding justice of the balance',
    'Ursella taught the young badger [pelt_court] to weigh a promise by taking a bite from a loaf and swearing to give the loaf back whole. Now the sentence supplied by [exact_word] balances a stolen seal to the grain. She has put a mouse in the evidence box. At dawn the judges will learn which part of the law was written on bread.'],
  exact_word: ['gatewarden_nhal', 'Custodian of the final clause',
    'For nine years Nhal stood in the doorway while the monks voted on whether a threshold was inside or out. They entrusted the seal to the only witness who had endured both answers. The rain inside the helm fell on both sides of the sill. Three spellings of a village have come from [unwritten_roads]. If one belongs to the road between its houses, Nhal can surrender the road to the sentence and let the people walk away.'],
  unwritten_roads: ['vellin_the_unwritten', 'Bearer of the master map',
    'The walkers chose Vellin because he alone came back to apologise when an inn vanished from the road behind him. He gave [mile_widows] his eraser and taught her where to rub. A floury hand has since drawn the inn again on the back of a tax return. He needs [ember_ledger] to keep it unfolded until the last guest leaves.'],

  mile_widows: ['dolly_warmwell', 'Mistress of the empty table',
    'Dolly earned the keys by recognising thirty strangers as kin when the toll men came. She recognised the man who came back for his broth by the way he blew across it. His ticket gives him passage aboard the first ship [drowned_pilots] ever lost. She has put her own coat on his chair. At the next tide she intends to collect him where he boarded.'],
  drowned_pilots: ['bessie_surl', 'Commodore of the seventh tide',
    'The pilots gave Bessie command when she brought a passenger home on the tide she could have kept for herself. She has just drawn her first breath in years. It smells of the broth at the Ninth Mile. She ordered [rime_watch] to douse the shore lights until she knows who has been breathing in her stead and whether they can spare another breath.'],
  rime_watch: ['harlowe_nitt', 'Warden of the winter line',
    'After the three ships followed his funeral lights, the widows elected Harlowe for life. He must light a wick for each lost hand before he lights his own stove. At low water the wrecks spell the name he gave his son. He sent [tide_mothers] the boy’s birth cord and received it back with two fresh knots still running seawater.'],
  tide_mothers: ['liria_whelp', 'Keeper of the birth cords',
    'Liria delivered the first pilot to come home alive and has heard every claim to a second birth since. Three grown men now stand on her steps with the same nick in the ear she gave a child cutting him free of the cord. She has sent [chain_divers] down for three sets of milk teeth. She remembers burying one set in a tobacco tin under the pier.'],
  chain_divers: ['istel_hake', 'Captain of the public chain',
    'Istel sold her cabin fittings to pay the crew who sank her boat. They gave her a length of the public chain for a belt. The bell tongue they hauled up calls for [drowned_pilots] whenever it touches a link. In the salt pane of [glass_witnesses] she saw the matching bell and a man beating on the inside with his fists.'],

  glass_witnesses: ['stellan_kay', 'First witness under glass',
    'Stellan’s silent reflection won him the deciding seat in cases where both sides had sworn to the same lie. The man behind the pane tapped out the caravan distress call on the day [brine_caravan] brought his empty wagon in. Stellan tapped back. Each reply widens the crack by a nail’s breadth. He has moved the bench outside and stayed to take the last statement. Through the crack he can see [black_signal] lifting a hand for silence. His own hand rises with hers.'],
  brine_caravan: ['garth_mora', 'Master of the noon train',
    'Garth won the lead by bringing seven wagons home in a whiteout to the sound of one loose axle. He can still hear it turning under the private cistern of [white_wells]. The wagon that went silent carried the winter ration for [bitter_guard]. He has ordered the train to turn back and pay the driver’s wife a full share for every day the wheel still turns.'],
  white_wells: ['vesta_sill', 'Keeper of the common depth',
    'Vesta let the council drink first on the day they elected her. By the time she lowered the rod the water was a hand too low. She has been paying the difference in stones ever since. A rushlight from [fen_post] lists the names of the thirsty in the order she paid for them. The last name belongs to a driver still drawing wages.'],
  bitter_guard: ['calder_vestry', 'Captain of the winter kitchens',
    'Calder once refused the governor’s salt at the cost of a winter on thin soup. Every kitchen sent him a spoon at his election. He used the smallest to taste the bread from [ember_ledger] and knew the house at once. He slept there as a prisoner. He has given [white_wells] the address of the cistern beneath the nursery and kept the key.'],

  fen_post: ['dorcas_wrenlow', 'Mistress of the last delivery',
    'Dorcas became mistress by carrying a pardon through floodwater between her teeth. Ever since, she reads each message aloud before sealing the wick. The plea to [lock_brethren] sounds different every evening. Once she heard [reed_sisters] answer it from the far bank in the voice of a boy whose pardon she delivered a day late.'],
  lock_brethren: ['anka_mire', 'Voice of the lowest gate',
    'Anka won the choir by teaching the youngest singer to close a gate with a single breath. Now she makes him stand well back. The returning bed is worn down exactly where [the_afterward] once wedged it against the washhouse door. Under the pillow lies the rest of the forbidden hymn in a drowned boy’s hand. She can close the gate forever by singing his name.'],
  reed_sisters: ['ysra_pell', 'Elder at the flood table',
    'Ysra took the head of the table on condition that the empty place be set beside her. The last guest wrote her brother’s name on the table in spilled broth. She sent [fen_post] the sheet of twenty names and kept the pulp caught under his nails. [order_of_the_last_bed] once showed her how to make a fever speak through a reed. She has a single question ready. Who went under in his place?'],

  penny_mourners: ['belda_strake', 'Keeper of the sixth stool',
    'Belda bought the guild its first roof with the pennies she earned walking behind paupers in the rain. The debtor on her sixth stool paid for the court’s funeral in coins still hot from the die. She hid his receipt in a shoe and asked [grave_tithe] to remember his face. On the seat he left the scorch of a wedding ring.'],
  grave_tithe: ['sera_dusk', 'Marshal of the letter cart',
    'Sera lets the bearers dismiss her at any crossroads by setting down their end of the cart. They nearly did when she traded the memory of a debtor’s face for the fare on two mismatched shoes. In one shoe she found a commission for a wedding ring. She wants [cinder_compact] to finish it while she still remembers the size of the hand.'],
  cinder_compact: ['orik_senn', 'Master of the cold furnace',
    'Orik inherited a cupboard full of orders from the dead. The first was for two rings cut from one bell. He delivered one to [cinder_vigil] and kept the other locked in the royal furnace until a porter let it out for a breath. Now [ash_porters] wants him to identify six workers by the mark the same ring has left on each hand. He gave the old casting mould to [brass_ward] in payment for their care.'],
  ash_porters: ['mirla_seton', 'First basket through the gate',
    'Mirla carries the oldest passenger first. Her crew remember the day she lifted a child and felt a lifetime settle on her shoulders. The six workers weigh exactly as much together as that old woman did. She has asked [cinder_vigil] to lend her a wedding quilt for a seventh passenger, the one whose voice comes from the empty basket on the return journey.'],
  cinder_vigil: ['luthra_sift', 'Bride of the night watch',
    'The sleepers chose Luthra because she could wake them by pulling a single thread of her quilt. Each night [ninth_hour] speaks her wedding vows through the crack and waits for the answering promise. She has worked a new line into the hem in the tiny stitches taught her by [penny_mourners]. If she must take him, she takes every soul in his keeping too.'],

  brass_ward: ['dravik_soot', 'First fitter',
    'Dravik held the furnace door open for six men. When [ash_porters] brought the empty basket back he heard his own voice calling from it. He left a hand in the door and came home with the basket. The six elected him at their bedsides. He spent the fee from [cinder_compact] on brass and cast a little of the old bell into each new wrist so the men could feel the shift change. His own arm was a gift from [black_signal]. It fits him badly. Every night it writes out a ward full of names while his good hand fights to hold the paper still. Eira has shown him where the borrowed tune misses a beat. In that instant he can put down the wrench.'],
  black_signal: ['nyx_vey', 'Conductor of the Black Signal',
    'Nyx began as an interpreter for people trapped behind the salt. She could read a plea through a fingertip laid against the pane. When [glass_witnesses] answered a distress call, she felt the hand on the other side answer too. She kept the passage open and sold the first seat beside it to a man who wanted to feel his debtor beg. Now a crown of living nerves lets her conduct the whole theatre. She offered [ninth_hour] twenty willing signatures in exchange for the voices of the Saints. The six brass wrists obey her, but the seventh patient still knows how to refuse. She can make [brass_ward] write his name. She cannot make him finish his song.'],
};

export function readLeadership(registers, cast) {
  const leaders = new Map();
  assert.deepEqual(new Set(Object.keys(testimony)), new Set(registers.map(h => h.id)));
  for (const house of registers) {
    const [id, office, history] = testimony[house.id];
    const cohort = [...house.members, ...cast.filter(p => p.factionId === house.id)];
    const member = cohort.find(p => p.id === id);
    assert(member?.name && office.trim(), 'Missing leader for ' + house.id);
    const parts = history.split(/\[([a-z_]+)\]/);
    assert(parts.length > 1 && parts.every(p => !/[\[\]]/.test(p)), 'Malformed links in ' + house.id);
    leaders.set(house.id, {member, office, parts, witnesses: []});
  }
  assert.equal(new Set([...leaders.values()].map(l => l.member.id)).size, registers.length);
  for (const [house, {parts}] of leaders) {
    for (let i = 1; i < parts.length; i += 2) {
      const other = leaders.get(parts[i]);
      assert(other && parts[i] !== house && !other.witnesses.includes(house), 'Invalid witness in ' + house);
      other.witnesses.push(house);
    }
  }
  // All linked accounts must be reachable from the investigation, even after edits.
  const seen = new Set(['order_of_the_last_bed']);
  for (const key of seen) {
    const {parts, witnesses} = leaders.get(key);
    for (let i = 1; i < parts.length; i += 2) seen.add(parts[i]);
    for (const other of witnesses) seen.add(other);
  }
  assert.equal(seen.size, registers.length, 'Disconnected faction histories');
  return leaders;
}
