// Act III. The Noon Wound.
// Living witnesses have started breathing new endings into Ansa Fan's fan,
// and the Pit feels it. So does the Synod of the First Light, which decides
// that a weakened dark is the moment to restore a full dawn. A full dawn
// would burn away every life that adapted to the dimming. The nine main
// quests of the Sable Reach prototype are canon and are told here, with
// three new routes at Pale Measure and Hollow Abbey. Their choices change the
// scenes that follow and never what can be played.
// Floors: [opponent, name, lore, region if not the route's own].

export const act={id:'act-3',name:'The Noon Wound',
  lore:'The Synod of the First Light has seen the dark weaken and means to restore a full dawn. A wound of daylight has opened over Hearthmere. Everything that adapted to the dimming is about to be called an error.'};

export const known={};

// Any two road climaxes open the act, whichever two they are.
const climaxes=['the-blank-page','unsent-letters','the-returned-shadow','the-kept-light'];

export const routes=[
  {id:'when-noon-came-bleeding',name:'When Noon Came Bleeding',region:'Hearthmere',any:climaxes,need:2,
    lore:'A vertical wound of daylight has opened above Hearthmere. It repairs every building it touches to what it was meant to be, and the residents of each repaired house lose their shadows.',
    hazard:'The noon wound sweeps the street. Keep under the moving shade.',
    before:[['Enoch Vale','My lamp holds a Synod intelligence that forecasts perfectly and without mercy. It says the wound will rebuild the whole quarter by dusk, and nobody living there will be allowed to stay.'],
      ['Nima Sorn','I keep a shade cart circling under it. Do not say the word restored to me until you can name what restoration removed.']],
    floors:[
      ['nima_sorn_keeper_of_one_shadow','One Shadow Pin','Nima keeps the bleeding noon open long enough to rebuild the homes it repairs. The single shadow pinned under her cart is her missing daughter’s, and it points at the Synod procession every noon.'],
      ['latch_vey_counterfactual_lamplighter','The Abandonment List','Latch drills the evacuations and reads Enoch’s abandonment list without leave. He wants every forecast sacrifice made public before it becomes policy.'],
      ['mara_quoin_counter_deed','The Counter-Deed','Mara falsified the deed that saved the family living in a noon-restored house. She is the previous household’s daughter, and the wound wants to give her the house back.'],
      ['roen_fitch_dusk_gardener','The Purity Mark','Roen planted the ward’s first bloom and let the Synod think it spread on its own. He is cultivating a purity mark on his own child, and the wound is ripening it.']],
    choice:{prompt:'The wound hangs over the quarter. Nima’s cart can only cover one thing at a time.',
      options:[
        {id:'keep-the-homes',label:'Let the wound finish the houses, and mark the residents it touches',
          after:[['Nima Sorn','The facades are perfect. Every resident who stood in the light carries a Synod purity mark now. A miracle can be accurate and still be wrong.']]},
        {id:'close-the-wound',label:'Close the wound and leave the quarter in ruins, shadows and all',
          after:[['Enoch Vale','The houses stayed broken and the people kept their shadows. The quarter is a refuge for the shadowed now. My lamp says it was the wrong forecast. I have stopped asking it.']]},
        {id:'share-the-noon',label:'Lead the noon down to Dunmire, so neither place takes all of it',
          after:[['Latch Vey','Half a noon for Hearthmere, half for Dunmire, on a route we walk every day. Nothing is finished, and nobody is erased.']]}]},
    after:[['Nima Sorn','The returning light restores things according to what they were for, not who lives in them now. The Synod calls that mercy.'],
      ['Ansa Fan','And it is not finished. The saint who leads their procession casts two shadows, and one of them has been rescuing the people the other condemns.']]},

  {id:'the-saint-cast-two-shadows',name:'The Saint Cast Two Shadows',region:'Hollow Abbey',requires:['when-noon-came-bleeding'],
    lore:'Saint Vespera leads the Synod’s procession, and her second shadow commits rescues she publicly condemns and executions she swears she never ordered. In the processional ruin the march must ask each Vespera what she did, and may ask each question of only one of them.',
    hazard:'Processional lamps swing between two shadow angles. Step where the shadows cross.',
    before:[['Ilar Rook','I live inside her second shadow and I have seen its crimes. I speak only about what was done in shadow. Ask me about the light and I will turn my back.']],
    floors:[
      ['ilar_rook_unhoused_shadow','The Unhoused Shadow','Ilar lives in Vespera’s second shadow and witnessed what it did. He ordered one of the executions blamed on her, and has never said so in the light.'],
      ['netta_aster','A Living Relic','Netta smuggles people the Abbey labels as objects. Her own bones hold small bells, which makes her sacred property by old law. She knows what it is to be a saint by someone else’s decree.'],
      ['mott_vane','The Invented Saint','Mott has forged so many relic labels that one invented saint has started performing miracles. He wants to know which Vespera is the forgery.'],
      ['saint_vespera_second_shadow','Two Shadows','Saint Vespera stands in the ruin with both her shadows. The ominous one is no demon. It is the mortal woman whose body the Synod used to build the saint.']],
    choice:{prompt:'Both Vesperas wait for the march’s word. Each one is a true continuation of one woman made into a saint.',
      options:[
        {id:'free-the-shadow',label:'Free the second shadow to be its own person',
          after:[['Ilar Rook','She walked out of the saint into the dark, and the dark did not eat her. Two legal persons, and only one of them is holy.']]},
        {id:'keep-the-refuge',label:'Keep the shadow as a supervised refuge for those it saved',
          after:[['Saint Vespera','My shadow keeps its sanctuary, under watch. The people it rescued may stay in it. I will keep pretending not to know.']]},
        {id:'make-her-whole',label:'Make Vespera one saint again, both halves together',
          after:[['Mott Vane','One saint, two memories, no forgeries left. She is less holy and more honest. I preferred her split, but I would.']]}]},
    after:[['Ilar Rook','A Synod saint is a mortal life edited into a law of light. Not a visitor from heaven. Remember that when the next herald rings for you.'],
      ['Ansa Fan','The next one already is. The Deacon of the Bell of Noon has given three stopped villages their seasons back, and each toll costs somebody a friend.']]},

  {id:'the-bell-that-forgot-you',name:'The Bell That Forgot You',region:'Hearthmere',requires:['the-saint-cast-two-shadows'],
    lore:'Deacon Halix restores natural time to three stopped villages, and each toll of his noon bell deletes one relationship from the memory of everyone who hears it. A calendar without anyone who remembers you is another kind of death.',
    hazard:'The noon note rolls through the street as a wall of light. Duck through it between the tolls.',
    before:[['Oren Lusk','I keep three stopped calendars. I can only answer you in dates. Somebody else has to give you the name that goes with each date.']],
    floors:[
      ['oren_lusk_last_calendarer','Three Stopped Calendars','Oren keeps the calendars of three villages that cannot plant or bury in time. Halix once loved him, and still repeats his name because it is the only one the bell has not eaten.'],
      ['nell_orrery_minute_widow','The Stopped Minute','Nell delayed the last second three times, so an outside spouse died and her district family lived. She wants the minute kept.'],
      ['vesper_engine','Three Villages at Dusk','Three villages rang dusk at once in a storm, and their ringers met inside the sound. They ring against the noon bell, and lose a name each time.','Hearthmere'],
      ['deacon_halix_bell_of_noon','The Bell of Noon','Deacon Halix rises, a herald whose voice restores natural law for as long as it rings. He was once a bell revenant. The Synod’s light did not cure him. It taught the memory inside him to preach.']],
    choice:{prompt:'The bell has one toll left. Oren’s name is the last one it has not taken.',
      options:[
        {id:'restore-the-seasons',label:'Let the last toll ring, and the seasons come back',
          after:[['Nell Orrery','Spring came to all three villages at once. Oren knows every date in it. He cannot remember who taught him the first one.']]},
        {id:'silence-halix',label:'Silence the Deacon, and leave time broken',
          after:[['Oren Lusk','The villages are still stopped, and everyone still remembers everyone. I will keep the calendars by hand. Someone has to.']]},
        {id:'send-the-debt-to-the-synod',label:'Make the Synod pay the bell’s debt instead of the villages',
          after:[['Oren Lusk','The seasons came back, and the names the bell needed came out of the Synod’s own roll of saints. Nobody in the villages forgot anyone. Some saints have become very quiet.']]}]},
    after:[['Oren Lusk','Halix’s noon runs on remembered order. Time comes back by eating the relationships that prove anything ever changed.'],
      ['Ansa Fan','The Synod will want everything that adapted to the dark made right. The Princes of the Living Dark have hidden a whole village from it, inside a body.']]},

  {id:'the-door-in-mothers-rib',name:'The Door in Mother’s Rib',region:'Dunmire',requires:['the-bell-that-forgot-you'],
    lore:'Under the Innermost Village, a refugee village has lived safe inside Mother Nacre for centuries. Its residents were never told how much time passed outside. Now they want the door in her rib opened, though the world outside is far older than the one they remember.',
    hazard:'The arteries pulse in a slow beat. Cross between the beats or be carried.',
    before:[['Mother Nacre','I keep every life the returning sun would call an error. I have never told them how long they have been inside me. Tell them yourself, if you think it kind.'],
      ['Ilyen Doorborn','I speak for the village. I talk to you as a child and as an elder, and I will not reconcile the two for you.']],
    floors:[
      ['ilyen_doorborn_outer_age','Speaker for the Outer Age','Ilyen was elected to let every resident choose whether to step into a world centuries older. She was born from Nacre’s own tissue, and may be the sanctuary’s organ rather than its prisoner.'],
      ['tima_vale_twice_born','The Sixteen-Year Ancestor','Tima is a child in body and the ancestor of Hearthmere’s oldest family. She gave the closing order that sealed the village, and her descendants have decided everything since in her absence.'],
      ['orra_rain_in_ribs','The Borrowed Sky','Orra’s lungs forecast the weather inside Mother Nacre. They are also valves, and she has used them to make leaving seem more dangerous than it was.'],
      ['parn_exit_law','The Door That Opens Outward','Parn was born with a rib door that opens only outward. He writes the rules of revocation, and has never felt Mother’s call himself.']],
    choice:{prompt:'The village has voted, each ward on what evidence reached it. The door in Mother’s rib waits.',
      options:[
        {id:'open-the-door',label:'Open the door and let the village into the late world',
          after:[['Tima Vale Twice-Born','We walked out into a world centuries older. My descendants met me at the door, and none of them asked me for orders. I did not give any.']]},
        {id:'make-it-consensual',label:'Keep the sanctuary, but make every stay a choice that can be revoked',
          after:[['Parn Exit-Law','The door opens both ways now. Mother walks, and the village walks with her, and anyone may step off. I have felt her call for the first time. I stayed.']]},
        {id:'keep-it-closed',label:'Let Mother Nacre keep the village closed, and say so aloud',
          after:[['Ilyen Doorborn','Mother keeps us, and everyone now knows it is captivity, called by its name. Some of us are grateful. Some of us are counting the days.']]}]},
    after:[['Ilyen Doorborn','The Living Dark began as shelters built out of bodies, when houses stopped surviving the dark. Protection without an exit is a kinder prison, not a home.'],
      ['Ansa Fan','The Synod has called for a treaty with the dark before it lights the dawn. The dark’s diplomat speaks with thirteen throats.']]},

  {id:'parliament-of-one-mouth',name:'Parliament of One Mouth',region:'Hearthmere',requires:['the-door-in-mothers-rib'],
    lore:'The Prince of Thirteen Throats negotiates the Synod’s treaty, thirteen voices in one body. One of the voices has never consented to being part of the Prince. In the mute amphitheatre the treaty is spoken in a circular cadence, and one silence carries a fourteenth position.',
    hazard:'The cadence sweeps round the amphitheatre. Stand still in the silence and move when the voices speak.',
    before:[['Sava Quiet','I record consent without paraphrase. Do not call two voices a group in front of me. I surrendered my own voice to the vanished sun so I could hear the votes nobody speaks.'],
      ['The Prince of Thirteen Throats','Thirteen of us, and one treaty. Perfect representation. Ask any of us.']],
    floors:[
      ['sava_quiet_thirteenth_auditor','The Thirteenth Rest','Sava can tell consent from perfect imitation. She will not let the treaty be spoken until she has heard every voice refuse it once.'],
      ['gannet_triune_veto_clerk','Three Continuities','Gannet comes from a town whose three councils must agree before a well is opened. He wrote all three famine votes in different hands and still does not know if it was legitimate.'],
      ['della_quorum_unseated_cost','The Unseated Cost','Della writes the standing rules of the treaty. She drafted the rule that shut out a claimant and disguised it as an engineering definition.'],
      ['iro_pennant_without_wind','Pennant Without Wind','Iro makes collective movement readable without a majority summary. Her pennant is the preserved shadow of the Prince’s first refugee road-engine.']],
    choice:{prompt:'Twelve voices say yes. The thirteenth has never been asked whether it wants to be a voice at all.',
      options:[
        {id:'ratify-with-dissent',label:'Ratify the treaty and record the dissent in full',
          after:[['Sava Quiet','Ratified, with one voice recorded refusing, word for word. The Prince is a polity now. It cannot pretend it is unanimous ever again.']]},
        {id:'release-the-voices',label:'Release the stolen voices and let the treaty fail',
          after:[['Iro','The voices left. The Prince is smaller and the treaty is gone. Perfect representation is still violence if the represented cannot leave.']]},
        {id:'give-the-sun-voice-the-vote',label:'Give the oldest voice, the one from before the dimming, the casting vote',
          after:[['Gannet Triune','The oldest voice voted, and named the law that separated light from darkness. Nobody in the amphitheatre was ready to hear it.']]}]},
    after:[['Sava Quiet','One voice inside the Prince is older than the dimming. It can name the law that split light from dark. Wound-Scribe Keth has been trying to prove the same thing for years.'],
      ['Ansa Fan','Then go to his archive. He says mortals chose the dark. The Synod would very much like that to be untrue.']]},

  {id:'the-archive-of-open-wounds',name:'The Archive of Open Wounds',region:'Hearthmere',requires:['parliament-of-one-mouth'],
    lore:'Wound-Scribe Keth records history as reversible injuries. He offers proof that mortals consented to taking the sun apart, but the record can only be read by giving its original pain to living witnesses. No witness may carry two wounds, and every wound left unassigned redacts part of the truth.',
    hazard:'The hinged margins swing open and shut along the archive. Pass each one while it is closed.',
    before:[['Mira Drel','I carry the most disputed wound in the archive, Margin Four. I tell you where a fact hurts before I tell you what it proves. I will not call suffering evidence without someone to bear it.']],
    floors:[
      ['mira_drel_bearer_of_margin_four','Margin Four','Mira volunteered to carry Margin Four. She wants to publish proof that her ancestors chose the dimming. Margin Four records no vote at all.'],
      ['cail_orren_executor_face_without_body','The Face Without a Body','Cail is probate advocate for the mortal whose face the Synod made Seraphel Orr wear. He wants restitution without inventing wishes for a victim who never finished testifying.'],
      ['bessa_vein_weather_bailiff','The Suppressed Observation','Bessa tests forecasts before Charnel weather makes them binding. She once suppressed a reading that would have saved her own family, and still calls it procedure.'],
      ['wound_scribe_keth','Historian of What Hurt','Wound-Scribe Keth records history as reversible injuries so victors cannot make pain disappear. His oldest wound proves mortals helped take the sun apart.']],
    choice:{prompt:'The four margins are open. Keth asks who will carry what they say.',
      options:[
        {id:'publish-it-all',label:'Publish the whole record and let the witnesses carry the pain',
          after:[['Mira Drel','The whole record is public. Four of us carry what it cost. A painless history is usually the victor’s preferred injury.']]},
        {id:'withhold-a-margin',label:'Publish what can be borne, and leave Margin Four unread',
          after:[['Wound-Scribe Keth','Three margins public, one sealed. The record is true as far as it goes, and dangerous where it stops.']]},
        {id:'carry-it-yourself',label:'Carry the pain yourself, and keep the record private',
          after:[['Cail Orren','The march carries it now, privately. The record exists, and so does the person who knows it. That will matter at the end.']]}]},
    after:[['Wound-Scribe Keth','The old world took its own sun apart, to stop a divine empire using daylight as compulsory truth. The Synod is building that sun again.'],
      ['Ansa Fan','Their dawn engine sits at Pale Measure. The only safe road to it runs through the Maw.']]},

  {id:'mercy-has-a-mouth',name:'Mercy Has a Mouth',region:'Cinderward',requires:['the-archive-of-open-wounds'],
    lore:'The only safe road to the Synod’s dawn engine passes through the restrained Maw, an old enemy weapon that has learned restraint. It asks the march to trust that it can carry them without feeding. Every lamp lit inside it shows the way and makes it hungrier.',
    hazard:'Each light lit inside the Maw stirs its hunger. Move in the dark between the lamps.',
    before:[['Fenn Vargo','I count teeth, and only after mercy. A promise is not evidence until the count changes.'],
      ['The Maw Behind Mercy','I will carry you. I would like to be trusted with something fragile without eating it, once.']],
    floors:[
      ['fenn_vargo_counter_of_teeth','The Count of Teeth','Fenn provisions expeditions through the Maw. His ration holds his own childhood under another name, sentenced so the adult could claim innocence.'],
      ['vekh_tallowmouth_appetite_assessor','A Mouth Without Teeth','Vekh measures restraint and contracts fear labour for the Charnel. His sealed mouth has no teeth. He survived by faking an appetite big enough to earn protection.'],
      ['orra_dell_night_invitations','Night Invitations','Orra issues revocable household invitations to the Hunger. Her own invitation has no end date, because she cannot bear another family carrying the first night alone.'],
      ['maw_behind_mercy','The Maw Behind Mercy','The Maw rises, an ancient weapon that has learned to wait. Its endless interior holds the missing dark half of the First Light, the only vessel that could finish the Synod’s sun.']],
    choice:{prompt:'Halfway through, the Maw stops. One companion is hidden in the dark, and the Maw can smell three memories it could eat instead.',
      options:[
        {id:'trust-its-restraint',label:'Trust the Maw to carry everyone without feeding',
          after:[['Fenn Vargo','It carried us. The count changed. Trust is not certainty that hunger is gone. It is a risk, negotiated, with teeth.']]},
        {id:'feed-it-a-memory',label:'Feed it one chosen memory, so nobody is at risk',
          after:[['Vekh Tallowmouth','It ate one memory, gently, and let us through. Somebody here no longer remembers a birthday. They say they do not miss it.']]},
        {id:'cut-an-exit',label:'Cut an emergency exit through its side',
          after:[['Orra Dell','We came out through a wound we made. The Maw let us. It will carry that scar into whatever comes next.']]}]},
    after:[['Fenn Vargo','The Maw holds the dark half of the First Light. Any sun that is safe to live under may need it.'],
      ['Ansa Fan','Pale Measure, then. Before the Synod lights anything, the Weigh House wants a seed test.']]},

  {id:'the-seed-test',name:'The Seed Test',region:'Pale Measure',requires:['mercy-has-a-mouth'],
    lore:'The handful paid back on every Pale Measure seed loan goes into a gold-lined box in the Weigh House. It was opened once, in the drought year. The Synod wants it opened again, to sow the terraces under a full dawn, and the Assize says seed sown under a new sun has to pass a test first.',
    hazard:'Seed scatters from the box in gusts. Step out of the drift before it buries your feet.',
    before:[['Lysanne Chip','I keep the coal accounts for Orr’s little sun. It has eaten nothing for three days. If it is starving, it is not ready to sow anything.']],
    floors:[
      ['lysanne_chip','The Little Sun Has Not Eaten','Lysanne’s forehead is black with figures. She will not let the seed out of the box until the little sun has eaten.'],
      ['bel_crowfoot','Crumbs in Her Sleeves','Bel bakes for the court and hides the crumbs in her sleeves to keep her brother out of debt. She has hidden a handful of the old seed the same way.'],
      ['taro_glen','The Smallest Mouse','Taro taught the smallest mouse to smell forged weights. It has smelled something wrong in the gold-lined box.'],
      ['linnet_gowe','The Colony Under the Bench','Linnet keeps a colony of trained mice under the court bench. They have been eating the seed meant for the dawn, one grain at a time, and only the grains that would not grow.']],
    after:[['Taro Glen','Half the luck handful was false seed, swapped in by the Synod to show that only a full dawn could make the terraces bear. The mice ate the false grains. The rest is real, and it grows in the dimming.'],
      ['Ansa Fan','Then the Weigh House should hear it. Testimony in one pan, the speaker’s seal in the other.']]},

  {id:'the-weigh-house',name:'The Weigh House',region:'Pale Measure',requires:['the-seed-test'],
    lore:'The Assize of Weights puts testimony in one pan and the speaker’s seal in the other. The Synod has brought its case for a full dawn to the brass balance, and the march has brought the seed.',
    hazard:'The great balance tips as each weight is laid. Keep to the side that rises.',
    before:[['Ursella Finch','I count the crumbs in a baker’s beard before I call a loaf light. I will count every grain of this case.']],
    floors:[
      ['ursella_finch','Judge of Bread by Weight','Ursella judges bread by weight with a stiff linen bib and a wide mouth. She will not weigh the Synod’s case until she has weighed yours.'],
      ['merrin_dale','Weights That Smell of Cinnamon','Merrin casts illegal brass ounces in pastry moulds. The Synod’s seal sits on one of her weights.'],
      ['odo_thresher','Judicial Tea','Odo slips cinnamon into every cup when the mice appear. He has poured tea for the Synod’s advocates all morning, and smelled cinnamon every time.'],
      ['tava_orr_weight_clerk','Command Residue','Tava measures the residue of commands left in materials, not testimony. She has measured the Synod’s seal and found an order still in it.']],
    after:[['Tava Orr','The Synod weighted its own seal. The balance was never going to tip against a full dawn. Now it has, in front of the whole Assize.'],
      ['Ansa Fan','The Synod has gone to Hollow Abbey. A pilgrim brought barley there and read a shutter clause aloud at dawn. Both sides say the other caused what came next.']]},

  {id:'the-unfinished-clause',name:'The Unfinished Clause',region:'Hollow Abbey',requires:['the-weigh-house'],
    lore:'The Abbey of the Last Clause copies its binding sentence inside shutters, and finishes it only in the dark. A pilgrim brought Synod barley to Hollow Abbey and read a shutter clause aloud at dawn. The Abbey and the Synod each say the other caused what followed.',
    hazard:'Shutters bang open along the cloister and let the dawn in. Stay in the dark between them.',
    before:[['Seln Clause','I am an advocate for the sentence that binds the Last Bell. I was born in Hearthmere under a name the Ledger later erased. I know what an unfinished sentence does to a person.']],
    floors:[
      ['seln_clause','The Binding Sentence','Seln wants to finish the sentence that binds the Last Bell, and to persuade a settlement to accept erasure of its own will. The clause read at dawn was his.'],
      ['moira_quiet','Three Invented Vows','Moira records every vow broken in the Abbey. She invented three historical vows to hide that the founders gave nothing up at all.'],
      ['exact_word_adept','One Binding Word','She kept her tongue but speaks only one binding word in her whole life. She has been saving it for this clause.'],
      ['cantor_oss','Voice Beneath Stone','Cantor Oss rises, the buried cantor who feeds preserved names into the Last Bell until memory becomes hunger. The clause read at dawn woke him.']],
    choice:{prompt:'The Abbey and the Synod both wait to hear which of them the march blames for the clause read at dawn.',
      options:[
        {id:'blame-the-synod',label:'Name the Synod, whose barley carried the pilgrim to the door',
          after:[['Moira Quiet','The Abbey is satisfied, and the Synod is furious. Neither will forgive the march, and both will remember it at the crucible.']]},
        {id:'blame-the-abbey',label:'Name the Abbey, whose clause was left unfinished in the light',
          after:[['Seln Clause','The Abbey takes the blame. I will finish the sentence in the dark, as it was meant to be finished, and nobody will read it aloud again.']]},
        {id:'blame-neither',label:'Name neither, and read the whole clause aloud in the dark',
          after:[['Ader Coil','The whole clause, read in the dark, by everyone at once. It bound nothing. It was only a sentence after all.']]}]},
    after:[['Seln Clause','A clause read at dawn is a clause the light can claim. The Synod meant to claim the Last Bell with it, to ring in the full dawn.'],
      ['Ansa Fan','Then the engine is ready. Tor Vannic says he can give it an off-switch. Go and see what that costs.']]},

  {id:'the-engine-with-an-off-switch',name:'The Engine With an Off-Switch',region:'Pale Measure',requires:['the-unfinished-clause'],
    lore:'Tor Vannic sabotaged the first restoration, and the dusk it caused killed a whole migration he meant to save. He can give the dawn engine a mortal off-switch, but only by making its shutdown depend on one fallible person staying alive.',
    hazard:'Three small dawns flare at once across the forge. Keep out of the brightest.',
    before:[['Pella Vein','I describe only prior failures. Every design you show me, say first which death it is willing to repeat.'],
      ['Tor Vannic','A god with an off-switch is a machine. A machine without one is a god by negligence.']],
    floors:[
      ['tor_vannic_defector_of_dawn','Defector of Dawn','Tor knows how to wound laws of light. He wants a sunrise with an off-switch, and he knows what it costs when one fails.'],
      ['pella_vein_keeper_of_last_failure','The Last Failure','Pella stress-tests every shutdown design. Tor’s failed dusk did not take her hand. She removed it later, so someone would always carry the evidence.'],
      ['meret_spall_night_engineer','The Service Dark','Meret’s skin turns to stone in daylight. She falsified the restart time so altered technicians could inspect the engine in the dark.'],
      ['jorem_mortality_bearer','The Person Allowed to Resign','Jorem was chosen to carry the mortal shutdown office. He can resign it, and every faction calls that freedom a catastrophe.']],
    choice:{prompt:'The engine can be built three ways. Somebody, or nobody, will hold the switch.',
      options:[
        {id:'hold-it-yourself',label:'Hold the off-switch yourself',
          after:[['Pella Vein','The march holds the switch. One fallible person, alive, carrying a sunrise. I have written down how that fails. I hope I never read it.']]},
        {id:'share-the-veto',label:'Give every settlement a share of the veto',
          after:[['Jorem Mortality-Bearer','Every settlement holds a piece of the switch. None of them will agree. That is the point. I resigned this morning, and nothing broke.']]},
        {id:'no-shutdown',label:'Build it without any off-switch at all',
          after:[['Tor Vannic','No switch. A god by negligence. I built it because you asked. I will be standing next to it when it goes wrong.']]}]},
    after:[['Tor Vannic','Restoration is an engineered process with owners and failure modes, not a prophecy. The Arch-Lumen knows it, and is waiting at the crucible.'],
      ['Ansa Fan','Everything carried this far will be in that room: every choice, every cost. It is time to see what kind of sun the march has made room for.']]},

  {id:'a-sun-small-enough',name:'A Sun Small Enough',region:'Pale Measure',requires:['the-engine-with-an-off-switch'],
    lore:'At the crucible at the late world’s edge, Arch-Lumen Seraphel Orr means to rebuild a sun small enough to warm the march without judging it. Laws of warmth, truth, growth and admission orbit a crucible the size of a hand, and every cost the march made someone else carry speaks as a witness.',
    hazard:'Four laws orbit the crucible. Step out of the path of the one coming round.',
    before:[['Seraphel Orr','The face behind my veil belongs to the first mortal I burned by accident. I have knelt to every noon since. I want a sun that warms and does not judge. Tell me if one can be made.'],
      ['Solenne Marrow','My bones cast daylight and my skin casts dark. I will answer each of you in the words of the sky that would reject me. I will not tell you there is one answer for everyone.']],
    floors:[
      ['solenne_marrow_child_of_both_skies','Child of Both Skies','Solenne’s body follows two daylight laws that cannot both be true. Separating them would make two living people with the same memories.'],
      ['aurelian_ness','A Sun the Size of a Plum','Aurelian keeps Orr’s furnace with a gold mask round a blistered nose. He keeps a sun no larger than a plum warm in his oven, and guards it with his life.'],
      ['canoness_vael_kindly_knife','The Kindly Knife','Canoness Vael would end every suffering she can name, painlessly. She keeps each memory she removes in the surgical wings on her back, and hears them plead when she sleeps.'],
      ['arch_lumen_seraphel_orr','The Noon That Kneels','Arch-Lumen Seraphel Orr stands at the crucible in his radiant funerary veil, the Synod’s commander and maybe its last ally, holding a sun he is afraid of.']],
    choice:{prompt:'The crucible is ready. The laws that orbit it will take the shape of everything the march has done. Seraphel waits for the word.',
      options:[
        {id:'mortal-dawn',label:'A mortal dawn, with an off-switch and a death in it',
          after:[['Seraphel Orr','A small sun that can end. It warms, it does not judge, and someone can put it out. I have never felt so unafraid of a light.']]},
        {id:'full-restoration',label:'The Synod’s full restoration, whole and bright',
          after:[['Solenne Marrow','The full dawn. It will be very bright and very fair, and everything like me will be called an error in it. I will answer it in its own words, for as long as I can.']]},
        {id:'negotiated-dusk',label:'A negotiated dusk, light and dark in a treaty',
          after:[['Aurelian Ness','Neither dawn nor night. A dusk that has to be agreed every year. The plum-sized sun stays in my oven, warm, until someone asks for it.']]},
        {id:'refuse-the-sun',label:'Refuse the sun, and let the late world go on dying in its own time',
          after:[['Canoness Vael','No sun. The world goes on as it is, slowly. I cannot end that suffering. For the first time I am not sure I should.']]}]},
    after:[['Seraphel Orr','Salvation becomes tyranny exactly where it stops asking who survives it. Whatever sun we made, it asked.'],
      ['Ansa Fan','And while the light was being argued over, nobody was watching the dark. The Vigil of Cold Ash sends word: Hesta Lyle missed a line of her song, and the kiln floor is warm.']]},
];
