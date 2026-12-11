import fs from 'node:fs';import assert from 'node:assert/strict';
import {inspectCheckpoint,repairedSchema} from '../website/checkpoint.mjs';
const probe=JSON.parse(fs.readFileSync(new URL('../results/checkpoint-probe.json',import.meta.url)));
for(const fixture of probe.fixtures){const result=inspectCheckpoint(JSON.stringify(fixture.saved));assert.equal(result.node_count,fixture.original_nodes);assert.deepEqual(repairedSchema(JSON.stringify(fixture.saved)),fixture.saved);}
const root=structuredClone(probe.fixtures[3].saved);
for(const [description,modify] of [['duplicate siblings',r=>r.children.push(r.children[0])],['negative probability',r=>r.children[0].raw_likelihood=-1],['bad child shape',r=>r.children={}],['missing field',r=>delete r.success_rate],['bad bound',r=>r.success_rate=2]]){const x=structuredClone(root);modify(x);assert.throws(()=>inspectCheckpoint(JSON.stringify(x)),undefined,description);}
assert.throws(()=>inspectCheckpoint('{not json'));assert.throws(()=>inspectCheckpoint('x'.repeat(150001)));
console.log('All five actual pinned-source fixtures preserve exact schema; seven invalid/size fixtures rejected.');
