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
const workspaces = new Map();
for (const path of paths) {
  if (!/^(apps|packages)\/[^/]+\/package\.json$/.test(path)) continue;
  const manifest = JSON.parse(readFileSync(path, 'utf8'));
  workspaces.set(manifest.name, manifest.scripts ?? {});
}
const { actors } = JSON.parse(readFileSync('site/model-catalog/catalog.json', 'utf8'));
const guides = [...paths].filter(file => /^readme(?:[. ]|$)/i.test(posix.basename(file)));
let relative = 0, programs = 0, commands = 0, routes = 0, entries = 0;
const errors = [];
for (const file of guides) {
  const lines = readFileSync(file, 'utf8').split(/\r?\n/);
  for (const [i, line] of lines.entries()) {
    const report = message => errors.push(file + ':' + (i + 1) + ' ' + message);
    // A pasted command can break when a script moves even if every Markdown link resolves.
    for (const [, program] of line.matchAll(/\b(?:node|python3?|blender\b[^\x60\n]*?\s(?:-P|--python))\s+((?:\.\/)?(?:tools|packages|apps|scripts)\/[\w./-]+\.(?:[cm]?js|py))\b/g)) {
      if (!paths.has(posix.normalize(program))) report('Untracked script ' + program);
      programs++;
    }
    for (const [, command] of line.matchAll(/\bpnpm (?:run )?([\w-]+:[\w:-]+)/g)) {
      if (!Object.hasOwn(scripts, command)) report('Unknown root script ' + command);
      commands++;
    }
    for (const [, workspace, command] of line.matchAll(/\bpnpm --filter ([@\w./-]+) (?:run )?([\w:-]+)/g)) {
      if (!workspaces.has(workspace)) report('Unknown workspace ' + workspace);
      else if (!Object.hasOwn(workspaces.get(workspace), command)) report('Unknown script ' + workspace + ' ' + command);
      commands++;
    }
    for (const [, href] of line.matchAll(/\]\(([^)\s]+)\)/g)) {
      if (href.startsWith('https://gostrogis.github.io/HOLLOW-MARCH-WEB/models/?')) {
        for (const entry of new URL(href).searchParams.getAll('entry')) {
          if (!Object.hasOwn(actors, entry)) report('Unknown catalog entry ' + entry);
          entries++;
        }
      }
      if (href.startsWith('https://gostrogis.github.io/HOLLOW-MARCH-WEB/fight/?')) {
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
console.log('Verified', guides.length, 'READMEs,', relative, 'local links,', programs, 'direct script references,', commands, 'workspace script references,', routes, 'Yard links and', entries, 'catalog entries.');
