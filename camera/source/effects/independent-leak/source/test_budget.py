# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
import ctypes as C,json
from pathlib import Path
import numpy as np
r=Path(__file__).parent
lib=C.CDLL(str(r.resolve()/'plan.so'));f=lib.leak_for_photo;f.argtypes=[C.POINTER(C.c_uint)]+[C.c_uint]*8;f.restype=C.c_uint
p=C.c_uint(0);results=[]
for W,H,border,ori in [(8256,6192,0,0),(8256,6192,1,0),(8256,6192,1,2),(4000,3000,0,0),(8256,3048,0,0)]:
 for mode in (1,2):
  pairs=[];best=(0,0)
  for seed in range(1,8193):
   n=f(C.byref(p),W,H,(W+32)//2,mode,2,seed,border,ori)
   assert n<=min(W*H//8,3000000)
   if n>best[0]:best=(n,seed)
   pairs.append(n)
  result=dict(W=W,H=H,border=border,orientation=ori,mode=mode,hue=2,seed_count=len(pairs),max_pairs=best[0],worst_seed=best[1],median_pairs=int(np.median(pairs)),p99_pairs=int(np.percentile(pairs,99)))
  results.append(result);print(result,flush=True)
(r/'budget.json').write_text(json.dumps(results,indent=2))
