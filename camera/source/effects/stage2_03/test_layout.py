# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import ctypes as C,numpy as np,json
from PIL import Image
p=Path(__file__).parent
h=C.CDLL(str(p/'stream_draw_host.so'));h.stream.argtypes=[C.POINTER(C.c_uint),C.c_uint,C.c_char_p,C.c_uint]
initial=0x80808080
results=[]
for ori,rot in [(0,0),(2,-1),(3,2),(4,1)]:
 for flags in (0,1,2,3):
  a=np.full((6192,4144),initial,np.uint32);h.stream(a.ctypes.data_as(C.POINTER(C.c_uint)),flags,b'2021:03:31 12:00:00',ori)
  assert (a[:,4128:]==initial).all()
  yuv=a[:,:4128]
  luma=np.empty((6192,8256),np.uint8);luma[:,::2]=yuv&255;luma[:,1::2]=(yuv>>8)&255
  L=np.rot90(luma,rot);hh,ww=L.shape;top=(hh*6//100)&~1;side=(ww*24//1000)&~1
  expected=np.zeros(L.shape,bool)
  if flags&1:
   expected[:top]=1;expected[hh-top:]=1;expected[:,:side]=1;expected[:,ww-side:]=1
   assert (L[:top,:]==8).mean()>.95 and (L[hh-top:,:]==8).mean()>.95
   assert (L[hh-top:,:]==176).sum()>10000
  if flags&2:
   xx=(ww-(side if flags&1 else 0)-(ww*35//1000)-1000)&~1
   yy=(hh-(top if flags&1 else 0)-(hh*43//1000)-200)&~1
   expected[yy:yy+200,xx:xx+960]=1
   assert (L[yy:yy+200,xx:xx+960]!=128).sum()>10000
  assert (L[~expected]==128).all(),(ori,flags)
  results.append(dict(ori=ori,flags=flags,display=[ww,hh],outside_unchanged=True,padding_unchanged=True))
  if flags==3:
   # Display-oriented luma check; not a photograph.
   im=Image.fromarray(L);im.thumbnail((800,800));im.save(p/f'layout-luma-{ori}.png')
(p/'layout-results.json').write_text(json.dumps(results,indent=2));print(len(results),'layout checks pass')
