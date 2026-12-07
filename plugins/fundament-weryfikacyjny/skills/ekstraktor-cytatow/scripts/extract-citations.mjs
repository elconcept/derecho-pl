#!/usr/bin/env node
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const patterns = [
  ['ECLI', /\bECLI:[A-Z]{2}:[A-Z0-9]+:\d{4}:[A-Z0-9][A-Z0-9._-]*[A-Z0-9]\b/gi],
  ['ELI', /(?:https?:\/\/eli\.gov\.pl)?\/(?:eli\/)?(?:DU|MP)\/\d{4}\/\d+(?:\/(?:ogl|tj|tekst))?\b/gi],
  ['Dziennik urzędowy UE', /\bDz\.?\s*Urz\.?\s*(?:UE|WE)\s+[LC]\s*\d+(?:\/\d+)?\b/gi],
  ['Identyfikator aktu', /\b(?:Dz\.?\s*U\.?|M\.?\s*P\.?)\s*(?:z\s*)?\d{4}\s*(?:r\.\s*)?(?:Nr\s*\d+\s*,?\s*)?poz\.\s*\d+\b/gi],
  ['Sygnatura TSUE', /\b[CT]\s*[-–]\s*\d{1,5}\/\d{2,4}(?:\s+P\b)?/g],
  ['Sygnatura PL', /\b(?:(?:[IVXLCDM]{1,6}\s+(?:[A-Za-z]{1,8}\/[A-Za-z]{1,4}|[A-Za-z]{1,8}))|KIO|SK|Ts|K|P)\s+\d{1,7}\/\d{2,4}\b/g],
  ['Przepis', /(?<![\p{L}\d])(?:art\.\s*\d+[\p{L}]*(?:[¹²³⁰⁴⁵⁶⁷⁸⁹]+)?(?:\s*(?:§\s*\d+[\p{L}]*|(?:ust|pkt|lit|zd)\.\s*[\p{L}\d]+))*|§\s*\d+(?:\s*(?:ust|pkt|lit|zd)\.\s*[\p{L}\d]+)*)(?:\s+(?:k\.?\s*p\.?\s*k\.?|k\.?\s*p\.?\s*c\.?|k\.?\s*k\.?|k\.?\s*c\.?|k\.?\s*w\.?|k\.?\s*p\.?\s*a\.?|p\.?\s*p\.?\s*s\.?\s*a\.?|RODO|Konstytucji(?:\s+RP)?)(?![\p{L}\d]))?/giu],
];
const short = /(?:\btamże\b|\bibidem\b|\bj\.\s*w\.|\bop\.\s*cit\.|\bcyt\.\s*wyżej\b|\bwyżej powołany wyrok\b|\bpowołane orzeczenie\b|\btak też\b)/giu;
const canonical = s => s.replace(/\s+/gu,' ').replace(/([-–])\s*(\d+\/\d+)/g,'-$2').trim();
const pos = (text,i,end) => {
  const prior = text.slice(0,i);
  return {offset_utf16:i,end_utf16:end,line:1+(prior.match(/\n/g)||[]).length,column_utf16:i-prior.lastIndexOf('\n')};
};
export function extract(text) {
  const candidates = patterns.flatMap(([type,pattern],priority)=>[...text.matchAll(pattern)]
    .map(m=>({type,priority,raw:m[0],start:m.index,end:m.index+m[0].length})))
    .sort((a,b)=>a.priority-b.priority||a.start-b.start);
  const hits=[];
  for(const item of candidates) if(!hits.some(h=>item.start<h.end&&item.end>h.start))hits.push(item);
  hits.sort((a,b)=>a.start-b.start);
  const grouped=new Map();
  for(const h of hits) {
    const key=h.type+':'+canonical(h.raw).toLocaleLowerCase('pl');
    if(!grouped.has(key)) grouped.set(key,{type:h.type,citation:canonical(h.raw),occurrences:[]});
    grouped.get(key).occurrences.push({raw:h.raw,...pos(text,h.start,h.end)});
    h.key=key;
  }
  const unresolved=[];
  for(const m of text.matchAll(short)){
    const last=hits.findLast(h=>h.end<=m.index);
    const local=last && !/\n\s*\n/.test(text.slice(last.end,m.index));
    const direct=/^(tamże|ibidem|j\.)/iu.test(m[0]);
    const entry={raw:m[0],...pos(text,m.index,m.index+m[0].length)};
    if(direct&&local) {
      grouped.get(last.key).occurrences.push({...entry,antecedent_offset_utf16:last.start});
    } else {
      unresolved.push({...entry,reason:direct?'Brak jednoznacznego poprzedniego źródła w akapicie':'Wymaga dopasowania wskaźnika lub atrybutu źródła'});
    }
  }
  for(const g of grouped.values())g.occurrences.sort((a,b)=>a.offset_utf16-b.offset_utf16);
  return {citations:[...grouped.values()],unresolved,status:'EXTRACTED_NOT_VERIFIED'};
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  try{
    if(process.argv.length!==3)throw new Error('Użycie: node extract-citations.mjs <tekst-utf8>');
    console.log(JSON.stringify(extract(readFileSync(process.argv[2],'utf8')),null,2));
  }catch(e){console.error(e.message);process.exitCode=2;}
}
