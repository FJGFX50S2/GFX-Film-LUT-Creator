from pathlib import Path
import json,struct,hashlib
from unicorn import *
from unicorn.arm_const import *
p=Path('Drawer-ui27');b=(p/'target.bin').read_bytes()
assert hashlib.sha256(b).hexdigest()=='8ec59cab37d76218e9d196a7c31aa31dd9fa0b842524f99713176389a269b9bb'
u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
for a,n in [(0x20fc000,0x1000),(0x1157000,0x1000),(0x1cbb000,0x1000),(0x7000000,0x10000)]:
 u.mem_map(a,n)
 if a<0x1c00000 or a==0x20fc000:u.mem_write(a,b[a:a+n])
F=0x1cbb5d8;P=0x7000000;STOP=P+0x100;bits=[3,4,13,29]
W=lambda a,v:u.mem_write(a,struct.pack('<I',v));read=lambda a:struct.unpack('<I',u.mem_read(a,4))[0]
writes=[];calls=[]
def whook(u,access,addr,size,val,data):
 assert P<=addr< P+0x10000,(hex(addr),size,val)
 writes.append(addr)
def hook(u,a,n,_):
 if a==STOP:u.emu_stop()
 if a==0x1157c78:calls.append(u.reg_read(UC_ARM_REG_R0))
u.hook_add(UC_HOOK_MEM_WRITE,whook)
for a in [STOP,0x1157c78]:u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
def run(v,hi=0):
 W(F,v);W(F+4,hi);writes.clear();calls.clear()
 u.reg_write(UC_ARM_REG_SP,P+0x8000);u.reg_write(UC_ARM_REG_LR,STOP);u.reg_write(UC_ARM_REG_CPSR,0x13)
 u.emu_start(0x20fcc1c,STOP+4,count=10000)
 assert u.reg_read(UC_ARM_REG_PC)==STOP and read(F)==v and read(F+4)==hi
 return u.reg_read(UC_ARM_REG_R0),calls.copy()
rows=[]
for k in range(16):
 v=sum(1<<bit for j,bit in enumerate(bits) if k>>j&1)
 got,cs=run(v);assert got==(k==0),(v,got);rows.append({'busy_bits':hex(v),'free':got,'stock_checks':[hex(x) for x in cs]})
for bit in range(32):
 if bit not in bits:
  got,cs=run(1<<bit,0xffffffff);assert got==1,(bit,got)
print('PASS',len(rows),'busy combinations and',28,'unrelated flags; no non-stack writes')
Path('Drawer-ui27/evidence/stock-photo-free.json').write_text(json.dumps({'scope':'real 50S II stock ARM predicate and its stock flag read; controlled flag memory, no camera','predicate':'0x20fcc1c','flag_reader':'0x1157c78','flag_word':'0x1cbb5d8','checked_bits':bits,'results':rows,'unrelated_bits_pass':28,'non_stack_writes':0},indent=2))
