"""Visual diagnostic only: colored pixels are candidate stroke/glyph contacts."""
from pathlib import Path
import sys,copy,subprocess,tempfile
from lxml import etree
from PIL import Image
import numpy as np
p=Path(sys.argv[1]); dest=Path(sys.argv[2]);root=etree.parse(str(p));file_w=1800
def trim(mode,dst):
 t=copy.deepcopy(root)
 for node in list(t.getroot().iter()):
  if not isinstance(node.tag,str) or node.getparent() is None: continue
  kind=etree.QName(node).localname
  if any(isinstance(k.tag,str) and etree.QName(k).localname in ('defs','text','title','desc') for k in node.iterancestors()):continue
  if kind in ('g','svg','defs','title','desc','style'):continue
  on=kind=='text' if mode=='text' else kind in ('path','line','polyline') and node.get('stroke','none')!='none'
  if not on: node.set('display','none')
  elif mode!='text':
   node.set('fill','none')
   for k in ('marker-end','marker-start','marker-mid'):node.attrib.pop(k,None)
 t.write(str(dst),encoding='utf-8')
with tempfile.TemporaryDirectory() as d:
 d=Path(d)
 for m in ('text','stroke'):
  q=d/f'{m}.svg';trim(m,q);subprocess.run(['inkscape',str(q),'--export-filename='+str(d/f'{m}.png'),'--export-width='+str(file_w)],check=True)
 txt=np.array(Image.open(d/'text.png').convert('RGBA'))[:,:,3]
 st=np.array(Image.open(d/'stroke.png').convert('RGBA'))[:,:,3]
 ov=(txt>115)&(st>115)
 print(p.name, 'overlap pixels at width',file_w,':',np.count_nonzero(ov))
 out=np.full((*ov.shape,3),255,np.uint8);out[txt>115]=[110,110,110];out[st>115]=[190,206,218];out[ov]=[230,20,40];Image.fromarray(out).save(dest)
