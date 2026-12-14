// Kessa's missing shadow is a separate claimant in A Census of Absences.
// Include hidden equipment so changing outfits cannot bring it back.
export function dressShadows(id,model){
  // Solenne carries the two shadows projected by her own bones and skin.
  const casts=id!=='kessa_pale_absence_clerk'&&id!=='solenne_marrow_child_of_both_skies';
  model.traverse(node=>{if(node.isMesh)node.castShadow=casts;});
}

// The two saints stand behind Vesper during Last Absolution. Share unfinished
// downloads across selection changes. Only a failed statue needs a retry.
export function procession(load){
  const statues=['sister-sile','orrin-wake'].map((name,index)=>({name,index}));
  return async opponent=>{
    if(opponent!=='vesper-cant')return [];
    return Promise.all(statues.map(statue=>{
      statue.request??=load(statue.name,statue.index).catch(error=>{
        delete statue.request;
        throw error;
      });
      return statue.request;
    }));
  };
}
