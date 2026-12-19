// The descent below the Sill Yard. It begins in the Underways and passes into
// a new region every few floors, so the way down crosses the whole March:
// fire, snow, salt, bog and stone in turn. No two bands in a row share a look,
// and the order wraps once every region has been walked. Nothing here touches
// the page or storage.

// Floors spent in each region before the descent opens into the next.
export const descentBand=3;

export const descentOrder=Object.freeze([
  'Hearthmere Underways',
  'Cinderward',
  'Veil Coast Frontier',
  'Salt Waste',
  'Dunmire',
  'Hollow Abbey',
  'Ember Gate',
  'Graven March',
  'Gloamharbor',
  'Mirror-Salt Waste',
  'Smothered Kiln',
  'Cairnmarket',
  'Warden Reed',
  'White Meridian',
  'Veil Coast',
  'The Graven Road',
  'Salt Watch',
  'Sluice Chapel',
  'Pale Measure',
  'Anchor Field',
  'Hearthmere',
  'Salt Waste Frontier'
]);

// The region a descent floor stands in. Depths start at 1.
export function regionForDescent(depth){
  const d=Number.isFinite(depth)&&depth>=1?Math.floor(depth):1;
  return descentOrder[Math.floor((d-1)/descentBand)%descentOrder.length];
}
