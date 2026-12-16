// Seeded random streams for floors and runs. sfc32 keeps 128 bits of state
// and is cheap in plain JS. Each system draws from its own named stream
// (split), so a new draw in the spawner never moves the layout of a floor
// that a saved run already knows.
function hash(text){
  // cyrb128: spreads a short seed string over four 32-bit words.
  let h1=1779033703,h2=3144134277,h3=1013904242,h4=2773480762;
  for(let i=0;i<text.length;i++){
    const k=text.charCodeAt(i);
    h1=h2^Math.imul(h1^k,597399067);
    h2=h3^Math.imul(h2^k,2869860233);
    h3=h4^Math.imul(h3^k,951274213);
    h4=h1^Math.imul(h4^k,2716044179);
  }
  h1=Math.imul(h3^(h1>>>18),597399067);
  h2=Math.imul(h4^(h2>>>22),2869860233);
  h3=Math.imul(h1^(h3>>>17),951274213);
  h4=Math.imul(h2^(h4>>>19),2716044179);
  h1^=h2^h3^h4;h2^=h1;h3^=h1;h4^=h1;
  return [h1>>>0,h2>>>0,h3>>>0,h4>>>0];
}

export function sfc32(a,b,c,d){
  return ()=>{
    a|=0;b|=0;c|=0;d|=0;
    const t=(a+b|0)+d|0;
    d=d+1|0;
    a=b^b>>>9;
    b=c+(c<<3)|0;
    c=c<<21|c>>>11;
    c=c+t|0;
    return (t>>>0)/4294967296;
  };
}

export function createRng(seed){
  const key=String(seed);
  const next=sfc32(...hash(key));
  for(let i=0;i<12;i++)next();
  const int=n=>{
    if(!(n>0))throw RangeError('int needs a positive bound');
    return Math.floor(next()*n);
  };
  return {
    key,
    next,
    int,
    chance:p=>next()<p,
    pick(list){
      if(!list.length)throw RangeError('pick from an empty list');
      return list[int(list.length)];
    },
    shuffle(list){
      const out=[...list];
      for(let i=out.length-1;i>0;i--){
        const j=int(i+1);
        [out[i],out[j]]=[out[j],out[i]];
      }
      return out;
    },
    split:label=>createRng(key+'/'+label)
  };
}
