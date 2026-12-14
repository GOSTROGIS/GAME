// Hollow March overworld atlas: renders the world graph (data/world.json)
// and the faction register (data/factions.json). Settlements plot by their
// real-world coordinates; routes draw between them.
(async () => {
  const [world, factions] = await Promise.all([
    fetch('data/world.json').then(r => r.json()),
    fetch('data/factions.json').then(r => r.json()),
  ]);

  // --- faction cards ---
  const box = document.getElementById('factions');
  document.getElementById('faction-count').textContent =
    `— ${factions.factionCount} factions · ${factions.memberCount.toLocaleString()} members (54 each)`;
  const byId = Object.fromEntries(factions.factions.map(f => [f.id, f]));
  function card(f) {
    const el = document.createElement('article');
    el.className = 'card';
    const home = f.settlement
      ? `<p class="home">Home: <strong>${f.settlement.inWorldName}</strong> — skeleton of ${f.settlement.realPlace}</p><p>${f.settlement.whyItFits}</p><p>Leader: ${f.leader}</p>`
      : '<p>Home: not yet assigned</p>';
    el.innerHTML = `<div class="meta">${f.canonRegion} · tier ${f.tier} · 54 members</div>
      <h3>${f.name}</h3>${f.formerly ? `<p>Formerly ${f.formerly}</p>` : ''}
      <p><em>${f.opening}</em></p>${home}
      ${f.thread && byId[f.thread] ? `<p>Thread: ${byId[f.thread].name}</p>` : ''}`;
    return el;
  }
  const TIERS = { 1: 'Tier I — where the march begins', 2: 'Tier II — roads, harbours, abbeys',
                  3: 'Tier III — the hard country', 4: 'Tier IV — the end of the road' };
  function render(list) {
    const out = [];
    for (const t of [1, 2, 3, 4]) {
      const group = list.filter(f => f.tier === t)
        .sort((a, b) => a.canonRegion.localeCompare(b.canonRegion) || a.name.localeCompare(b.name));
      if (!group.length) continue;
      const h = document.createElement('h3');
      h.className = 'tier-head';
      h.textContent = `${TIERS[t]} · ${group.length} factions`;
      out.push(h, ...group.map(card));
    }
    box.replaceChildren(...out);
  }
  render(factions.factions);
  document.getElementById('filter').addEventListener('input', e => {
    const q = e.target.value.toLowerCase();
    render(factions.factions.filter(f =>
      (f.name + ' ' + f.canonRegion + ' ' + f.formerly).toLowerCase().includes(q)));
  });

  // --- world graph map (equirectangular over settlement extent) ---
  const cv = document.getElementById('map'), ctx = cv.getContext('2d');
  const S = world.settlements || [], R = world.routes || [];
  ctx.strokeStyle = '#2c2519';
  for (let i = 1; i < 12; i++) {
    ctx.beginPath(); ctx.moveTo(cv.width * i / 12, 0); ctx.lineTo(cv.width * i / 12, cv.height); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, cv.height * i / 12); ctx.lineTo(cv.width, cv.height * i / 12); ctx.stroke();
  }
  if (!S.length) {
    ctx.fillStyle = '#a99a7d'; ctx.font = '20px Georgia'; ctx.textAlign = 'center';
    ctx.fillText('The march is being surveyed — first settlements land region by region.', cv.width / 2, cv.height / 2);
    return;
  }
  const lons = S.map(s => s.lon), lats = S.map(s => s.lat);
  const pad = 0.15, x0 = Math.min(...lons), x1 = Math.max(...lons), y0 = Math.min(...lats), y1 = Math.max(...lats);
  const px = s => [cv.width * (pad + (1 - 2 * pad) * (s.lon - x0) / ((x1 - x0) || 1)),
                   cv.height * (1 - pad - (1 - 2 * pad) * (s.lat - y0) / ((y1 - y0) || 1))];
  const pos = Object.fromEntries(S.map(s => [s.id, px(s)]));
  ctx.strokeStyle = '#c9a227'; ctx.lineWidth = 1.6;
  for (const r of R) {
    if (!pos[r.from] || !pos[r.to]) continue;
    ctx.beginPath(); ctx.moveTo(...pos[r.from]); ctx.lineTo(...pos[r.to]); ctx.stroke();
  }
  ctx.font = '13px Georgia'; ctx.textAlign = 'left';
  for (const s of S) {
    const [x, y] = pos[s.id];
    ctx.fillStyle = '#c9a227'; ctx.beginPath(); ctx.arc(x, y, 5, 0, 7); ctx.fill();
    ctx.fillStyle = '#e8ddc9'; ctx.fillText(s.inWorldName, x + 9, y + 4);
  }
  cv.addEventListener('click', e => {
    const rect = cv.getBoundingClientRect();
    const mx = (e.clientX - rect.left) * cv.width / rect.width;
    const my = (e.clientY - rect.top) * cv.height / rect.height;
    const hit = S.find(s => Math.hypot(pos[s.id][0] - mx, pos[s.id][1] - my) < 14);
    const d = document.getElementById('detail');
    if (!hit) { d.hidden = true; return; }
    d.hidden = false;
    d.innerHTML = `<h3>${hit.inWorldName}</h3><p>${hit.summary || ''}</p>
      <p>Skeleton: ${hit.realPlace} (${hit.lat.toFixed(4)}, ${hit.lon.toFixed(4)}) ·
      Faction: ${byId[hit.factionId]?.name || hit.factionId} · Tier: ${hit.tier}</p>
      <p>Retained: ${(hit.retained || []).join(', ')}</p>`;
  });
})();
