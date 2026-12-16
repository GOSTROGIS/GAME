// Free the GPU side of a subtree that is about to be dropped: geometry,
// materials and their textures. Anything marked userData.shared (a material
// or texture reused by later builds) is left alone, and so is anything seen
// twice in the same subtree.
export function disposeTree(root){
  const done=new Set();
  const free=thing=>{
    if(!thing||done.has(thing)||thing.userData?.shared)return;
    done.add(thing);
    thing.dispose?.();
  };
  root.traverse(node=>{
    free(node.geometry);
    for(const m of [node.material].flat()){
      if(!m||m.userData?.shared)continue;
      for(const value of Object.values(m))if(value?.isTexture)free(value);
      free(m);
    }
    if(node.isLight&&node.shadow?.map)node.shadow.map.dispose();
  });
}
