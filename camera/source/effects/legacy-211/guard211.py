# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
import struct,json,hashlib,time
from pathlib import Path
from unicorn import *
from unicorn.arm_const import *
import numpy as np
r=Path('leak-all211');a=(r/'candidate-thumb.app').read_bytes();geo=json.loads((r/'geometry-pinned.json').read_text())
shot=0x1fb00000;ptr=0x20000000;SP=0x9002000;ret=0x9003000
sz=0x61e2400;ceil=(sz+4095)&~4095
u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
for addr,n in ((0x88e000,0x2000),(0x893000,0x3000)):
 u.mem_map(addr,n);u.mem_write(addr,a[addr:addr+n])
u.mem_map(0x120000,0x1000);u.mem_write(0x120800,b''.join(struct.pack('<I',0x20056c16|(i&0x7000000)) for i in range(0,0x6100001,0x100000)))
u.mem_map(shot,0x5000);u.mem_map(SP-0x2000,0x4000);u.mem_map(ptr-4096,ceil+8192);u.mem_map(0x27a9c000,0x10000)
initial=bytearray(b'\x80'*sz);canary=b'\xa5'*65536
u.mem_write(0x27a9c000,canary);u.mem_write(ptr-4096,b'\x5d'*4096);u.mem_write(ptr+sz,b'\x5d'*(ceil-sz+4096))
hits=[]
def hit(u,pc,n,data):
 sp=u.reg_read(UC_ARM_REG_SP)
 hits.append(tuple(u.reg_read(reg) for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3))+struct.unpack('<5I',bytes(u.mem_read(sp,20))))
u.hook_add(UC_HOOK_CODE,hit,begin=0x88ed00,end=0x88ed00)
rows=[]
for g in geo:
 W,H,P,src=g['width'],g['height'],g['pitch'],g['src']
 reference=None
 for raw,invalid in [(0,False),(2,False),(1,False),(2,True)]:
  s=bytearray(0x5000);s[0x8cc]=0x21;s[0x8e0]=6;s[0x906]=raw;s[0x33c8:0x33c8+19]=b'2000:01:01 00:00:00'
  d=[1,ptr,src,0,ptr,0,P*H,P,2*W,H,0x1000002,0]
  if invalid:d[2]=0x27a9c000
  struct.pack_into('<12I',s,0x128,*d);u.mem_write(shot,bytes(s));u.mem_write(ptr,bytes(initial));u.mem_write(0x895004,bytes(12))
  for reg,v in [(UC_ARM_REG_R0,shot),(UC_ARM_REG_R1,shot+0x128),(UC_ARM_REG_R2,6),(UC_ARM_REG_SP,SP),(UC_ARM_REG_LR,ret),(UC_ARM_REG_CPSR,0x13)]:u.reg_write(reg,v)
  hits.clear();t=time.perf_counter();u.emu_start(0x893f60,ret,count=1000000000);dt=time.perf_counter()-t
  assert u.reg_read(UC_ARM_REG_PC)==ret
  out=bytes(u.mem_read(ptr,sz));sha=hashlib.sha256(out).hexdigest()
  if raw in (0,2) and not invalid:
   assert len(hits)==1 and hits[0][:4]==(src,W,H,P//4),hits
   assert sha!=hashlib.sha256(initial).hexdigest()
   if raw==0:reference=sha
   else:assert sha==reference
   # strict outside rectangular active pairs (full stride)
   x=np.frombuffer(out,'u1');base=src-ptr
   assert np.all(x[:base]==0x80) and np.all(x[base+(H-1)*P+2*W:]==0x80)
   for y in range(H-1):assert np.all(x[base+y*P+2*W:base+(y+1)*P]==0x80)
  else:assert not hits and out==initial
  assert bytes(u.mem_read(ptr-4096,4096))==b'\x5d'*4096 and bytes(u.mem_read(ptr+sz,ceil-sz+4096))==b'\x5d'*(ceil-sz+4096)
  assert bytes(u.mem_read(0x27a9c000,len(canary)))==canary and bytes(u.mem_read(0x895004,4))==bytes(4) and bytes(u.mem_read(shot,0x5000))==bytes(s)
  row=dict(mode=g['mode'],raw=raw,invalid=invalid,hits=hits.copy(),sha256=sha,seconds=round(dt,3),canaries=True);rows.append(row);print(row,flush=True)
(r/'arm-guard211.json').write_text(json.dumps(rows,indent=2))
