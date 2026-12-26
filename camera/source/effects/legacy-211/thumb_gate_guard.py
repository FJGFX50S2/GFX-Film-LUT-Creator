# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
import ctypes as C,struct,json,time
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE
from unicorn.arm_const import *
import numpy as np
r=Path(__file__).resolve().parent
app=(r/'thumb-profiles/R23-thumb-f3-l1-b0.zip.app').read_bytes()
sections=[(0x88e000,app[0x88e000:0x890000]),(0x893000,app[0x893000:0x896000])]
rows=json.load(open(r.parent/'stage3-03/base/Stage3-01-Random-Light-Leak-Source-Review/simulator/geometry-review.json'))
row=next(x for x in rows if x['mode']=='S43');W,H=row['dimensions'];P=row['pitch_bytes'];size=P*H;ceil=(size+4095)&~4095
host=C.CDLL(str(r/'leak-compact/leak.so')).leak_for_photo;host.argtypes=[C.POINTER(C.c_uint)]+[C.c_uint]*8;host.restype=C.c_uint
shot=0x1fb00000;ptr=0x20000000;SP=0x9002000;ret=0x9003000
res=[]
for label,raw,invalid,mode in [('raw',1,False,6),('raw+jpeg',2,False,6),('altered descriptor',0,True,6),('off',0,False,0),('valid',0,False,6)]:
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x88e000,0x2000);u.mem_map(0x893000,0x3000)
 for a,b in sections:u.mem_write(a,b)
 u.mem_map(0x120000,0x1000);u.mem_write(0x120800,b''.join(struct.pack('<I',0x20056c16|(i&0x7000000)) for i in range(0,0x6100001,0x100000)))
 u.mem_map(shot,0x5000);s=bytearray(0x5000);s[0x8cc]=0x21;s[0x906]=raw;d=row['descriptor']+[2*W,H,0x1000002,0];d[2]+=64 if invalid else 0;struct.pack_into('<12I',s,0x128,*d);u.mem_write(shot,bytes(s))
 u.mem_map(SP-0x2000,0x4000);u.mem_map(ptr-4096,ceil+8192)
 initial=np.full((H,P//4),0x80808080,np.uint32);u.mem_write(ptr,initial.tobytes());u.mem_write(ptr-4096,b'\x5d'*4096);u.mem_write(ptr+size,b'\x5d'*(ceil-size+4096))
 for reg,v in [(UC_ARM_REG_R0,shot),(UC_ARM_REG_R1,shot+0x128),(UC_ARM_REG_R2,mode),(UC_ARM_REG_SP,SP),(UC_ARM_REG_LR,ret),(UC_ARM_REG_CPSR,0x13)]:u.reg_write(reg,v)
 photo=[]
 def hook(uc,addr,n,_):
  sp=uc.reg_read(UC_ARM_REG_SP)
  photo.append(tuple(uc.reg_read(reg) for reg in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3))+struct.unpack('<5I',bytes(uc.mem_read(sp,20))))
 h=u.hook_add(UC_HOOK_CODE,hook,begin=0x88ed00,end=0x88ed00)
 t=time.perf_counter();u.emu_start(0x893f60,ret,count=1000000000);dt=time.perf_counter()-t
 assert u.reg_read(UC_ARM_REG_PC)==ret
 count=u.reg_read(UC_ARM_REG_R0)
 exp=initial.copy()
 if label=='valid':
  assert len(photo)==1 and photo[0][:4]==(ptr,W,H,P//4) and photo[0][4:6]==(2,2) and photo[0][7:]==(0,0);expected=host(exp.ctypes.data_as(C.POINTER(C.c_uint)),*photo[0][1:]);assert count==expected,(count,expected)
 else:assert count==0 and not photo
 assert bytes(u.mem_read(ptr,size))==exp.tobytes()
 assert bytes(u.mem_read(ptr-4096,4096))==b'\x5d'*4096 and bytes(u.mem_read(ptr+size,ceil-size+4096))==b'\x5d'*(ceil-size+4096)
 assert bytes(u.mem_read(0x895004,4))==b'\0'*4
 res.append(dict(case=label,written_pairs=count,padding_and_canaries=True,byte_exact=True,lock_released=True,wall_ms=round(dt*1000,2)));print(res[-1],flush=True)
(r/'thumb-gate-guard.json').write_text(json.dumps(res,indent=2))
