"""Generate controlled fixtures, never process untrusted archives."""
from ocr_inputs import *
from stx_support import encode,archive
from pathlib import Path
import struct,json,zipfile,hashlib,copy
D=Path(__file__).parent
def sha(data):return hashlib.sha256(data).hexdigest()
def save(name,obj): (D/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def norm(v,w):return (-1 if v<0 else 1)*((2*abs(v)*1000000+w)//(2*w))
def words(im):return [r['text'] for r in text(im,6)]
def build():
 upright=side.transpose(Image.Transpose.ROTATE_270)
 correct=words(upright)
 assert ' '.join(correct)=='Invoice 1042 North Star Medical Total due 125.00 USD Payment due 12 May 2026'
 for mode in [3,6]:
  assert [r['text'] for r in text(side,mode)]!=correct
  assert [r['text'] for r in text(upright,mode)]==correct
  assert 'team London' in ' '.join(r['text'] for r in text(columns,mode))
 pages=[];resources=[];layout=[];boxes=[]
 def add(im,records,flows,rotated=False):
  w,h=im.size
  runs=[]
  for t,(x,y,a,b),props in records:
   if rotated:
    assert im.crop((y,h-x-a,y+b,h-x)).transpose(Image.Transpose.ROTATE_270).tobytes()==upright.crop((x,y,x+a,y+b)).tobytes()
    x,y,a,b=y,h-x-a,b,a
    props[0]=-90000
   box=[x,y,a,b]
   if rotated: boxes.append(box)
   runs.append([*[norm(k,w) for k in box],0,t,props])
  raw=im.tobytes();rid=len(resources)
  resources.append((w,h,raw))
  pages.append({0:1000000,1:norm(h,w),2:runs,3:"complete",5:"word",6:{0:w,1:h,2:[255]*4,3:[[rid,0,0]],4:"sample-exact",5:sha(b'STX-RGBA8\0'+struct.pack('>II',w,h)+raw)}})
  layout.append(flows)
 def ocr(im):
  return [(r['text'],[int(r[k]) for k in ('left','top','width','height')],{3:0}) for r in text(im,6)]
 def flow(indices,starts=()):return [[i,'none' if j==0 else 'line' if i in starts else 'space'] for j,i in enumerate(indices)]
 add(invoice,ocr(invoice),[flow(range(14),[2,5,9])])
 cols=ocr(columns)
 assert [c[0] for c in cols]==('Project Alpha Project Beta New York team London team Ships in May Ships in June Budget approved Review pending').split()
 add(columns,cols,[flow([0,1,4,5,6,9,10,11,15,16],[4,9,15]),flow([2,3,7,8,12,13,14,17,18],[7,12,17])])
 add(side,ocr(upright),[flow(range(14),[2,5,9])],True)
 im=render([['001I0O','café','inter-','national'],['Total due 125.00 USD']])
 rows=[]
 for j,s in enumerate(['001I0O','cafe\u0301','inter-','national','Total due 125.00 USD']):
  x,y,a,b=ImageDraw.Draw(im).textbbox((530 if j==4 else 40,40 if j==4 else 40+j*85),s,font=font)
  rows.append(('001I00' if j==0 else s,[x,y,a-x,b-y],{3:0,4:5225} if j==0 else {3:1,5:'line' if j==4 else 'word'}))
 add(im,rows,[[[0,'none'],[1,'line'],[2,'line'],[3,'hyphen']],[[4,'none']]])
 def write(name,pp,level=6):
  m=dict(format='STX',version='1.0',coordinate_base=1000000,producer=dict(name='STX OCR fixtures',version='1.0'),visual_profile='rgba8-srgb-copy',sources=[dict(id=0,type='recognition'),dict(id=1,type='manual')],pages=[f'pages/{i+1:06}.cbor' for i in range(len(pp))],resources=[dict(id=i,path=f'resources/{i:06}.rgba',width=w,height=h) for i,(w,h,_) in enumerate(resources)])
  entries=[('manifest.json',json.dumps(m,separators=(',',':')).encode())]+[(k,encode(p)) for k,p in zip(m['pages'],pp)]+[(r['path'],resources[r['id']][2]) for r in m['resources']]
  data=archive(entries,level);(D/(name+'.stx')).write_bytes(data)
  save(name+'.layout.json',dict(profile='STX-OCR',version='1.0',output_sha256=sha(data),pages=layout))
  return entries
 entries=write('reading',pages)
 write('recompressed',pages,1)
 edited=copy.deepcopy(pages);edited[3][2][0][5:]=['001I0O',{3:1}]
 write('corrected',edited)
 with zipfile.ZipFile(D/'reject-flags.stx','w') as z:
  for path,data in entries:
   info=zipfile.ZipInfo(path);info.flag_bits=2048
   z.writestr(info,data,zipfile.ZIP_DEFLATED)
 save('vectors.json',dict(rounding=[[1,128,7813],[-1,128,-7813],[1,129,7752],[-1,129,-7752]],rotated_boxes=boxes,transcript=correct,
 queries=[[1,'North Star',False,[2,3]],[1,'125.00',False,[7]],[2,'New York team Ships in May',False,[4,5,6,9,10,11]],[2,'team London',False,[]],[2,'approved Project',False,[]],[3,'Invoice',False,[0]],[4,'café',False,[1]],[4,'international',False,[]],[4,'international',True,[2,3]],[4,'125.00',False,[4]]]))
if __name__=='__main__':build()
