import test from 'node:test';
import assert from 'node:assert/strict';
import {CHARACTERS, FACTIONS} from '../../src/data/characters.js';
import {EXPANSION_CHARACTERS, COSMIC_FACTIONS} from '../../packages/content/src/narrative.data.js';
import {currentFaction} from '../../packages/content/src/faction-names.js';
import march from '../../packages/content/src/march-roster.json' with {type:'json'};
import {wardCast, order} from './infirmary.mjs';
import {processionCast} from './procession.mjs';
import {publishRegisters, registers, registerPath, verifyRegisters} from './factions.mjs';
import {readLeadership} from './leadership.mjs';

const merge = (base, extra) => [...base, ...extra.filter(x => !base.some(y => y.id === x.id))];
const factions = [march.faction, order, ...merge(FACTIONS, COSMIC_FACTIONS)].map(currentFaction);
const cast = [...merge(CHARACTERS, EXPANSION_CHARACTERS), ...wardCast, ...processionCast, ...march.mutants];

test('each register elevates one existing member and retains its full cohort', () => {
  verifyRegisters(cast, factions);
  assert.equal(readLeadership(registers, cast).size, 31);
  const reassigned = cast.map(x => x.id === 'vesper_cant' ? {...x, factionId:'ninth_hour'} : x);
  assert.throws(() => readLeadership(registers, reassigned), /Missing leader for order_of_the_last_bed/);
});

test('readers can reach all 31 leaders and follow every reference back', async () => {
  const pages = new Map();
  const link = path => '/archive/' + path;
  const content = (_, body) => body;
  const index = await publishRegisters({
    image: link, link, e: String, section: content, shell: content, detail: content,
    tools: () => '', registerStudy: () => '', para: x => x || '',
    file: (path, html) => pages.set(link(path), html),
  }, cast, factions);
  const graph = new Map();
  for (const [id, {member, office}] of readLeadership(registers, cast)) {
    const html = pages.get(link(registerPath(id) + 'index.html'));
    assert(index.includes(member.name + ' · ' + office));
    assert(html.includes('href="#' + member.id + '"'));
    assert(html.includes('<article id="' + member.id + '"'));
    assert.equal(html.match(/class="folio"/g)?.length, 54);
    assert.equal(html.match(/id="leadership"/g)?.length, 1);
    assert.equal(html.match(/href="#leadership"/g)?.length, 1);
    const edges = [...html.matchAll(/href="\/archive\/factions\/(\w+)\/register\/#leadership"/g)].map(m => m[1]);
    assert(!edges.includes(id));
    graph.set(id, new Set(edges));
  }
  const reached = new Set(['order_of_the_last_bed']);
  for (const id of reached) {
    for (const target of graph.get(id)) {
      assert(graph.get(target)?.has(id), 'Missing return link from ' + target + ' to ' + id);
      reached.add(target);
    }
  }
  assert.deepEqual(reached, new Set(registers.map(h => h.id)));
});
