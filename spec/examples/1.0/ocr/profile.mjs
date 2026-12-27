// STX OCR 1.0, bounded test records. Node 24.
import assert from 'node:assert/strict';
export function parse(bytes){
 const s=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes);
 // Only the root is an object. Read JSON strings as whole tokens.
 const keys=new Set();
 for(const m of s.matchAll(/("(?:[^"\\]|\\.)*")\s*(:?)/gu)){
  if(m[2]){const k=JSON.parse(m[1]);assert(!keys.has(k));keys.add(k)}
 }
 return JSON.parse(s,(_,v,ctx)=>{
  if(typeof v==='number')assert(/^-?\d+$/.test(ctx.source));
  return v;
 });
}
export function bind(pages,digest,layout){
 assert.deepEqual(Object.keys(layout).sort(),['output_sha256','pages','profile','version']);
 assert.equal(layout.profile,'STX-OCR');assert.equal(layout.version,'1.0');
 assert.equal(layout.output_sha256,digest);assert(Array.isArray(layout.pages));
 assert.equal(layout.pages.length,pages.length);
 layout.pages.forEach((flows,n)=>{
  const runs=pages[n][2], seen=new Set();
  assert(Array.isArray(flows));
  for(const flow of flows){
   assert(Array.isArray(flow)&&flow.length);
   flow.forEach((entry,k)=>{
    assert(Array.isArray(entry)&&entry.length===2);
    const [i,j]=entry;
    assert(Number.isInteger(i)&&i>=0&&i<runs.length&&!seen.has(i));
    assert(['none','line','space','hyphen'].includes(j)&&(k||j==='none'));
    if(j==='hyphen')assert(runs[flow[k-1][0]][5].endsWith('-'));
    seen.add(i);
   });
  }
  assert.equal(seen.size,runs.length);
 });
}
export function stream(page,flow,fold,copy=false){
 const raw=[];
 for(const [id,j] of flow){
  if(j==='hyphen'&&fold&&!copy)assert.equal(raw.pop().c,'-');
  else if(j!=='none')raw.push({c:copy&&j!=='space'?'\n':' '});
  let k=0;
  for(const c of page[2][id][5])raw.push({c,ref:[id,k,++k]});
 }
 if(copy)return raw;
 const map=new Map();
 for(const {c,ref} of raw)for(const d of c.normalize('NFD')){
  if(!map.has(d))map.set(d,[]);
  map.get(d).push(ref);
 }
 for(const queue of map.values())queue.reverse();
 return [...raw.map(x=>x.c).join('').normalize('NFC')].map(c=>({
  c,refs:[...c.normalize('NFD')].map(d=>map.get(d).pop()).filter(Boolean)
 }));
}
export function hit(page,flows,q,fold){
 const a=[...q.normalize('NFC')];if(!a.length)return [];
 for(const f of flows){
  const s=stream(page,f,fold);
  for(let i=0;i<s.length;i++){
   if(!a.every((c,k)=>s[i+k]?.c===c))continue;
   const refs=new Set(s.slice(i,i+a.length).flatMap(x=>x.refs));
   const rank=new Map(f.map(([id],j)=>[id,j]));
   if(refs.size)return [...refs].sort((a,b)=>rank.get(a[0])-rank.get(b[0])||a[1]-b[1]);
  }
 }
 return [];
}
export function find(page,flows,q,fold){
 return [...new Set(hit(page,flows,q,fold).map(r=>r[0]))];
}
