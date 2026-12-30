// Build-side manifest: generated outside dist, using the exact Pages files.
import { createHash } from 'node:crypto';
import { readdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { parse } from 'yaml';

async function files(root, prefix = '') {
  const result = [];
  for (const item of await readdir(path.join(root, prefix), { withFileTypes: true })) {
    const rel = prefix ? prefix + '/' + item.name : item.name;
    if (item.isDirectory()) result.push(...await files(root, rel));
    else if (item.isFile()) result.push(rel);
    else throw new Error('Unexpected non-regular artifact or source entry');
  }
  return result.sort();
}

export function publicPath(file) {
  const url = '/' + file.split('/').map(encodeURIComponent).join('/');
  return url.endsWith('/index.html') ? url.slice(0, -'index.html'.length) : url;
}

export function draftPath(file, input) {
  const text = input.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
  const match = text.match(/^---\n([\s\S]*?)\n---(?:\n|$)/);
  if (!match) throw new Error('Invalid article frontmatter');
  const meta = parse(match[1], { uniqueKeys: true });
  if (!meta || typeof meta !== 'object') throw new Error('Invalid article frontmatter');
  if (meta.draft !== undefined && typeof meta.draft !== 'boolean')
    throw new Error('Invalid draft flag');
  if (meta.status !== undefined && typeof meta.status !== 'string')
    throw new Error('Invalid article status');
  if (meta.draft !== true && meta.status?.toLowerCase() !== 'draft') return null;
  if (meta.routeOverride !== undefined && typeof meta.routeOverride !== 'string')
    throw new Error('Invalid draft route');
  const slug = meta.routeOverride
    ? meta.routeOverride.replace(/^\/writing\//, '').replace(/\/$/, '')
    : path.posix.basename(file, '.md').replaceAll('_', '-');
  if (!/^[a-zA-Z0-9_.-]+$/.test(slug) || slug === '.' || slug.includes('..'))
    throw new Error('Invalid draft route');
  return '/writing/' + slug + '/';
}

export async function createManifest(dist, source) {
  const entries = [];
  for (const file of await files(dist)) {
    const bytes = await readFile(path.join(dist, file));
    entries.push({ file, size: bytes.length, sha256: createHash('sha256').update(bytes).digest('hex') });
  }
  const routes = new Set(entries.map(e => publicPath(e.file)));
  if (routes.size !== entries.length) throw new Error('Duplicate public artifact route');
  const drafts = [];
  for (const file of await files(source)) {
    if (!file.endsWith('.md')) continue;
    const route = draftPath(file, await readFile(path.join(source, file), 'utf8'));
    if (route) {
      if (routes.has(route)) throw new Error('Draft route collides with deployed artifact');
      drafts.push(route);
    }
  }
  return { version: 1, entries, draft_paths: [...new Set(drafts)].sort() };
}

if (import.meta.url === new URL(process.argv[1], 'file:').href) {
  try {
    const [, , dist, source, output] = process.argv;
    if (!dist || !source || !output) throw new Error('Usage: release-manifest.mjs DIST SOURCE OUTPUT');
    const manifest = await createManifest(dist, source);
    await writeFile(output, JSON.stringify(manifest) + '\n', { flag: 'wx' });
    console.log('Release manifest generated:', manifest.entries.length, 'public files;', manifest.draft_paths.length, 'tracked draft probes.');
  } catch {
    // Do not expose draft filenames/frontmatter in CI logs, including parser errors.
    console.error('Could not generate release manifest; invalid input, artifact collision, or output write failed.');
    process.exitCode = 1;
  }
}
