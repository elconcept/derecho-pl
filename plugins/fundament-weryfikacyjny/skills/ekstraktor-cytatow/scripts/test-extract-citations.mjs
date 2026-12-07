import test from 'node:test';
import assert from 'node:assert/strict';
import {extract} from './extract-citations.mjs';
test('polskie i unijne identyfikatory oraz przepisy pozostają oddzielne',()=>{
 const r=extract('II CSK 12/24; III SA/Wa 900/24; KIO 130/22; C-123/20 P; ECLI:EU:C:2020:559; Dz.U. z 2024 r. Nr 19, poz. 44; M.P. 2019 poz. 50; art. 233 § 1 k.p.c.; art. 5 ust. 1 lit. a RODO.');
 assert.deepEqual(r.citations.map(x=>x.type),['Sygnatura PL','Sygnatura PL','Sygnatura PL','Sygnatura TSUE','ECLI','Identyfikator aktu','Identyfikator aktu','Przepis','Przepis']);
 assert.equal(r.status,'EXTRACTED_NOT_VERIFIED');
});
test('deduplikacja zachowuje offsety, a niepewny wskaźnik nie jest zgadywany',()=>{
 const s='II CSK 12/24, tamże. II CSK 12/24.\n\nRadwański, op. cit.';
 const r=extract(s);
 assert.equal(r.citations.length,1);
 assert.equal(r.citations[0].occurrences.length,3);
 assert.equal(r.citations[0].occurrences[1].antecedent_offset_utf16,0);
 assert.equal(r.unresolved.length,1);
 assert.equal(r.unresolved[0].line,3);
 for(const o of r.citations[0].occurrences)assert.equal(s.slice(o.offset_utf16,o.end_utf16),o.raw);
});
test('nie uznaje dat ani samodzielnych numerów za cytaty',()=>{
 assert.equal(extract('01.10.2025, 14:36, nr 100/42').citations.length,0);
});
