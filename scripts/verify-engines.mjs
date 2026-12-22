// Fail closed if the original calculation, reference data or worker code drifts.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const hashes=JSON.parse(fs.readFileSync(new URL('./engines.json',import.meta.url)));
for (const [file,expected] of Object.entries(hashes)) {
  const bytes=fs.readFileSync(new URL('../'+file,import.meta.url));
  assert.equal(createHash('sha256').update(bytes).digest('hex'),expected,file);
}
console.log('Matched original files:',Object.keys(hashes).length);
