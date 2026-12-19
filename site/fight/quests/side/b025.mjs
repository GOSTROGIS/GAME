// Side quests, batch twenty-five: Hollow Abbey, second pass. The Saints of
// the Last Bed after the second fever, the keepers of the close grave, and
// the smugglers and forgers who saw the saint with two shadows.

export default [
  // The fever ward, after the Second Fever Returns.
  {id:'side:between-both-sleepers',title:'Between Both Sleepers',region:'Hollow Abbey',
    giver:'avice_carrow',requires:['story:the-second-fever-returns'],
    lore:'Avice Carrow saw Vesper move between both sleepers without waking either. Since Vathriel left the ward, Avice has started walking the same path at night, and the sleepers turn towards her.',
    before:[['Avice Carrow','I walk between the beds the way Vesper did. They turn in their sleep to follow me. I do not know if I am comforting them or calling them.']],
    steps:[{do:'win',count:3,opponent:'linen_moth'},{do:'win',count:2,opponent:'cradle_spider'},{do:'choose'}],
    choice:{prompt:'They turn towards her because her footsteps are the first steady thing the ward has heard since the fever.',
      options:[
        {id:'keep-walking',label:'Let Avice keep walking the night path',
          after:[['Avice Carrow','I walk it every night. The sleepers sleep deeper for it. The scar through my eyebrow aches less too.']]},
        {id:'a-night-bell',label:'Hang a quiet bell at each bed so they hear the same steadiness',
          after:[['Avice Carrow','Ysol tested the ropes in silence first. The bells tick like footsteps. I walk anyway, for myself.']]}]},
    after:[['Avice Carrow','A night orderly is a kind of footstep the sick can trust.']],
    reward:{marks:450,artifact:'H00672'}},

  {id:'side:eleven-warm-pillowcases',title:'Eleven Warm Pillowcases',region:'Hollow Abbey',
    giver:'maisy_kepp',requires:['side:between-both-sleepers'],
    lore:'Maisy Kepp carried eleven clean pillowcases to the beds, and one came back warm. The night the fever returned all eleven were warm. They are cool now, and Maisy cannot bring herself to wash them.',
    before:[['Maisy Kepp','Eleven pillowcases that held a fever and gave it back. If I wash them, the ward forgets. If I keep them, the laundry asks where eleven pillowcases went.']],
    steps:[{do:'win',count:3,opponent:'wick_fox'},{do:'timed',seconds:60,opponent:'suture_scorpion'},{do:'choose'}],
    choice:{prompt:'Brig Malvern’s laundry can boil them clean with the names of the eleven patients read over the copper.',
      options:[
        {id:'boil-them',label:'Boil them clean with the names read aloud',
          after:[['Maisy Kepp','Brig read every name. The steam smelled of nothing at all. They are back on the beds, clean, and nobody has run a fever on them since.']]},
        {id:'keep-them',label:'Sew the eleven into one quilt for the ward',
          after:[['Maisy Kepp','A quilt of eleven pillowcases, cool to the touch. It goes on whoever is coldest. They say it is the warmest quilt in the abbey.']]}]},
    after:[['Maisy Kepp','Clean linen is a promise the night will be better. Some linen has to remember the worse nights too.']],
    reward:{marks:450,artifact:'H00670'}},

  {id:'side:the-ward-booked-twice',title:'The Ward Booked Twice',region:'Hollow Abbey',
    giver:'fenn_docket',requires:['side:eleven-warm-pillowcases'],
    lore:'Fenn Docket once booked the warm bed twice to see who would complain. Vathriel booked every bed in the ward twice. The second set of bookings is still in Fenn’s book, in a hand that is not his.',
    before:[['Fenn Docket','Every bed, two names. One name is the patient. The other is the person who would have died in that bed if the saints had not driven him out. They are still on my page.']],
    steps:[{do:'win',count:3,opponent:'testament_crane'},{do:'win',count:2,opponent:'vigil_stag'},{do:'choose'}],
    choice:{prompt:'The second names are the living who were spared. They do not know.',
      options:[
        {id:'tell-them',label:'Write to each of the spared',
          after:[['Fenn Docket','Forty letters in my violet ink. Some came to visit the bed they never lay in. One brought flowers for whoever is in it now.']]},
        {id:'strike-them',label:'Strike the second names and close the double booking',
          after:[['Fenn Docket','Struck through, every one. The page looks like a page again. I keep a copy for myself, for the days I need to know it worked.']]}]},
    after:[['Fenn Docket','A bed clerk books what is. Some nights I book what nearly was.']],
    reward:{marks:500,artifact:'H00671',title:'Clerk of the Double Booking'}},

  // The close grave, after the Close Grave.
  {id:'side:the-eighth-stone-blank',title:'The Eighth Stone Blank',region:'Hollow Abbey',
    giver:'dara_quin',requires:['story:the-close-grave'],
    lore:'Dara Quin restored the names on seven worn stones and left an eighth blank at a family’s request. A name scratched itself onto it the night of the close grave, and the family has come back.',
    before:[['Dara Quin','They asked me to leave it blank because they could not agree on a name. The stone chose one. It is not any of the names they argued over.']],
    steps:[{do:'win',count:3,opponent:'margin_nibbler'},{do:'timed',seconds:55,opponent:'chapel_echo'},{do:'choose'}],
    choice:{prompt:'The name the stone chose is a nickname the dead woman used for herself, that only her sister ever heard.',
      options:[
        {id:'keep-the-name',label:'Keep the name the stone chose',
          after:[['Dara Quin','Her sister read it and laughed out loud at the grave. The family stopped arguing. It is the only stone in the close that makes people smile.']]},
        {id:'carve-all',label:'Carve every name the family argued over, with hers at the top',
          after:[['Dara Quin','Five names on one stone. The one she chose sits on top. The family agrees it is the most accurate stone in the abbey.']]}]},
    after:[['Dara Quin','I restore names. I have learned to ask whose.']],
    reward:{marks:450,artifact:'H00525'}},

  {id:'side:shoes-facing-one-grave',title:'Shoes Facing One Grave',region:'Hollow Abbey',
    giver:'lys_buckle',requires:['side:the-eighth-stone-blank'],
    lore:'Lys Buckle sends one shoe from every pair to the grave cart. The shoes she kept all turned to face the same grave. Since the close grave was settled, they have started to walk towards it.',
    before:[['Lys Buckle','A shoe a night, across my floor and out under the door, towards the close. I sent half of every pair away. The other halves are going after them.']],
    steps:[{do:'win',count:3,opponent:'linen_moth'},{do:'win',count:2,opponent:'processional_ram'},{do:'choose'}],
    choice:{prompt:'The grave they walk to is the common grave where the pauper patients lie, who were buried barefoot.',
      options:[
        {id:'let-them-go',label:'Let the shoes walk to the common grave',
          after:[['Lys Buckle','Forty shoes in rows on the common grave, toes to the headstone. Nobody has moved them. The groundsman sweeps around them.']]},
        {id:'carry-them',label:'Carry the shoes there and set them out properly',
          after:[['Lys Buckle','I carried every one. Paired them as best I could, mismatched. It looked like a crowd waiting to go somewhere. I think they have.']]}]},
    after:[['Lys Buckle','I kept half of every pair to remember the patients by. The shoes remembered better.']],
    reward:{marks:450,artifact:'H00739'}},

  {id:'side:the-last-knot-tied',title:'The Last Knot Tied',region:'Hollow Abbey',
    giver:'enid_cosh',requires:['side:shoes-facing-one-grave'],
    lore:'Enid Cosh wraps the hospice parcels, and a wax print appears after she ties the last knot. Since the close grave, the print has been a fingernail. Now it is a whole hand.',
    before:[['Enid Cosh','A hand on every parcel, pressed in the wax, warm. Small, a woman’s, with a ring. I tie the knot and there it is. I would like to shake it.']],
    steps:[{do:'puzzle',puzzle:'parcel-knots'},{do:'win',count:3,opponent:'chalice_adder'},{do:'choose'}],
    choice:{prompt:'The hand is Vesca Shortcloth’s, keeping the parcels sealed so nothing of the dead is lost in the post.',
      options:[
        {id:'leave-it',label:'Let the hand keep pressing the seals',
          after:[['Enid Cosh','Every parcel sealed by two of us now, one living and one not. Nothing has gone astray since. I tie, she presses.']]},
        {id:'shake-it',label:'Have Enid tie the last knot with her own hand open',
          after:[['Enid Cosh','I left my palm on the wax. Something warm took it, once, and let go. The prints are back to fingernails. I think we have been introduced.']]}]},
    after:[['Enid Cosh','A parcel should arrive the way it was sent. I have help with that now.']],
    reward:{marks:500,artifact:'H00741',title:'Wrapper of Sealed Parcels'}},

  // The saint's shadows, after the Saint Cast Two Shadows.
  {id:'side:bells-in-her-bones',title:'Bells in Her Bones',region:'Hollow Abbey',
    giver:'netta_aster',requires:['story:the-saint-cast-two-shadows'],
    lore:'Netta Aster smuggles people the Abbey labels as objects. Her own bones hold small bells, which makes her sacred property by old Abbey law. She has learned who first classified her.',
    before:[['Netta Aster','It was a registrar who wanted a relic for his chapel. He wrote me down as a reliquary at nine years old. He is still alive, and he still has the entry.']],
    steps:[{do:'win',count:3,opponent:'folio_stalker'},{do:'win',count:2,opponent:'vellum_spinner'},{do:'choose'}],
    choice:{prompt:'The entry can be struck from the register, or kept as evidence against the registrar.',
      options:[
        {id:'strike-it',label:'Strike the entry from the register',
          after:[['Netta Aster','Struck. I am a person in the abbey books. My bones still ring when I run. That part is mine.']]},
        {id:'keep-the-evidence',label:'Keep the entry and bring the registrar before the gate',
          after:[['Netta Aster','Nhal Without Shadow read the entry aloud at the gate. The registrar lost his post. I am still a reliquary on paper. I like being the proof.']]}]},
    after:[['Netta Aster','They wrote people down as objects to own them. I read them back as people.']],
    reward:{marks:450,artifact:'H00072'}},

  {id:'side:the-saint-who-performs-miracles',title:'The Saint Who Performs Miracles',region:'Hollow Abbey',
    giver:'mott_vane',requires:['side:bells-in-her-bones'],
    lore:'Mott Vane has forged so many relic labels that one invented saint has started performing miracles. Now Vespera is understood, the invented saint is the only one on the abbey list who was never a real person, and the sick still ask for him.',
    before:[['Mott Vane','I made him up. Saint Pell of the Third Shelf. He heals warts and finds lost keys. He is the most popular saint in the abbey, and he never existed.']],
    steps:[{do:'win',count:3,opponent:'bell_dust_bat'},{do:'timed',seconds:60,opponent:'margin_nibbler'},{do:'choose'}],
    choice:{prompt:'The miracles are real. They come from the people who believe, not from the label.',
      options:[
        {id:'confess',label:'Have Mott confess the forgery and keep the shrine',
          after:[['Mott Vane','I confessed. The shrine stayed. People still find their keys there. They know now that they found them themselves.']]},
        {id:'give-him-a-life',label:'Have Mott write Saint Pell a real life from the people he helped',
          after:[['Mott Vane','A life made of the people who visited him. It is the truest saint’s life in the archive, and every word is somebody else’s.']]}]},
    after:[['Mott Vane','I forged labels for objects. I seem to have forged a person. He is doing better than I am.']],
    reward:{marks:450,artifact:'H00823'}},

  {id:'side:a-worker-who-can-stop-it',title:'A Worker Who Can Stop It',region:'Hollow Abbey',
    giver:'senn_avir_residue_orderly',requires:['side:the-saint-who-performs-miracles'],
    lore:'Senn Avir is the interrupt orderly, a living worker assigned to stop any authorised use of a donor’s body. A Synod saint is a mortal life edited into a law of light. Senn wants an orderly at every saint’s side.',
    before:[['Senn Avir','Vespera’s second shadow was a woman nobody was allowed to interrupt. Every saint on that list has a mortal under it. Every one should have somebody within reach who can say stop.']],
    steps:[{do:'win',count:3,opponent:'suture_scorpion'},{do:'win',count:2,opponent:'shrine_bison'},{do:'choose'}],
    choice:{prompt:'The abbey will accept one orderly per shrine if the orderlies are paid.',
      options:[
        {id:'train-orderlies',label:'Train an orderly for every shrine',
          after:[['Senn Avir','Twenty orderlies, paid and reachable. Each one has stopped something already. Mostly small things. That is how it should be.']]},
        {id:'one-bell',label:'Hang a stop bell at every shrine that anyone can ring',
          after:[['Senn Avir','A plain bell at every shrine. Anyone can ring it, and the rite halts. It has been rung twice. Both times it was right to.']]}]},
    after:[['Senn Avir','Any use of a person should be stoppable by a person who can reach it.']],
    reward:{marks:500,artifact:'H00821',title:'Orderly Who Can Say Stop'}},
];
