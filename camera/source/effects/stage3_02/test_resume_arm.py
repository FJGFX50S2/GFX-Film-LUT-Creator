# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from unicorn import *
from unicorn.arm_const import *
from pathlib import Path
import struct,json
b=Path('stage3-02-app.bin').read_bytes();results=[]
def run(mode,parent,cursor=25,marker=0,raw=0,avail=0,typ=0x8f):
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0x880000,0xa0000);u.mem_write(0x880000,b[0x880000:0x920000])
 for addr,z in [(0x1b03000,0x2000),(0x1c93000,0x2000),(0x17db000,0x2000),(0x1f37000,0x1000),(0x2182000,0x1000),(0x9000000,0x10000)]:u.mem_map(addr,z)
 def w(a,v):u.mem_write(a,struct.pack('<I',v))
 def q(a):return struct.unpack('<I',u.mem_read(a,4))[0]
 w(0x1b03dc4,parent);w(0x1b03dcc,cursor);w(0x895010,marker);u.mem_write(0x1b03dfd,bytes([avail]));u.mem_write(0x1c93f79,bytes([raw]));w(0x17db92c+0x14,0x88d268)
 # Original return stub only for independent scope test; actual native call validated separately.
 u.mem_write(0x2182a80,struct.pack('<II',0xe3000163,0xe12fff1e))
 stop=[];ret=0x9009000
 def h(m,a,size,d):stop.append(a);m.emu_stop()
 u.hook_add(UC_HOOK_CODE,h,begin=ret,end=ret);u.hook_add(UC_HOOK_CODE,h,begin=0x1f37648,end=0x1f37648)
 u.reg_write(UC_ARM_REG_SP,0x9008000);u.reg_write(UC_ARM_REG_LR,ret);u.reg_write(UC_ARM_REG_R0,typ)
 u.emu_start(0x88c000 if mode=='close' else 0x88c080,0,count=300)
 assert stop
 return q(0x895010),u.reg_read(UC_ARM_REG_R0)
for mode,kwargs,expect in [
 ('close',dict(parent=0x17db92c),(1,0x8f)),('close',dict(parent=0x17db92c,cursor=24,marker=1),(0,0x8f)),('close',dict(parent=0x154fa5c,marker=1),(0,0x8f)),('close',dict(parent=0x17db92c,typ=4),(0,4)),
 ('open',dict(parent=0x17db92c,marker=1),(0,0x2f2)),('open',dict(parent=0x17db92c,marker=0),(0,0x163)),('open',dict(parent=0x17db92c,marker=1,raw=1),(0,0x163)),('open',dict(parent=0x17db92c,marker=1,raw=2),(0,0x163)),('open',dict(parent=0x17db92c,marker=1,avail=2),(0,0x163)),('open',dict(parent=0x154fa5c,marker=1),(1,0x163))]:
 out=run(mode,**kwargs);assert out==expect,(mode,kwargs,out,expect);results.append(dict(path=mode,**kwargs,actual=out,passed=True))
Path('resume-arm-scope-results.json').write_text(json.dumps(results,indent=2));print('10 independent ARM scope tests PASS')
