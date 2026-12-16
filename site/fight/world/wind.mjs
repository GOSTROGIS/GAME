// One wind for a room: particles, fog, reeds, banners and embers all read it.
// Deterministic in time so every client and every screenshot agree.
const smooth=t=>t*t*(3-2*t);

// The gust envelope rises over the first 30% of each period and dies away over the rest.
export function gustAt(period,t){
  const f=((t%period)+period)%period/period;
  return f<.3?smooth(f/.3):smooth(1-(f-.3)/.7)**2;
}
// wind: {direction (degrees, 0 = +x), base, gust, gustPeriod}. Returns a unit
// direction, the current strength and the gust envelope in [0, 1].
export function windAt(wind,t){
  const gust=gustAt(wind.gustPeriod,t);
  const angle=(wind.direction+12*Math.sin(t*.13)+6*gust)*Math.PI/180;
  return {x:Math.cos(angle),z:Math.sin(angle),strength:wind.base+wind.gust*gust,gust};
}
