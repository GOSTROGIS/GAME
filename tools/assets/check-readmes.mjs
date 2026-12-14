// Check tracked entry points from the repository root, including names with spaces.
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { posix } from 'node:path';
import { fighters } from '../../site/fight/encounter.mjs';
import { dungeons } from '../../site/fight/expeditions.mjs';

const paths = new Set(execFileSync('git', ['ls-files', '-z'], {
  encoding: 'utf8', maxBuffer: 32 * 1024 * 1024,
}).split('\0').filter(Boolean));
const destinations = new Set(paths);
for (const path of paths) {
  for (let dir = posix.dirname(path); dir !== '.'; dir = posix.dirname(dir)) destinations.add(dir);
}
const { scripts } = JSON.parse(readFileSync('package.json', 'utf8'));
const guides = [...paths].filter(file => /^readme(?:[. ]|$)/i.test(posix.basename(file)));
let relative = 0, commands = 0, routes = 0;
const errors = [];
for (const file of guides) {
  const lines = readFileSync(file, 'utf8').split(/\r?\n/);
  for (const [i, line] of lines.entries()) {
    const report = message => errors.push(file + ':' + (i + 1) + ' ' + message);
    for (const [, command] of line.matchAll(/\bpnpm (?:run )?([\w-]+:[\w:-]+)/g)) {
      if (!Object.hasOwn(scripts, command)) report('Unknown root script ' + command);
      commands++;
    }
    for (const [, href] of line.matchAll(/\]\(([^)\s]+)\)/g)) {
      if (href.startsWith('https://gostrogis.github.io/GAME/fight/?')) {
        for (const [key, value] of new URL(href).searchParams) {
          if (key === 'dungeon' && !dungeons.some(route => route.id === value)) report('Unknown route ' + value);
          if (['player', 'opponent'].includes(key) && !Object.hasOwn(fighters, value)) report('Unknown fighter ' + value);
        }
        routes++;
      }
      if (/^(?:[a-z]+:|#|\/\/)/i.test(href)) continue;
      const path = posix.join(posix.dirname(file), decodeURIComponent(href.split(/[?#]/)[0])).replace(/\/$/, '');
      if (!destinations.has(path)) report('Untracked target ' + path);
      relative++;
    }
  }
}
if (errors.length) throw Error(errors.join('\n'));
console.log('Verified', guides.length, 'READMEs,', relative, 'local links,', commands, 'workspace script references and', routes, 'Yard links.');
