// Starts a new version of a feature beside the old one: npm run replace -- tasks tasks_v2
// Copies the code, not the models and migrations: the new version keeps using the old tables. The new version starts disabled; `npm run switch` turns it on.
import { cp, readFile, writeFile } from 'node:fs/promises';
import { join, sep } from 'node:path';
import { manifests, walk } from './project.mjs';
import { register } from './registry.mjs';

const fail = message => { console.error(message); process.exit(1); };
const [from, to] = process.argv.slice(2);
const found = await manifests();
if (from === 'core') fail('Core cannot be replaced.');
if (!found.has(from) || !to || !/^[a-z][a-z0-9]*(_[a-z0-9]+)*$/.test(to)) fail('Usage: npm run replace -- <feature> <new-name>');
if (found.has(to)) fail(`features/${to} already exists.`);

const source = join('features', from);
const skip = ['apps.py', 'models.py', 'migrations'].map(name => join(source, 'backend', name));
await cp(source, join('features', to), { recursive: true, filter: p => !skip.some(s => p === s || p.startsWith(s + sep)) });

// The copy serves its own files from its own URL.
for (const path of await walk(join('features', to), /\.(ts|tsx|py|css)$/)) {
  const text = await readFile(path, 'utf8');
  const models = `features.${from}.backend`;
  const next = text.replaceAll(`/gen/${from}/`, `/gen/${to}/`)
    // Models stay in the old folder; everything else the copy imports is its own.
    .replace(/^(\s*from\s+)\.+models\b/gm, `$1${models}.models`)
    .replace(/^(\s*from\s+)\.+(\s+import\s+models\b)/gm, `$1${models}$2`)
    .replace(new RegExp(`\\bfeatures\\.${from}\\b(?!\\.backend(\\.models\\b|\\s+import\\s+models\\b))`, 'g'), `features.${to}`);
  if (next !== text) await writeFile(path, next);
}

const file = join('features', to, 'manifest.json');
const manifest = JSON.parse(await readFile(file, 'utf8'));
Object.assign(manifest, { id: to, enabled: false, replaces: from });
await writeFile(file, JSON.stringify(manifest, null, 2) + '\n');
await register();
console.log(`created features/${to}/ (disabled). Change it, make additive model changes in the old folder or add its own with --models,`);
console.log(`then: npm run switch -- ${from} ${to}`);
