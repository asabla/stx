"""Run without -O. Trusted small test files only; not a general STX validator."""
from pathlib import Path
import io,struct,hashlib,unicodedata,json,zipfile,copy
from stx_support import decode
D=Path(__file__).parent
def sha(data):return hashlib.sha256(data).hexdigest()
def load(n):return parse((D/n).read_bytes())
def flags(raw,z):
 errors=[]
 for i in z.infolist():
  local=struct.unpack_from('<H',raw,i.header_offset+6)[0]
  for where,v in [('local',local),('central',i.flag_bits)]:
   if not v&2048:errors.append(f'{i.filename} {where}: expected bit 11 (0x0800), got {v:#06x}')
  if local!=i.flag_bits:errors.append(i.filename+' header mismatch')
 return errors
def read(name):
 raw=(D/(name+'.stx')).read_bytes()
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  errors=flags(raw,z)
  if errors:raise ValueError('\n'.join(errors))
  m=json.loads(z.read('manifest.json'))
  assert m['version']=='1.0' and m['visual_profile']=='rgba8-srgb-copy' and 'resources' in m
  pages=[decode(z.read(k)) for k in m['pages']]
  for p in pages:
   v=p[6];rid,x,y=v[3][0];r=m['resources'][rid]
   assert len(v[3])==1 and x==y==0 and (r['width'],r['height'])==(v[0],v[1])
   b=z.read(r['path']);assert len(b)==4*v[0]*v[1]
   assert sha(b'STX-RGBA8\0'+struct.pack('>II',v[0],v[1])+b)==v[5]
  return sha(raw),pages
from profile import bind,parse,project,query,hit
def migrate(old,ref,new):
 # Only for a known edit lineage. Require one unchanged page on each side.
 digest,n,i=ref
 if digest!=old[0] or not 1<=n<=len(old[1]) or not 0<=i<len(old[1][n-1][2]):raise ValueError('reference')
 page=old[1][n-1]
 if old[1].count(page)!=1 or new[1].count(page)!=1:return 'review'
 return new[0],new[1].index(page)+1,i
def reject(fn):
 try:fn()
 except ValueError:return
 raise AssertionError('expected rejection')
def test():
 v=load('vectors.json')
 for x,w,y in v['rounding']:
  q,r=divmod(abs(x)*1000000,w);assert (q+(2*r>=w))*(1 if x>=0 else -1)==y
 try:read('reject-flags')
 except ValueError as exc:
  print(exc);assert len(str(exc).splitlines())==18
 else:raise AssertionError()
 # Logical strings; these probes do not test visual bidi layout.
 sample={2:[[0,0,0,0,0,t] for t in ['Hello',',','world','東京','駅','שלום','עולם','A','10','B','20']]}
 segs=[[[0,'none'],[1,'none'],[2,'space']],[[3,'none'],[4,'none']],[[5,'none'],[6,'space']],[[7,'none'],[8,'space']],[[9,'none'],[10,'space']]]
 for key,ids in [('Hello, world',[0,1,2]),('東京駅',[3,4]),('שלום עולם',[5,6]),('A 10',[7,8]),('10 B',[])]:
  assert query(sample,segs,key,False)==ids
 old=read('reading');ref=(old[0],1,0);base=load('reading.layout.json')
 for name in ('reading','corrected','recompressed'):
  doc=read(name);pages=doc[1];flows=bind(doc,load(name+'.layout.json'))
  assert [r[5] for r in pages[2][2]]==v['transcript']
  for r,b in zip(pages[2][2],v['rotated_boxes'],strict=True):
   assert r[6][0]==-90000 and [round(x*pages[2][6][0]/1000000) for x in r[:4]]==b
  assert [p[6][5] for p in pages]==[p[6][5] for p in old[1]]
  for n,q,fold,ids in v['queries']:assert query(pages[n-1],flows[n-1],q,fold)==ids,q
  assert project(pages[3],flows[3][0])[0].endswith('cafe\u0301\ninter-\nnational')
  assert pages[3][2][4][6][5]=='line' and pages[0][5]=='word'
  if name!='reading':
   reject(lambda:bind(doc,base));reject(lambda:migrate(doc,ref,doc))
   assert migrate(old,ref,doc)==(doc[0],1,0)
   if name=='corrected':
    assert migrate(old,(old[0],4,0),doc)=='review'
    assert pages[3][2][0][5:]==['001I0O',{3:1}]
   else:assert pages==old[1]
 for strings,q,expected in load('ranges.json'):
  sample={2:[[0,0,0,0,0,t] for t in strings]}
  assert [list(t) for t in hit(sample,[[[0,'none'],[1,'none']]],q,False)]==expected
 reject(lambda:parse(b'{"profile":"x","profile":"y"}'))
 for delta in [dict(profile='STX'),dict(version='2.0'),dict(extra=1),dict(pages=[]),dict(output_sha256='0'*64)]:
  reject(lambda:bind(old,{**base,**delta}))
 for entry in [[True,'none'],[1.0,'line'],[1,'bad'],[0,'space'],[500,'line'],[1,'hyphen']]:
  bad=copy.deepcopy(base);bad['pages'][0][0][1]=entry;reject(lambda:bind(old,bad))
 # Simulated page lists for editor decisions. No synthetic digest is used for real references.
 p=old[1]
 for pp,answer in [([p[1],*p],2),([*p[1:],p[0]],4),([p[0],*p],'review')]:
  result=migrate(old,ref,('test',pp))
  assert result==('test',answer,0) if answer!='review' else result=='review'
 for words in [['Inv','oice'],['Invoice','Invoice']]:
  pp=copy.deepcopy(p);pp[0][2][:1]=[p[0][2][0][:5]+[s] for s in words]
  assert migrate(old,ref,('test',pp))=='review'
 print('PASS: Python, three archives, ten queries per archive, rotation, copy, flags, rounding and migration')
if __name__=='__main__':
 if not __debug__:raise SystemExit('Disable Python optimization')
 test()
