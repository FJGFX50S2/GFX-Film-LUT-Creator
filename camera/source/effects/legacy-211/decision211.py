# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,struct,json,itertools
from unicorn import *
from unicorn.arm_const import *
a=Path('leak-all211/candidate-thumb.app').read_bytes()
u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x4240000);u.mem_write(0,a);u.mem_map(0x5000000,0x10000)
SP=0x5008000;STOP=0x500fff0;hits=[]
def hit(u,p,n,_):hits.append(p);u.emu_stop()
for p in (0x893f9c,0x893fe8,0x216d50c,0x893708,STOP):u.hook_add(UC_HOOK_CODE,hit,begin=p,end=p)
def run(pc,regs):
 hits.clear()
 for x in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12):u.reg_write(x,0)
 u.reg_write(UC_ARM_REG_CPSR,0x13);u.reg_write(UC_ARM_REG_SP,SP);u.reg_write(UC_ARM_REG_LR,STOP)
 for x,v in regs.items():u.reg_write(x,v)
 u.emu_start(pc,0,count=100);assert len(hits)==1,hits
 return hits[0]
for raw in range(256):
 assert run(0x893fe0,{UC_ARM_REG_R0:raw})==(0x893fe8 if raw in (0,2) else 0x893f9c)
# common menu wrapper: simulate native menu row ID and parent descriptor.
# actual native menu row IDs in 0x88d8a4 path verified disassembly.
for raw,row,desc in itertools.product(range(256),(0x2f2,0x2f4),(0x17db92c,0x154fa5c,0x12345678)):
 u.mem_write(0x1b03dc4,struct.pack('<I',desc));u.mem_write(0x1c93f79,bytes([raw]));u.mem_write(0x1c93f08,bytes([0x21]))
 for offset,value in ((0x6b,0),(0x6d,1),(0x70,0)):u.mem_write(0x1c93f08+offset,bytes([value]))
 result=run(0x88d8a4,{UC_ARM_REG_R0:9,UC_ARM_REG_R1:row})
 want=STOP if row==0x2f2 and desc==0x17db92c and raw not in (0,2) else 0x893708 if row==0x2f4 and desc==0x154fa5c and raw not in (0,2) else 0x216d50c
 assert result==want,(raw,row,desc,result,want)
print('raw byte 256 + menu 1536 cases PASS')
