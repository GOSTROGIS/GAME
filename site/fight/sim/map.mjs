// Unlock rules for the March map. A fighter's progress is the list of nodes
// they have cleared and story routes they have finished. Everything else is
// worked out from the map: the start is always open, and each cleared node
// opens its neighbours. Nothing here touches storage or the page.

export function neighboursOf(map,id){
  const out=[];
  for(const [a,b] of map.paths){
    if(a===id)out.push(b);
    else if(b===id)out.push(a);
  }
  return out;
}

export function openNodes(map,progress){
  const open=new Set([map.start]);
  for(const id of progress.cleared){
    open.add(id);
    for(const n of neighboursOf(map,id))open.add(n);
  }
  return open;
}

// Marks a node cleared and returns the nodes that were locked before and are
// open now. Clearing a locked node is a bug in the caller, so it throws.
export function clearNode(map,progress,id){
  if(!map.nodes.some(n=>n.id===id))throw Error('No such node: '+id);
  const before=openNodes(map,progress);
  if(!before.has(id))throw Error('Node is locked: '+id);
  if(progress.cleared.includes(id))return [];
  progress.cleared.push(id);
  return [...openNodes(map,progress)].filter(n=>!before.has(n));
}

// A region's story routes open one at a time. The first opens with the node,
// each later one only when the route before it is finished: finishing a
// route is the secret exit to the next. A map given the story's route rules
// (quests/story.mjs withStory) opens each route by its own requirements
// instead: every route in requires finished, and need of any. done says
// whether a route counts as finished; by default, finishing its last floor.
export function openRoutes(map,progress,id,done=r=>progress.routes.includes(r)){
  const node=map.nodes.find(n=>n.id===id);
  if(!node||!openNodes(map,progress).has(id))return [];
  if(map.routeRules){
    return node.routes.filter(route=>{
      const rule=map.routeRules[route];
      if(!rule)return false;
      // A route already walked stays open, whatever was added before it.
      return done(route)||rule.requires.every(done)&&rule.any.filter(done).length>=rule.need;
    });
  }
  const open=[];
  for(const route of node.routes){
    open.push(route);
    if(!done(route))break;
  }
  return open;
}

export function finishRoute(map,progress,routeId){
  const node=map.nodes.find(n=>n.routes.includes(routeId));
  if(!node)throw Error('No such route: '+routeId);
  if(!openRoutes(map,progress,node.id).includes(routeId))throw Error('Route is locked: '+routeId);
  if(!progress.routes.includes(routeId))progress.routes.push(routeId);
}
