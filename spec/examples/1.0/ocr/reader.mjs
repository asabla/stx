// Independent reader for trusted, small ordinary ZIP fixtures only. Node 24.
import {readFileSync} from 'node:fs';
import {inflateRawSync,crc32} from 'node:zlib';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const read=p=>readFileSync(new URL(p,import.meta.url)),json=p=>JSON.parse(read(p));
const hash=b=>createHash('sha256').update(b).digest('hex');
function zip(b){
 const u=i=>b.readUInt16LE(i),d=i=>b.readUInt32LE(i);
 const e=b.length-22, files={},errors=[];
 assert.equal(d(e),0x06054b50);
 let c=d(e+16);
 for(let j=0;j<u(e+10);j++){
  const l=d(c+42), name=b.toString('utf8',c+46,c+46+u(c+28));
  assert.equal(d(c),0x02014b50);assert.equal(d(l),0x4034b50);
  for(const [where,i] of [['local',l+6],['central',c+8]])
   if(!(u(i)&2048)) errors.push([name,where,u(i)]);
  assert.equal(u(l+6),u(c+8));assert.equal(u(c+10),8);
  assert.equal(name,b.toString('utf8',l+30,l+30+u(l+26)));
  const start=l+30+u(l+26)+u(l+28);
  const bytes=inflateRawSync(b.subarray(start,start+d(c+20)));
  assert.equal(bytes.length,d(c+24));assert.equal(crc32(bytes),d(c+16));
  files[name]=bytes;c+=46+u(c+28)+u(c+30)+u(c+32);
 }
 assert.equal(c,e);return {files,errors};
}
function cbor(b){
 let p=0;
 function item(){
  const h=b[p++],t=h>>5;let n=h&31;
  if(n>=24){assert(n<=26);let w=2**(n-24);n=b.readUIntBE(p,w);p+=w}
  if(!t)return n;
  if(t===1)return -1-n;
  if(t===3){p+=n;return b.toString('utf8',p-n,p)}
  if(t===4)return Array.from({length:n},item);
  assert.equal(t,5);const obj={};while(n--){const key=item();obj[key]=item()}return obj;
 }
 const result=item();assert.equal(p,b.length);return result;
}
function open(b){
 const {files,errors}=zip(b);assert.deepEqual(errors,[]);
 const m=JSON.parse(files['manifest.json']);assert.equal(m.version,'1.0');assert.equal(m.visual_profile,'rgba8-srgb-copy');assert(Array.isArray(m.resources));
 return m.pages.map(k=>{
  const p=cbor(files[k]),v=p[6],w=v[0],h=v[1];
  const out=Buffer.alloc(w*h*4,Buffer.from(v[2]));
  for(const [id,x,y] of v[3]){
   const r=m.resources.find(a=>a.id===id),data=files[r.path];
   assert.equal(data.length,r.width*r.height*4);assert(x+r.width<=w&&y+r.height<=h);
   for(let j=0;j<r.height;j++)data.copy(out,4*((y+j)*w+x),4*j*r.width,4*(j+1)*r.width);
  }
  const header=Buffer.alloc(18);header.write('STX-RGBA8');header.writeUInt32BE(w,10);header.writeUInt32BE(h,14);
  assert.equal(hash(Buffer.concat([header,out])),v[5]);return p;
 });
}
import {bind,parse,hit,find,stream} from './profile.mjs';
for(const [strings,q,expected] of json('ranges.json')){
 const sample={2:strings.map(t=>[0,0,0,0,0,t])};
 assert.deepEqual(hit(sample,[[[0,'none'],[1,'none']]],q,false),expected);
}
assert.throws(()=>parse(Buffer.from('{"version":"1.0","version":"1.0"}')));
assert.throws(()=>parse(Buffer.from('{"index":1.0}')));
const bad=zip(read('reject-flags.stx'));assert.equal(bad.errors.length,18);
const v=json('vectors.json');
for(const [x,w,y] of v.rounding)assert.equal(Math.sign(x)*Math.floor(Math.abs(x)*1e6/w+0.5),y);
const original=read('reading.stx'),old=open(original);
const base=json('reading.layout.json');
for(const delta of [{profile:'STX'},{version:'2.0'},{extra:1},{pages:[]},{output_sha256:'0'.repeat(64)}]){
 assert.throws(()=>bind(old,hash(original),{...base,...delta}));
}
for(const entry of [[true,'none'],[1,'bad'],[0,'space'],[500,'line'],[1,'hyphen']]){
 const bad=structuredClone(base);bad.pages[0][0][1]=entry;
 assert.throws(()=>bind(old,hash(original),bad));
}
for(const name of ['reading','corrected','recompressed']){
 const raw=read(name+'.stx'),pages=open(raw),layout=parse(read(name+'.layout.json'));
 bind(pages,hash(raw),layout);
 assert.equal(hash(raw),layout.output_sha256);
 assert.deepEqual(pages.map(p=>p[6][5]),old.map(p=>p[6][5]));
 for(const [n,q,fold,ids] of v.queries)assert.deepEqual(find(pages[n-1],layout.pages[n-1],q,fold),ids);
 assert(stream(pages[3],layout.pages[3][0],false,true).map(x=>x.c).join('').endsWith('cafe\u0301\ninter-\nnational'));
 assert.deepEqual(pages[2][2].map(r=>r[5]),v.transcript);
 assert.deepEqual(pages[2][2].map(r=>{assert.equal(r[6][0],-90000);return r.slice(0,4).map(n=>Math.round(n*pages[2][6][0]/1e6))}),v.rotated_boxes);
 assert.equal(pages[3][2][4][6][5],'line');assert.equal(pages[0][5],'word');
 if(name!=='reading'){
  assert.notEqual(hash(original),hash(raw));
  const matches=pages.map((p,i)=>JSON.stringify(p)===JSON.stringify(old[0])?i+1:null).filter(Boolean);
  assert.deepEqual(matches,[1]);assert.equal(pages[0][2][0][5],'Invoice');
  if(name==='recompressed')assert.deepEqual(pages,old);
  else assert.deepEqual(pages[3][2][0].slice(5),['001I0O',{3:1}]);
 }
}
console.log('PASS: Node, three archives, ten queries per archive, rotation, copy, flags, rounding and page 1 match');
