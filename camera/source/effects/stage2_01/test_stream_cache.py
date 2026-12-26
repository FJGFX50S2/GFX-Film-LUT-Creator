# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import json,struct,capstone,ctypes as C,numpy as np
from unicorn import *
from unicorn.arm_const import *
root=Path(__file__).resolve().parent;b=(root/'stream-candidate-app.bin').read_bytes()
u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
N=16576*6192;align=(N+4095)&~4095
for a,n in [(0x892000,0x4000),(0x1fb00000,0x5000),(0x6000000,0x4000),(0x20000000,align+4096)]:
 u.mem_map(a,n)
 if a==0x892000:u.mem_write(a,b[a:a+n])
u.reg_write(UC_ARM_REG_SP,0x6002000);u.reg_write(UC_ARM_REG_R7,3);u.reg_write(UC_ARM_REG_CPSR,0x13)
u.mem_write(0x6002030,struct.pack('<I',0x1fb00000));date=b'2000:01:01 00:00:00';u.mem_write(0x1fb033c8,date)
u.mem_write(0x20000000,bytes([171])*N)
def word(a):return int.from_bytes(u.mem_read(a,4),'little')
counts=[0,0];events=[]
def line(u,pc,size,args):
 i,reg=args;j=counts[i];addr=u.reg_read(reg)
 assert addr==0x20000000+(j//258)*16576+(j%258)*64,(i,j,hex(addr))
 counts[i]+=1
 if j==0:events.append(('first',hex(pc),word(0x895004)))
 u.reg_write(UC_ARM_REG_PC,pc+4)
def barrier(u,pc,size,arg):events.append((hex(pc),counts[:],word(0x895004)))
for start,end in [(0x8925c4,0x89264c),(0x892900,0x892970)]:
 for i in capstone.Cs(0,0).disasm(b[start:end],start):
  p=i.address
  if i.mnemonic=='mcr':u.hook_add(UC_HOOK_CODE,line,(0,UC_ARM_REG_R4) if start==0x8925c4 else (1,UC_ARM_REG_R0),p,p)
  if i.mnemonic=='dsb':u.hook_add(UC_HOOK_CODE,barrier,None,p,p)
u.emu_start(0x8925c4,0x892450,count=100000000)
assert u.reg_read(UC_ARM_REG_PC)==0x892450 and counts==[258*6192]*2 and word(0x895004)==0
assert len(events)==6 and all(x[2]==1 for x in events)
expect=np.full((6192,4144),0xabababab,dtype=np.uint32)
h=C.CDLL(str(root/'stream_draw_host.so'));h.stream.argtypes=[C.POINTER(C.c_uint),C.c_uint,C.c_char_p];h.stream(expect.ctypes.data_as(C.POINTER(C.c_uint)),3,date)
assert bytes(u.mem_read(0x20000000,N))==expect.tobytes()
out={'counts':counts,'events':events,'final_lock':0,'exact_pixels':True,'external_scratch_mapped':False,'scope':'CP15 instructions intercepted and address/order checked, no physical cache model'}
(root/'stream-cache-test.json').write_text(json.dumps(out,indent=2));print(out)
