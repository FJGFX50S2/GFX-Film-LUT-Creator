# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,struct,json,hashlib,itertools
sys.path[:0]=['flash-r23/src/fitter','flash-r23/deps'];import core
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from unicorn import *
from unicorn.arm_const import *
r=Path('parent-menu');k=Ks(KS_ARCH_ARM,KS_MODE_ARM);src=Path('release-input/check-install/versions/2.0.6/templates')
S=Path('flash-r23/stock-app.bin').read_bytes()
env={};exec(Path('leak-feather-v2/rare-profiles/compact_profiles.py').read_text(),env)
picks=[(mask,bm,p) for (mask,bm),p in core.FILM_PROFILES.items()]+[(mask,bm,p) for (mask,bm),p in env['PROFILES'].items() if mask]
patches={0x892000:'b #0x893cc0',0x892014:'b #0x893d00',0x892028:'b #0x893d40'}
regs=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12,UC_ARM_REG_LR,UC_ARM_REG_SP,UC_ARM_REG_CPSR]
def run(code,entry,r0,r3,desc,state,flags,mode,raw,initial):
 m=Uc(UC_ARCH_ARM,UC_MODE_ARM)
 for p in (0x892000,0x88d000,0x893000,0x891000,0x894000,0x895000,0x1b03000,0x1c93000):
  m.mem_map(p,0x1000);m.mem_write(p,bytes(code[p:p+0x1000]))
 m.mem_map(0x4400000,0x1000);m.reg_write(UC_ARM_REG_SP,0x4401000);m.reg_write(UC_ARM_REG_LR,0x4400100);m.reg_write(UC_ARM_REG_CPSR,flags|0x13)
 for reg,v in zip(regs[:13],[r0,9,10,r3,*[0x12345678+i for i in range(9)]]):m.reg_write(reg,v)
 m.mem_write(0x1b03dc4,struct.pack('<I',desc));m.mem_write(0x895000,struct.pack('<I',state));m.mem_write(0x891234,struct.pack('<I',initial))
 for x,v in ((0,mode),(0x6b,0),(0x70,0),(0x71,raw),(0x6d,1)):m.mem_write(0x1c93f08+x,bytes([v]))
 hits=[];writes=[]
 for end in (0x88da0c,0x88da04,0x88da3c,0x88da34,0x88da6c,0x88da64):
  m.hook_add(UC_HOOK_CODE,lambda u,p,n,_:(hits.append(p),u.emu_stop()),begin=end,end=end)
 m.hook_add(UC_HOOK_MEM_WRITE,lambda u,t,p,n,v,_:writes.append((p,n,v)))
 m.emu_start(entry,0,count=100)
 return hits,[m.reg_read(reg) for reg in regs],int.from_bytes(m.mem_read(0x891234,4),'little'),[w for w in writes if not 0x4400f00<=w[0]<0x4401000]
results=[]
for mask,bm,p in picks:
 a=core._read_archive((src/p['name']).read_bytes(),expected_hash=p['sha'],profile=p);old=bytearray(S)
 for x,n,i in a.records:old[x:x+n]=a.delta[i:i+n]
 new=bytearray(old)
 for addr,s in patches.items():
  assert old[addr:addr+4]==bytes(k.asm('sub ip,r3,#0x24',addr)[0]);new[addr:addr+4]=bytes(k.asm(s,addr)[0])
 assert new[0x893c00:0x893d60]==old[0x893c00:0x893d60]
 count=0
 for ent,(r0,r3),desc,state,fl,(mode,raw),initial in itertools.product(patches,[(0x2025,0x25),(0x2024,0x24),(0x1234,0x25)],[0x154fa5c,0x8917e0,0x1559dc4],[i for i in range(4) if i&mask==i],[0,0xa0000000],[(0x21,0),(0x21,2),(0x2c,0)],[0x894800,0x894870]):
  ref=run(old,ent,r0,r3,desc,state,fl,mode,raw,initial);got=run(new,ent,r0,r3,desc,state,fl,mode,raw,initial)
  assert got[:2]==ref[:2],(p['name'],ent,got,ref)
  private=r0==0x2025 and r3==0x25
  exp=initial
  if private and desc==0x154fa5c:exp=0x894840+16*state if mode!=0x2c and raw==0 else 0x894880
  if private and desc==0x8917e0:exp=0x894800
  assert got[2]==exp,(p['name'],state,desc,got[2],exp)
  expected=private and desc in (0x154fa5c,0x8917e0)
  assert len(got[3])==int(expected) and (not expected or got[3][0][:2]==(0x891234,4))
  count+=1
 if mask==3 and not bm and 'thumb' in p['name']:Path('parent-menu/fixed206.app').write_bytes(new)
 result=dict(name=p['name'],mask=mask,blackmist=bm,cases=count,app_diff=sum(x!=y for x,y in zip(old[0x892000:0x892038],new[0x892000:0x892038])),native_continuation_and_pointer='PASS')
 results.append(result);print(result,flush=True)
Path('parent-menu/summary-fix-results.json').write_text(json.dumps(results,indent=2))
