# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
"""Compact new leak profiles with exact ARM layout. No widened loader budget."""
from pathlib import Path
import sys,struct,zipfile,io,zlib,json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_profiles as b
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM
from unicorn.arm_const import UC_ARM_REG_PC
r=b.r;out=r/'thumb-profiles';out.mkdir(exist_ok=True)
def optimal_spans(old,new,origin=0,must=()):
 """Minimize exact bytes+header+padding for intervals; arbitrary bytes allowed as original records."""
 d=np.flatnonzero(np.frombuffer(old,'u1')!=np.frombuffer(new,'u1'))
 spans=[(origin+int(x[0]),origin+int(x[-1])+1) for x in np.split(d,np.where(np.diff(d)>1)[0]+1) if len(x)]
 spans=sorted(spans+list(must));merged=[]
 for lo,hi in spans:
  if merged and lo<=merged[-1][1]:merged[-1]=(merged[-1][0],max(hi,merged[-1][1]))
  else:merged.append((lo,hi))
 dp=[0];prev=[];best=[(1<<60,-1)]*4
 for j,(lo,hi) in enumerate(merged):
  k=lo%4;v=dp[j]-lo
  if v<best[k][0]:best[k]=(v,j)
  cost,i=min((v+8+hi+(-(hi-k))%4,i) for k,(v,i) in enumerate(best))
  dp.append(cost);prev.append(i)
 result=[];j=len(merged)
 while j:
  i=prev[j-1];result.append((merged[i][0],merged[j-1][1]));j=i
 return list(reversed(result))
def newapp(mask,bm):
 a=bytearray(b.build_app(mask,True,bm))
 for lo,hi in [(0x88e000,0x88edb8),(0x894890,0x894e64)]:a[lo:hi]=bytes(hi-lo)
 with (r/'leak-thumb/shared.elf').open('rb') as f:
  elf=ELFFile(f)
  for s in elf.iter_sections():
   if s['sh_flags']&2 and s['sh_size']:
    x=s['sh_addr'];d=s.data();assert any(lo<=x<x+len(d)<=hi for lo,hi in [(0x88e000,0x88ed00),(0x88ed00,0x88edb8),(0x894890,0x894e64)]);a[x:x+len(d)]=d
 return bytes(a)
def build(mask,bm):
 a=newapp(mask,bm);base,_=b.core._templates(None,bm)
 # Split into color window and all other code. This isolates mutable record
 # reconstruction later, without shipping whole original firmware. The
 # boundary is aligned, and exact stock slice is privately pinned.
 LO=0x850000;HI=0x86d000
 spans=optimal_spans(b.S[:LO],a[:LO],0)
 spans+=optimal_spans(b.S[LO:HI],a[LO:HI],LO,must=[(0x851000,0x859000)])
 spans+=optimal_spans(b.S[HI:],a[HI:],HI,must=[(0x895000,0x895014)]+([(0x22aa344,0x22aa348),(0x894e64,0x894ff0)] if bm else []))
 delta=b''.join(struct.pack('<II',lo,hi-lo)+a[lo:hi]+bytes((-(hi-lo))%4) for lo,hi in spans)+bytes(8)
 if len(delta)>304988:raise RuntimeError(len(delta))
 payload=b.lz4codec.fixed_size(delta,b.core.PAYLOAD_LEN);assert b.lz4codec.decode(payload,len(delta))==b.lz4codec.independent_decode(payload,len(delta))==delta
 ini,boot,cfg=base.files;nb=bytearray(boot);struct.pack_into('<I',nb,0xc10,len(delta));nb[b.core.PAYLOAD_OFFSET:b.core.PAYLOAD_OFFSET+len(payload)]=payload
 ni=bytearray(ini);struct.pack_into('<II',ni,b.core.CHECK_OFFSET,len(nb),zlib.crc32(nb))
 z=b.core._zip((bytes(ni),bytes(nb),cfg))
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x4240000);u.mem_write(0,b.S);u.mem_map(0x5000000,0x40000);u.mem_write(0x5000000,bytes(nb));u.mem_map(0x6400000,0x50000)
 u.emu_start(0x5000704,0x5000898,count=9000000);assert u.reg_read(UC_ARM_REG_PC)==0x5000898 and bytes(u.mem_read(0,len(b.S)))==a
 name=f'R23-thumb-f{mask}-l1-b{int(bm)}.zip';(out/name).write_bytes(z)
 result={'mask':mask,'blackmist':bm,'name':name,'size':len(delta),'records':len(spans),'sha':b.core.sha(z),'delta_sha':b.core.sha(delta),'app_sha':b.core.sha(a),'crc':f'{zlib.crc32(nb):08X}','loader':'PASS'}
 if mask in (0,3) and not bm:(out/(name+'.app')).write_bytes(a)
 print(result,flush=True);return result
if __name__=='__main__':
 rs=[]
 for f in range(4):
  for bm in (False,True):rs.append(build(f,bm))
 (out/'report.json').write_text(json.dumps(rs,indent=2))
 (out/'stock-color-window.bin').write_bytes(b.S[0x850000:0x86d000])
