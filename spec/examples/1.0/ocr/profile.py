"""STX OCR 1.0 profile checks for bounded test records."""
import json,unicodedata as ud
from collections import defaultdict,deque

def parse(raw):
 def unique(pairs):
  if len(dict(pairs))!=len(pairs):raise ValueError('duplicate key')
  return dict(pairs)
 return json.loads(raw.decode('utf-8'),object_pairs_hook=unique)

def bind(doc,layout):
 digest,pages=doc
 if type(layout)!=dict or set(layout)!={'profile','version','output_sha256','pages'} or layout['profile']!='STX-OCR' or layout['version']!='1.0':raise ValueError('schema')
 if layout['output_sha256']!=digest or type(layout['pages'])!=list or len(layout['pages'])!=len(pages):raise ValueError('revision')
 for flows,page in zip(layout['pages'],pages):
  if type(flows)!=list:raise ValueError('page')
  seen=set()
  for flow in flows:
   if type(flow)!=list or not flow:raise ValueError('flow')
   for j,entry in enumerate(flow):
    if type(entry)!=list or len(entry)!=2:raise ValueError('pair')
    i,join=entry
    if type(i)!=int or not 0<=i<len(page[2]) or i in seen or join not in ('none','space','line','hyphen') or (not j and join!='none'):raise ValueError('entry')
    if join=='hyphen' and not page[2][flow[j-1][0]][5].endswith('-'):raise ValueError('hyphen')
    seen.add(i)
  if len(seen)!=len(page[2]):raise ValueError('coverage')
 return layout['pages']

def project(page,flow,search=False,fold=False):
 raw=[]
 for i,join in flow:
  if search and fold and join=='hyphen':raw.pop()
  elif join!='none':raw.append((' ' if search or join=='space' else '\n',None))
  raw.extend((c,(i,k,k+1)) for k,c in enumerate(page[2][i][5]))
 s=''.join(c for c,_ in raw)
 if not search:return s,[ref for _,ref in raw]
 # Canonical ordering preserves the order of identical decomposed scalars.
 queues=defaultdict(deque)
 for c,ref in raw:
  for scalar in ud.normalize('NFD',c):queues[scalar].append(ref)
 nfc=ud.normalize('NFC',s)
 return nfc,[[queues[c].popleft() for c in ud.normalize('NFD',ch)] for ch in nfc]

def hit(page,flows,q,fold):
 q=ud.normalize('NFC',q)
 if not q:return []
 for flow in flows:
  s,refs=project(page,flow,True,fold)
  a=s.find(q)
  if a>=0:
   selected={r for group in refs[a:a+len(q)] for r in group if r is not None}
   if selected:
    order={i:j for j,(i,_) in enumerate(flow)}
    return sorted(selected,key=lambda r:(order[r[0]],r[1]))
 return []

def query(page,flows,q,fold):
 return list(dict.fromkeys(i for i,_,_ in hit(page,flows,q,fold)))
