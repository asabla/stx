"""Equal-sample storage probes. No external records, OCR or source files required."""
from PIL import Image,ImageDraw
from stx_support import encode,archive
import json,io,hashlib,struct,random,zlib
from pathlib import Path
w,h=512,256
def size(targets,tiles,lists):
 paths=[f'pages/{i+1:06}.cbor' for i in range(len(targets))]
 resources=[dict(id=i,path=f'resources/{i:06}.rgba',width=t.width,height=t.height) for i,t in enumerate(tiles)]
 m=dict(format='STX',version='1.0',coordinate_base=1000000,producer=dict(name='storage',version='1.0'),visual_profile='rgba8-srgb-copy',pages=paths,resources=resources)
 entries=[('manifest.json',json.dumps(m,separators=(',',':')).encode())]
 for path,im,ls in zip(paths,targets,lists,strict=True):
  out=Image.new('RGBA',(w,h),'white')
  for i,x,y in ls:out.paste(tiles[i],(x,y))
  assert out.tobytes()==im.convert('RGBA').tobytes()
  digest=hashlib.sha256(b'STX-RGBA8\0'+struct.pack('>II',w,h)+out.tobytes()).hexdigest()
  entries.append((path,encode({0:1000000,1:500000,2:[],3:'not-processed',6:{0:w,1:h,2:[255]*4,3:ls,4:'sample-exact',5:digest}})))
 entries.extend((r['path'],t.convert('RGBA').tobytes()) for r,t in zip(resources,tiles))
 return len(archive(entries))
def png(im):
 b=io.BytesIO();im.save(b,format='PNG',compress_level=6)
 assert im.convert('RGBA').tobytes()==Image.open(b).convert('RGBA').tobytes()
 return len(b.getvalue())
form=Image.new('1',(w,h),1)
for y in range(10,230,30):ImageDraw.Draw(form).rectangle((10,y,500,y+22),outline=0,width=2)
rng=random.Random(243)
grey=Image.frombytes('L',(w,h),bytes(0 if not p else 180+x*75//w for i,p in enumerate(form.get_flattened_data()) for x in [i%w]))
noise=Image.frombytes('L',(w,h),bytes(max(0,min(255,p+rng.randrange(-12,13))) for p in grey.get_flattened_data()))
single=[[[0,0,0]]]
results={'single_page_bytes':{},'zlib':zlib.ZLIB_RUNTIME_VERSION,'pillow':Image.__version__}
for name,im in [('bilevel',form),('grey',grey),('noisy',noise)]:
 results['single_page_bytes'][name]=dict(png=png(im),rgba_png=png(im.convert('RGBA')),stx=size([im],[im],single))
marks=[];patch=[]
for j in range(10):
 im=form.copy();x=20+10*j;im.putpixel((x,20),0);marks.append(im)
 patch.append([[0,0,0],[1,x,20]])
results['ten_page_bytes']=dict(repeated=size([form]*10,[form],single*10),separate=size(marks,marks,[[[i,0,0]] for i in range(10)]),patched=size(marks,[form,Image.new('1',(1,1),0)],patch))
print(json.dumps(results,indent=2))
Path(__file__).with_name('storage.json').write_text(json.dumps(results,indent=2)+'\n')
