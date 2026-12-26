# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import ctypes as C,numpy as np,hashlib,json
from elftools.elf.elffile import ELFFile
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM,UC_HOOK_CODE,UC_HOOK_MEM_INVALID
from unicorn.arm_const import *
root=Path(__file__).resolve().parent
host=C.CDLL(str(root/'stream_draw_host.so'));host.stream.argtypes=[C.POINTER(C.c_uint),C.c_uint,C.c_char_p,C.c_uint];host.stream.restype=C.c_uint
sections=[]
with open(root/'stream_draw.elf','rb') as f:
 e=ELFFile(f)
 for s in e.iter_sections():
  if s['sh_flags']&2 and s['sh_size']:sections.append((s['sh_addr'],s.data()))
size=6192*16576;page=4096;ceil=(size+page-1)&~(page-1);start=0x20000000;stack=0x09001000;return_pc=0x09002000
res=[]
for ori,flags,date in [(ori,flags,b'2024:02:29 23:59:59') for ori in (0,1,2,3,4) for flags in (0,1,2,3)] + [(2,3,b'2023:02:29 00:00:00')]:
 m=Uc(UC_ARCH_ARM,UC_MODE_ARM);m.mem_map(0x892000,0x2000)
 for a,b in sections:m.mem_write(a,b)
 m.mem_map(start-page,ceil+2*page);m.mem_map(0x09000000,3*page)
 initial=np.full((6192,4144),0xaabbccdd,dtype=np.uint32)
 expect=initial.copy();count=host.stream(expect.ctypes.data_as(C.POINTER(C.c_uint)),flags,date,ori)
 m.mem_write(start,initial.tobytes());m.mem_write(start-page,b'\x5a'*page);m.mem_write(start+size,b'\x5a'*(ceil-size+page));m.mem_write(0x09000000,b'\x5a'*page);m.mem_write(0x09002100,date+b'\0')
 m.reg_write(UC_ARM_REG_CPSR,0x13);m.reg_write(UC_ARM_REG_SP,stack);m.reg_write(UC_ARM_REG_LR,return_pc)
 for r,v in [(UC_ARM_REG_R0,start),(UC_ARM_REG_R1,flags),(UC_ARM_REG_R2,0x09002100),(UC_ARM_REG_R3,ori)]:m.reg_write(r,v)
 m.emu_start(0x892c00,return_pc,count=100000000)
 got=m.reg_read(UC_ARM_REG_R0);assert got==count and m.reg_read(UC_ARM_REG_PC)==return_pc
 assert bytes(m.mem_read(start,size))==expect.tobytes(),(flags,date,ori)
 assert bytes(m.mem_read(start-page,page))==b'\x5a'*page and bytes(m.mem_read(start+size,ceil-size+page))==b'\x5a'*(ceil-size+page)
 st=bytes(m.mem_read(0x09000000,page));touched=[i for i,v in enumerate(st) if v!=0x5a];depth=page-min(touched) if touched else 0
 assert depth<=256,(flags,depth)
 res.append({'ori':ori,'flags':flags,'date':date.decode(),'rectangles':got,'stack_extent_at_most':depth,'exact':True});print(ori,flags,date,got,depth,flush=True)
(root/'date-arm-test.json').write_text(json.dumps(res,indent=2))
