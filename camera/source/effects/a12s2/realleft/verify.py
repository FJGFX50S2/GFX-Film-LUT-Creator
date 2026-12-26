# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import hashlib,struct,json
from unicorn import *
from unicorn.arm_const import *
src=Path('A07src/verify_a07_sd.py').read_text().split('cases=[]')[0].replace("A07-sd.bin","realleft/target.bin").replace("Path('lt-input/","Path('A07src/lt-input/")
exec(src)
files={f'A:\\GFXLUT\\{p.name}':p.read_bytes() for p in Path('A11/GFXLUT').glob('*.BIN')}
m=Machine(files.copy());m.boot();assert m.u(0x88e400)==2
ctx=0x1b03dc4;child=0x896800
regs=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12]
def setctx(desc,i):m.a.mem_write(ctx,struct.pack('<3I',desc,0x8f,i))
def call(at,args,stop=END):
 for i,x in enumerate(regs):m.a.reg_write(x,args[i] if i<len(args) else 0x11220000+i)
 m.a.reg_write(UC_ARM_REG_CPSR,0x60000013);m.a.reg_write(UC_ARM_REG_SP,SP);m.a.reg_write(UC_ARM_REG_LR,END)
 m.a.emu_start(at,stop,count=5000000);assert m.a.reg_read(UC_ARM_REG_PC)==stop,(hex(at),hex(m.a.reg_read(UC_ARM_REG_PC)))
 assert not m.handles
 return [m.a.reg_read(x) for x in regs]
notifications=[]
def original_notify(u,a,s,d):
 notifications.append(tuple(u.reg_read(x) for x in regs[:4]));assert u.reg_read(UC_ARM_REG_CPSR)&0xf0000000==0x60000000
 u.reg_write(UC_ARM_REG_R0,0xAABBCCDD);u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
m.a.hook_add(UC_HOOK_CODE,original_notify,begin=0x2134148,end=0x2134148)
def event(code):
 a=call(0x899000,[0x17,0x8f,code,0],0x215375c);assert a[:4]==[0x17,0x8f,code,0]
records=[]
for i in range(24):
 before=m.state();setctx(child,i);n=len(m.calls)
 for addr,ret in ((0x201c47c,0x201c480),(0x201c494,0x201c498),(0x20333c8,0x20333cc)):
  call(addr,[0x17,0x25,0x333,0x444],ret);assert notifications[-1]==(0x17,0x22,0x333,0x444)
  event(0x22);assert m.state()==before and len(m.calls)==n
 # DISP/BACK unmodified and cancels.
 call(0x2027d44,[0x17,0x22,0x333,0x444],0x2027d48);assert notifications[-1][1]==0x22
 event(0x22);assert m.state()==before and len(m.calls)==n
 # Confirm handlers unchanged, actual ARM downstream loads file once per successful event.
 call(0x203da48,[0x17,0x25,0x333,0x444],0x203da4c);assert notifications[-1][1]==0x25
 event(0x25);target=files[f'A:\\GFXLUT\\LUT{i+1:02}.BIN'];assert m.rd(0x851000,32768)==target and m.u(0x8975c0)==i
 assert len(m.calls)==n+3
 records.append({'index':i,'sha256':hashlib.sha256(target).hexdigest()})
checks=0
for desc in (0,0x17dbaf4,0x15512e4,0x89a300,0x17dbad4,0x154fa5c,0x17db92c):
 for i in (0,1,7,23,24):
  setctx(desc,i)
  for addr,ret in ((0x201c47c,0x201c480),(0x201c494,0x201c498),(0x20333c8,0x20333cc)):
   call(addr,[0x17,0x25,0x333,0x444],ret);assert notifications[-1]==(0x17,0x25,0x333,0x444);checks+=1
for a in (0x17edb1c,0x17f5b1c,0x17fdb1c,0x1805b1c):assert m.rd(a,32768)==BASE[a:a+32768]
assert m.u(0x827000)==0xa55a3cc3 and m.u(0x82f024)==0xa55a3cc3
print('PASS 24 actual LUT commits / 72 left cancels / 24 BACK cancels /',checks,'stock-context left calls')
Path('realleft/arm-results.json').write_text(json.dumps({'pass':True,'actual_ARM_LUT_commits':records,'left_cancel':72,'back_cancel':24,'stock_left':checks,'scope':'actual ARM entry instructions and LUT loader with controlled original-notify boundary and file API, not physical camera'},indent=2))
