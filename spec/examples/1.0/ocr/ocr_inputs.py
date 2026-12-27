from PIL import Image,ImageFont,ImageDraw
import subprocess,io,csv
font=ImageFont.truetype("DejaVuSans.ttf",36)
def text(im,mode):
 b=io.BytesIO();im.save(b,format='PNG')
 o=subprocess.run(['tesseract','stdin','stdout','-l','eng','--psm',str(mode),'tsv'],input=b.getvalue(),capture_output=True,check=True)
 return [r for r in csv.DictReader(o.stdout.decode().splitlines(),delimiter='\t') if r['level']=='5']
def render(lines):
 im=Image.new("RGBA",(970,410),"white")
 for j,col in enumerate(lines):
  for i,t in enumerate(col):ImageDraw.Draw(im).text((40+490*j,40+85*i),t,font=font,fill="black")
 return im
invoice=render([["Invoice 1042","North Star Medical","Total due 125.00 USD","Payment due 12 May 2026"]])
columns=render([["Project Alpha","New York team","Ships in May","Budget approved"],["Project Beta","London team","Ships in June","Review pending"]])
side=invoice.transpose(Image.Transpose.ROTATE_90)
if __name__=='__main__':
 for name,im in [('side',side),('corrected',side.transpose(Image.Transpose.ROTATE_270)),('columns',columns)]:
  for mode in [3,6]:
   print(name,mode,' '.join(r['text'] for r in text(im,mode)))
