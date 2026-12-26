# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import json,struct,itertools
from unicorn import *
from unicorn.arm_const import *
r=Path('recover');a=(r/'stream-candidate-app.bin').read_bytes()
sets=[(0x1f7f7e4,0x215a348,True),(0x2183220,0x2165ccc,False)]
regs=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3,UC_ARM_REG_R4,UC_ARM_REG_R5,UC_ARM_REG_R6,UC_ARM_REG_R7,UC_ARM_REG_R8,UC_ARM_REG_R9,UC_ARM_REG_R10,UC_ARM_REG_R11,UC_ARM_REG_R12,UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_CPSR]
count=priv=0
for (site,native,setter),id,val,desc,cursor,apsr in itertools.product(sets,[0x7ef,0x7f0,0x7f3,0x7f4,0x7f5,0x900],[0,1,2,0xffffffff],[0x8917e0,0x154fa5c,0x153885c,0x1559dc4,0x156e504,0],[0,15,16],[0,0xa0000000]):
 m=Uc(UC_ARCH_ARM,UC_MODE_ARM)
 for p in [site&~4095,native&~4095,0x893000,0x1b03000]:
  m.mem_map(p,0x1000);m.mem_write(p,a[p:p+0x1000])
 m.mem_map(0x4400000,0x2000)
 m.mem_write(0x1b03dc4,struct.pack('<III',desc,0,cursor))
 values=[id,val,20,0x1cbac70,*[0x12340000+i for i in range(9)],0x4401000,0xdead0000,apsr|0x13]
 for x,v in zip(regs,values):m.reg_write(x,v)
 h=[];writes=[]
 for end in (site+4,native):m.hook_add(UC_HOOK_CODE,lambda u,p,n,_:(h.append(p),u.emu_stop()),begin=end,end=end)
 m.hook_add(UC_HOOK_MEM_WRITE,lambda u,t,p,n,v,_:writes.append((p,n)))
 m.emu_start(site,0,count=100)
 expected=id==0x7f4 and (desc==0x8917e0 or (desc==0x154fa5c and (not setter or cursor==15))) and (not setter or val<=1)
 assert h==[site+4 if expected else native],(site,id,val,desc,cursor,h,expected)
 ref=values[:];ref[14]=site+4
 if expected:ref[0]=0;priv+=1
 assert [m.reg_read(i) for i in regs]==ref
 assert all(0x4400f00<=p<0x4401000 for p,n in writes)
 count+=1
print('PASS',count,'private',priv,'native',count-priv)
(r/'integrated-menu-arm-review.json').write_text(json.dumps({'cases':count,'private':priv,'native':count-priv,'scope':'Two exact original menu callsites; native entries byte-identical; non-private registers and APSR exact, no data writes outside stack. Actual camera still unverified.'},indent=2))
