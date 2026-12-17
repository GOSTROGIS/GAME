import test from 'node:test';
import assert from 'node:assert/strict';
import {CHARACTERS, FACTIONS} from '../../src/data/characters.js';
import {EXPANSION_CHARACTERS, COSMIC_FACTIONS} from '../../packages/content/src/narrative.data.js';
import {currentFaction} from '../../packages/content/src/faction-names.js';
import march from '../../packages/content/src/march-roster.json' with {type:'json'};
import {wardCast, order} from './infirmary.mjs';
import {processionCast} from './procession.mjs';
import {publishRegisters, registers, registerPath, verifyRegisters} from './factions.mjs';
import {encounter} from '../../site/fight/encounter.mjs';
import {readLeadership} from './leadership.mjs';

const merge = (base, extra) => [...base, ...extra.filter(x => !base.some(y => y.id === x.id))];
const factions = [march.faction, order, ...merge(FACTIONS, COSMIC_FACTIONS)].map(currentFaction);
const cast = [...merge(CHARACTERS, EXPANSION_CHARACTERS), ...wardCast, ...processionCast, ...march.mutants];

test('each register elevates one existing member and retains its full cohort', () => {
  verifyRegisters(cast, factions);
  assert.equal(registers.length, 33);
  assert.equal(readLeadership(registers, cast).size, registers.length);
  const reassigned = cast.map(x => x.id === 'vesper_cant' ? {...x, factionId:'ninth_hour'} : x);
  assert.throws(() => readLeadership(registers, reassigned), /Missing leader for order_of_the_last_bed/);
});

test('the Rivet Hospice and Black Signal link to each other and to local witnesses', () => {
  const leaders = readLeadership(registers, cast);
  for (const [id, leader, region, other, witness] of [
    ['brass_ward', 'dravik_soot', 'Cinderward', 'black_signal', 'cinder_compact'],
    ['black_signal', 'nyx_vey', 'Mirror-Salt Waste', 'brass_ward', 'glass_witnesses'],
  ]) {
    const house = registers.find(h => h.id === id);
    assert.equal(house?.region, region, id);
    assert.equal(registers.find(h => h.id === witness)?.region, region, witness);
    assert.equal(house.thread, other);
    assert.equal(house.members.length, 54);
    const account = leaders.get(id);
    assert.equal(account.member.id, leader);
    assert(account.witnesses.includes(other), id + ' missing reciprocal account');
    assert(account.witnesses.includes(witness), id + ' missing witness ' + witness);
  }
});

test('readers can reach all leaders and follow every reference back', async () => {
  const pages = new Map();
  const link = path => '/archive/' + path;
  const content = (_, body) => body;
  const index = await publishRegisters({
    image: link, link, e: String, section: content, shell: content, detail: content,
    tools: () => '', registerStudy: () => '', para: x => x || '',
    file: (path, html) => pages.set(link(path), html),
  }, cast, factions);
  const leaders = readLeadership(registers, cast);
  for (const id of ['brass_ward', 'black_signal']) {
    const {member} = leaders.get(id);
    assert(index.includes('href="' + link(registerPath(id)) + '#' + member.id + '"'), id + ' investigation link');
  }
  const graph = new Map();
  const playable = new Set();
  for (const [id, {member, office}] of leaders) {
    const html = pages.get(link(registerPath(id) + 'index.html'));
    assert(index.includes(member.name + ' · ' + office));
    const fighter = member.id === 'vesper_cant' ? 'vesper-cant' : member.id;
    const chapter = html.split('id="leadership"')[1].split('</div>')[0];
    const play = 'fight/title/?body=' + encodeURIComponent(fighter);
    const challenge = 'fight/courtyard/?duel=' + encodeURIComponent(fighter);
    assert(chapter.includes('href="' + link(play) + '"'), id + ' player link');
    assert(chapter.includes('href="' + link(challenge) + '"'), id + ' challenge link');
    const duel = encounter(fighter, {playerId: fighter});
    assert.equal(duel.playerId, fighter);
    assert.equal(duel.opponent, fighter);
    playable.add(fighter);
    assert(html.includes('href="#' + member.id + '"'));
    assert(html.includes('<article id="' + member.id + '"'));
    assert.equal(html.match(/class="folio"/g)?.length, 54);
    assert.equal(html.match(/id="leadership"/g)?.length, 1);
    assert.equal(html.match(/href="#leadership"/g)?.length, 1);
    const edges = [...html.matchAll(/href="\/archive\/factions\/(\w+)\/register\/#leadership"/g)].map(m => m[1]);
    assert(!edges.includes(id));
    graph.set(id, new Set(edges));
  }
  assert.equal(playable.size, registers.length);
  const reached = new Set(['order_of_the_last_bed']);
  for (const id of reached) {
    for (const target of graph.get(id)) {
      assert(graph.get(target)?.has(id), 'Missing return link from ' + target + ' to ' + id);
      reached.add(target);
    }
  }
  assert.deepEqual(reached, new Set(registers.map(h => h.id)));
});

test('each guided duel follows testimony and links an attack study', async () => {
  const {readFile, access} = await import('node:fs/promises');
  const guide = new URL('../../docs/LEADER-DUELS.md', import.meta.url);
  const text = await readFile(guide, 'utf8');
  const rows = text.split('\n').filter(row => row.startsWith('| ') && row.includes('](#account-'));
  const leaders = readLeadership(registers, cast);
  const fighter = id => leaders.get(id).member.id.replaceAll('_', '-');
  const key = id => id === 'vesper_cant' ? 'vesper-cant' : id;
  assert.equal(rows.length, leaders.size);
  for (const house of registers) {
    const leader = leaders.get(house.id);
    const anchor = 'account-' + house.id;
    const row = rows.find(r => r.includes('](#' + anchor + ')'));
    const account = leader.parts.map((part, i) =>
      i % 2 ? '[' + leaders.get(part).member.name + '](#account-' + part + ')' : part
    ).join('');
    assert(text.includes('<a id="' + anchor + '"></a>\n\n### ' + leader.member.name +
      ' · ' + leader.office + '\n\n' + account), 'Missing or stale account for ' + house.id);
    assert(row?.startsWith('| ' + house.region + ' | [' + house.name + ']'), house.id);
    const gif = 'animation/' + fighter(house.id) + '.gif';
    assert(row.includes('](' + gif + ')'));
    await access(new URL(gif, guide));
    // The duel is fought in the Sill Yard ring against a named witness.
    const witness = leader.parts.some((part, index) => index % 2 &&
      row.includes('](https://gostrogis.github.io/HOLLOW-MARCH/fight/courtyard/?duel=' + key(leaders.get(part).member.id) + ')'));
    assert(witness, 'Missing duel with a named witness for ' + house.id);
  }
});
