"""Ordinary ZIP and CBOR examples for controlled fixtures only."""
from pathlib import Path
import io,json,struct,zipfile,zlib,hashlib

def head(major,n):
 if n<24:return bytes([(major<<5)|n])
 for bits,code in [(8,24),(16,25),(32,26),(64,27)]:
  if n<1<<bits:return bytes([(major<<5)|code])+n.to_bytes(bits//8,'big')
 raise ValueError('integer too large')
def encode(v):
 if type(v) is int:return head(0,v) if v>=0 else head(1,-1-v)
 if type(v) is float:return b'\xfa'+struct.pack('>f',v)
 if type(v) is str:
  b=v.encode('utf-8');return head(3,len(b))+b
 if type(v) is list:return head(4,len(v))+b''.join(map(encode,v))
 if type(v) is dict:
  pairs=sorted((encode(k),encode(val)) for k,val in v.items())
  return head(5,len(v))+b''.join(k+val for k,val in pairs)
 raise TypeError(type(v))

# Read bytes independently of encode's recursive construction. This checker
# covers the example subset only; it is not a general ZIP64/STX reader.
def decode(raw):
 pos=0
 def read(n):
  nonlocal pos
  if n>len(raw)-pos:raise ValueError('truncated')
  b=raw[pos:pos+n];pos+=n;return b
 def item(depth=0):
  if depth>12:raise ValueError('excessive depth')
  b=read(1)[0];major,ai=b>>5,b&31
  if ai<24:n=ai
  elif ai in (24,25,26,27):
   n=int.from_bytes(read(1<<(ai-24)),'big')
   if n<[24,256,65536,4294967296][ai-24]:raise ValueError('non-shortest')
  else:raise ValueError('indefinite or reserved')
  if major==0:return n
  if major==1:return -1-n
  if major==3:return read(n).decode('utf-8')
  if major==4:return [item(depth+1) for _ in range(n)]
  if major==5:
   result={};previous=None
   for _ in range(n):
    start=pos;k=item(depth+1);key_bytes=raw[start:pos]
    if previous is not None and key_bytes<=previous:raise ValueError('unsorted or duplicate')
    previous=key_bytes
    if type(k) is not int or k in result:raise ValueError('invalid map key')
    result[k]=item(depth+1)
   return result
  raise ValueError('unsupported type')
 result=item()
 if pos!=len(raw):raise ValueError('trailing bytes')
 return result

def archive(entries,level=6):
 # Explicit standard ZIP headers with UTF-8 flag, empty comments/extras,
 # fixed DOS timestamp, and independent raw DEFLATE members.
 out=bytearray();central=[]
 for name,data in entries:
  nb=name.encode('ascii');offset=len(out);crc=zlib.crc32(data)&0xffffffff
  compressor=zlib.compressobj(level,zlib.DEFLATED,-15)
  comp=compressor.compress(data)+compressor.flush()
  out+=struct.pack('<IHHHHHIIIHH',0x04034b50,20,0x800,8,0,33,crc,len(comp),len(data),len(nb),0)+nb+comp
  central.append(struct.pack('<IHHHHHHIIIHHHHHII',0x02014b50,20,20,0x800,8,0,33,crc,len(comp),len(data),len(nb),0,0,0,0,0,offset)+nb)
 start=len(out);out+=b''.join(central)
 out+=struct.pack('<IHHHHIIH',0x06054b50,0,0,len(entries),len(entries),len(out)-start,start,0)
 return bytes(out)
