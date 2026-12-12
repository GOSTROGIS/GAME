// Authored encounters from the original cast and field guide. Only the reviewed
// model revision with a matching six-clip ledger can enter the opponent list.
// Each boss tier buys ten ordinary ranks, without drawing on the player's marks.
export const ranksPerTier=10;
export const legacyProfiles={
  deacon_halix_bell_of_noon:{
    group:'bosses',name:'Deacon Halix',
    training:{vigor:3,endurance:1,strength:1,dexterity:1,resolve:1,focus:3},
    move:[36,2.29,0,2.57,'The forked wings fan out. Sidestep the pulse.',.67],
    recovery:.83
  },
  mother_nacre_open_rib:{
    group:'bosses',name:'Mother Nacre',
    training:{vigor:4,endurance:1,strength:3,resolve:2},
    move:[38,1.65,0,3.28,'The lower hands open. Leave their grasp.',.87],
    recovery:1.05
  },
  canoness_vael_kindly_knife:{
    group:'bosses',name:'Canoness Vael',
    training:{vigor:2,endurance:1,strength:1,dexterity:3,resolve:1,focus:2},
    move:[41,1.99,0,2.58,'A palm opens. Evade as the wings spread.'],
    recovery:.52
  },
  cathedral_stag:{
    group:'bestiary',name:'Cathedral Stag',region:'Cinderward',
    move:[28,2.47,0,2.45,'The antlers dip. Sidestep the charge.',.72],
    recovery:.89
  },
  orderless_pikeman:{
    group:'bestiary',name:'Orderless Pikeman',region:'Graven March',
    move:[29,1.70,0,2.22,'The banner lifts. Sidestep the surge.',.6],
    recovery:.78
  },
  aisle_floater:{
    group:'bestiary',name:'Aisle Floater',region:'Dunmire',
    move:[36,2.04,0,1.63,'Parallel ripples form an aisle. Step outside.',.64],
    recovery:.72
  }
};
