import assert from 'node:assert/strict';
import { mkdtemp, mkdir, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { createManifest, draftPath, publicPath } from './release-manifest.mjs';

test('canonical paths and draft metadata follow generator routes', () => {
  assert.equal(publicPath('index.html'), '/');
  assert.equal(publicPath('writing/a/index.html'), '/writing/a/');
  assert.equal(publicPath('images/file name.png'), '/images/file%20name.png');
  assert.equal(draftPath('nested/a_b.md', '---\nstatus: DRAFT\n---\n'), '/writing/a-b/');
  assert.equal(draftPath('a.md', '---\ndraft: true\nrouteOverride: "/writing/other/"\n---\n'), '/writing/other/');
  assert.equal(draftPath('a.md', '---\nstatus: published\n---\n'), null);
  assert.throws(() => draftPath('a.md', '---\ndraft: true\nrouteOverride: "../bad"\n---\n'));
});

test('manifest hashes files and rejects draft collisions', async () => {
  const tmp = await mkdtemp(path.join(tmpdir(), 'release-fixture-'));
  try {
    const dist = path.join(tmp, 'dist');
    const source = path.join(tmp, 'source');
    await mkdir(dist);
    await mkdir(source);
    await writeFile(path.join(dist, 'index.html'), 'hello');
    await writeFile(path.join(source, 'hidden.md'), '---\ndraft: true\n---\n');
    const m = await createManifest(dist, source);
    assert.deepEqual(m.entries, [{file: 'index.html', size: 5,
      sha256: '2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824'}]);
    assert.deepEqual(m.draft_paths, ['/writing/hidden/']);
    await mkdir(path.join(dist, 'writing/hidden'), {recursive: true});
    await writeFile(path.join(dist, 'writing/hidden/index.html'), 'leak');
    await assert.rejects(createManifest(dist, source), /Draft route collides/);
  } finally {
    await rm(tmp, {recursive: true, force: true});
  }
});
