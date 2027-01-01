from pathlib import Path
import hashlib,json,struct,zlib
from unicorn import *
from unicorn.arm_const import *
p=Path('Drawer-ui27');m=json.load(open(p/'evidence/manifest.json'));b=(p/'target.bin').read_bytes();assert hashlib.sha256(b).hexdigest()==m['target']
u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
for a,n in [(0x1cb2000,0x1000),(0x1cbb000,0x1000),(0x20fc000,0x1000),(0x1157000,0x1000),(0x1f3c000,0x1000),(0x20a8000,0x1000),(0x820000,0x40000),(0x5c000,0x1000),(0x880000,0x20000),(0x12b6000,0x1000),(0x12b8000,0x1000),(0x1283000,0x1000),(0x1b03000,0x3000),(0x3611000,0x1000),(0x2c99000,0x3000),(0x7000000,0x10000),(0x180f000,0x1000),(0x18b7000,0x1000),(0x1a42000,0x1000),(0x1c8d000,0x2000),(0x1c4c000,0x1000),(0x189f000,0x1000),(0x28c8000,0x9000),(0x2909000,0x9000),(0x21a1000,0x1000),(0x218b000,0x1000)]:u.mem_map(a,n)
for q in m['patches']:
 a=q['address'];z=bytes.fromhex(q['patched_hex'])
 if 0x880000<=a<0x8a0000:u.mem_write(a,z)
u.mem_write(0x88e700,b[0x88e700:0x88e748])
for a in [0x20fc000,0x1157000]:u.mem_write(a,b[a:a+0x1000])
P=0x7000000;S=0x894b40;T=0x88ff00;CFG=0x2c99270;OUT=0x2c998fc;SRC=0x851000;SCR=0x827020;LIVE=0x28c82e0;STAGE=0x2909104
W=lambda a,v:u.mem_write(a,struct.pack('<I',v));R=lambda a:struct.unpack('<I',u.mem_read(a,4))[0]
lutdir=Path('G36-fix-quality-raw/my-inherit/app/GFXLUT');cat=(lutdir/'INDEX.BIN').read_bytes();files=[(lutdir/f'LUT{i+1:02}.BIN').read_bytes() for i in range(24)]
assert all(zlib.crc32(f)==struct.unpack_from('<I',cat,32+i*32+24)[0] for i,f in enumerate(files))
calls=[];ret=[];opened=None;issue='';apply_count=0;sleeps=0;wake_mode='persist'
def reg(n):return u.reg_read(getattr(__import__('unicorn.arm_const',fromlist=['UC_ARM_REG_'+n]),'UC_ARM_REG_'+n))
def hook(u,a,n,_):
 global opened,apply_count,sleeps
 if a==P+0x100:ret.append(reg('R0'));u.emu_stop();return
 r0,r1,r2=reg('R0'),reg('R1'),reg('R2');rv=0
 if a==0x12b8d38:
  assert r0==3;sleeps+=1
  if wake_mode=='clear' and sleeps==2:u.mem_write(0x1c8e50c,b'\0')
  if wake_mode=='scope':W(0x1b04974,1)
  if wake_mode=='page':W(S,0x301)
  if wake_mode=='second':u.mem_write(0x1c8e50b,b'\x01')
  rv=1 if wake_mode=='error' else 0
 elif a==0x12b655c:
  name=bytes(u.mem_read(r0,32)).split(b'\0')[0].decode('ascii');assert r0==0x88e540 and r1==0
  opened=int(name[-6:-4])-1;assert 0<=opened<24;calls.append(('open',opened));rv=0 if issue=='open' else 7
 elif a==0x12b66c4:
  assert (r0,r1,r2)==(7,32769,SCR);data=bytearray(files[opened])
  if issue=='crc':data[0]^=1
  if issue=='range':data[6]=1
  if issue=='short':data=data[:-8]
  u.mem_write(SCR,bytes(data));rv=len(data);calls.append(('read',len(data)))
  if issue=='cancel_read':W(0x887800,0)
  if issue=='busy_read':W(0x1cbb5d8,1<<13)
 elif a==0x12b6658:
  assert (r0,r1,r2)==(7,0,0);calls.append(('close',));rv=1 if issue=='close' else 0
 elif a==0x21a1f38:
  assert r0==CFG;rv=0 if issue=='pred' else 1
 elif a==0x21a1f48:assert (r0,r1)==(CFG,OUT);calls.append(('copy1',))
 elif a==0x21a1f58:
  assert (r0,r1)==(CFG,OUT);calls.append(('copy2',));u.mem_write(LIVE,bytes(u.mem_read(SRC,32768)))
 elif a==0x218b0e8:assert (r0,r1,r2)==(OUT-0x384,0x400,0);calls.append(('stage',))
 elif a==0x218b124:
  assert (r0,r1)==(0x400,0);calls.append(('apply',));apply_count+=1
  if issue!='always_fail' and not(issue=='apply_fail' and apply_count==1):u.mem_write(STAGE,bytes(u.mem_read(LIVE,32768)))
 elif a==0x1283ee4:assert (r0,r1,r2)==(0x180f030,4,0);calls.append(('redraw',));rv=1 if issue=='redraw' else 0
 else:return
 u.reg_write(UC_ARM_REG_R0,rv);u.reg_write(UC_ARM_REG_PC,reg('LR'))
for a in [P+0x100,0x12b8d38,0x12b655c,0x12b66c4,0x12b6658,0x21a1f38,0x21a1f48,0x21a1f58,0x218b0e8,0x218b124,0x1283ee4]:u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
def init(idx=2,page=0):
 global issue,apply_count,opened,sleeps,wake_mode
 issue='';apply_count=0;opened=None;calls.clear();ret.clear();sleeps=0;wake_mode='persist'
 u.mem_write(T,bytes(64));u.mem_write(S,bytes(64));u.mem_write(0x887800,bytes(64));u.mem_write(0x1cbb5d8,bytes(8));W(S,1|(page<<8));W(S+16,R(S));W(S+4,0xe300);W(0x36112f8,11);W(0x1b04974,0);W(0x1c4c930,0);W(0x1c4c934,0);W(0x5c184,10000)
 u.mem_write(CFG,bytes(0x140));u.mem_write(CFG+0x5a,b'\x0f');u.mem_write(CFG+0x59,b'\x01');W(OUT+0x24,LIVE)
 u.mem_write(0x88e000,cat);W(0x88e400,2);W(0x8975c0,idx)
 # Exact R22 path bytes use offsets 13/14; actual path recovered from original code.
 u.mem_write(0x88e540,b[0x88e540:0x88e560])
 for j in range(12):W(0x88e580+j*4,P+0x1000+j*32);u.mem_write(P+0x1000+j*32,cat[32+idx*32:32+idx*32+22]+bytes(10))
 for a in (SRC,LIVE,STAGE):u.mem_write(a,files[idx])
 W(0x18b7a78,1);u.mem_write(0x1a420c8,bytes(16));u.mem_write(0x1c8e500,bytes(32));u.mem_write(0x189f528,bytes(0x80));W(0x180f030,0);W(0x180f034,1);W(0x180f038,1)
def tap(col):
 u.reg_write(UC_ARM_REG_R0,214+252*col);u.reg_write(UC_ARM_REG_R1,R(S));u.reg_write(UC_ARM_REG_SP,P+0x8000);u.reg_write(UC_ARM_REG_LR,P+0x100);u.reg_write(UC_ARM_REG_CPSR,0x13);ret.clear()
 u.emu_start(0x88f200,P+0x104,count=12000000);assert len(ret)==1;return ret[0]
def table(idx):
 assert R(0x8975c0)==idx
 assert all(bytes(u.mem_read(a,32768))==files[idx] for a in (SRC,LIVE,STAGE))
 for j in range(12):assert bytes(u.mem_read(P+0x1000+j*32,22)).split(b'\0\0')[0]==cat[32+idx*32:32+idx*32+22].split(b'\0\0')[0]
# Production raw observer and gesture handler: source parser data, B00C without B00D,
# true native caller LR; native lower-level SD/ISP mocked exactly as above.
u.mem_map(0x124c000,0x2000)
passed=[]
def ret_native(u,a,n,_):
 passed.append(a);u.emu_stop()
for q in [0x124c274,0x124cd38,0x89d864]:
 u.hook_add(UC_HOOK_CODE,ret_native,begin=q,end=q)
fp=P+0x4000;evt=P+0x3000
def raw(flag,x,y):
 u.mem_write(fp-0x40,bytes([1,0,flag])+struct.pack('<HH',x,y))
 u.reg_write(UC_ARM_REG_R7,0);u.reg_write(UC_ARM_REG_FP,fp)
 u.reg_write(UC_ARM_REG_SP,P+0x8000);u.reg_write(UC_ARM_REG_CPSR,0x13)
 passed.clear();u.emu_start(0x891cd4,0x124c278,count=1000);assert passed==[0x124c274]
def event(code,sid,x,y,lr=0x124cd38):
 u.mem_write(evt,struct.pack('<5I',code,0,sid,x,y));u.reg_write(UC_ARM_REG_R0,evt)
 u.reg_write(UC_ARM_REG_SP,P+0x8000);u.reg_write(UC_ARM_REG_LR,lr)
 u.reg_write(UC_ARM_REG_CPSR,0x13);passed.clear()
 u.emu_start(0x890a00,0x124cd3c,count=12000000)
 assert passed and passed[-1] in [0x124cd38,0x89d864],passed

Q=0x887800;F=0x1cbb5d8;EV=0x1cb2c70
for a in [0x1f3c124,0x20a8dc4]:u.hook_add(UC_HOOK_CODE,ret_native,begin=a,end=a)
def poll(id=0x8044):
 W(EV,id);u.reg_write(UC_ARM_REG_R4,EV);u.reg_write(UC_ARM_REG_SP,P+0x8000);u.reg_write(UC_ARM_REG_LR,P+0x100);u.reg_write(UC_ARM_REG_CPSR,0x13);passed.clear()
 u.emu_start(0x887200,0x1f3c128,count=12000000);assert passed==[0x1f3c124],passed
def recv(id,status=0):
 W(EV,id);u.reg_write(UC_ARM_REG_R5,EV);u.reg_write(UC_ARM_REG_R6,status);u.reg_write(UC_ARM_REG_SP,P+0x8000);u.reg_write(UC_ARM_REG_CPSR,0x13);passed.clear();u.emu_start(0x887480,0x20a8dc8,count=10000);assert passed==[0x20a8dc4]
def choose(x):
 event(0xb00f,1,x,704);assert R(Q)!=0 and R(T+12)==0xa700
checks=[]
init();choose(214);assert not calls and R(T+4)==0;table(2);poll();assert R(Q)==0 and R(T+12)==0xc400;table(0);checks.append('sender only queues; stock heartbeat switches')
# D216 wait without sleeps; D22B wait with no SD read; C4 after recovery
for kind in ['D216','D22B','D214']:
 init();choose(214)
 if kind=='D216':u.mem_write(0x1c8e50c,b'\1')
 if kind=='D22B':W(SRC,0xffffffff)
 if kind=='D214':W(0x189f564,1)
 for _ in range(3):poll();assert R(Q)!=0 and not calls and sleeps==0 and R(T+4)==0
 if kind=='D216':u.mem_write(0x1c8e50c,b'\0')
 if kind=='D22B':u.mem_write(SRC,files[2])
 if kind=='D214':W(0x189f564,0)
 poll();assert R(T+12)==0xc400 and R(Q)==0;table(0);checks.append(kind+' waits without read or sleep')
for bit in [3,4,13,29]:
 init();choose(214);W(F,1<<bit);poll();assert R(Q)!=0 and not calls
 W(F,0);poll();table(0);assert R(Q)==0;checks.append('photo/write bit '+str(bit)+' defers until idle')
init();choose(214);W(S+4,0xe150);poll();assert R(Q)!=0 and not calls;W(S+4,0xe300);poll();table(0);checks.append('temporarily unrendered state waits')
for kind in ['timeout','menu','page','newraw','shutter','native-nav']:
 init();choose(214)
 if kind=='timeout':W(0x5c184,10501);poll();assert R(T+16)==0xd32a
 if kind=='menu':W(0x1b04974,1);poll()
 if kind=='page':W(S,0x301);poll()
 if kind=='newraw':raw(0x81,400,500)
 if kind=='shutter':recv(1)
 if kind=='native-nav':event(0xb00f,2,979,704)
 assert R(Q)==0 and R(T+4)==0 and not any(x[0]=='open' for x in calls);table(2);checks.append(kind+' cancels')
init();choose(214);recv(0x8044);assert R(Q)!=0;recv(0x8045);assert R(Q)!=0;recv(1,status=1);assert R(Q)!=0;poll();table(0);checks.append('timer, internal refresh, failed receive do not cancel')
init();choose(214);choose(466);poll();table(1);assert R(T+4)==1;checks.append('latest selection replaces earlier')
for fault in ['cancel_read','busy_read']:
 init();choose(214);issue=fault;poll();table(2);assert not any(x[0]=='apply' for x in calls)
 if fault=='busy_read':
  assert R(Q)!=0;W(F,0);issue='';poll();table(0);assert R(Q)==0
 else:assert R(Q)==0
 checks.append(fault+' no apply while stale or busy')
# Integrity and rollback remain intact.
for issue_name in ['crc','short','range','open','close','apply_fail']:
 init();choose(214);issue=issue_name;poll()
 table(2);assert R(Q)==0;checks.append(issue_name+' old table preserved')
init();W(T+4,8);choose(214);poll();assert R(T+4)==9;table(0);checks.append('unlimited validated changes')
# All 24 real LUTs with newest-only queue, 47 change sequence.
init()
seq=list(range(24))+list(range(22,-1,-1))
for idx in seq:
 state=1|((idx//3*3)<<8);W(S,state);W(S+16,state);W(S+4,0xe300)
 choose(214+252*(idx%3));poll();assert R(Q)==0;table(idx)
assert R(T+4)==len(seq);checks.append('47 verified full-catalog changes')
print('PASS asynchronous',len(checks),checks)
(p/'evidence/async-selection-arm.json').write_text(json.dumps({'target':m['target'],'checks':checks,'scope':'actual ARM stock photo idle, mocked SD/ISP, actual 24 LUT byte equality, native event and poll code'},indent=2))
nav=[]
for page,x,desired in [(0,889,0x301),(3,40,1),(0,979,0),(21,40,0x1201)]:
 for ec,anim in [(1,0),(0,1)]:
  init(page=page);state=R(S);u.mem_write(0x1c8e50c,bytes([ec]));W(0x189f564,anim)
  event(0xb00f,1,x,704)
  assert R(S)==state and R(T+20)==((state<<16)|desired) and R(T+24)==10000 and R(T+12)==0xa600 and not calls
  table(2);nav.append((page,x,ec,anim))
print('PASS navigation regression',nav)
(p/'evidence/async-nav-regression.json').write_text(json.dumps({'target':m['target'],'checks':nav},indent=2))
# New right-edge toggle hit geometry. AREA at y129..260 and legacy dot pass native.
edge_checks=[]
for x,y,ok in [(969,704,False),(970,704,True),(994,660,True),(994,659,False),(1023,767,True),(1024,704,False),(994,768,False),(994,200,False),(52,722,False),(994,500,False)]:
 init();W(S,0);W(S+16,0);W(S+4,0xe200)
 event(0xb00f,1,x,y)
 assert (R(S)==1)==ok and (calls==[('redraw',)])==ok,(x,y,ok,R(S),calls)
 table(2);edge_checks.append((x,y,ok))
# Full info busy deferred open unchanged. Exact native contact opens once despite X overlapping same position.
init();W(S,0);W(S+16,0);W(S+4,0xe200);u.mem_write(0x1c8e50c,b'\1');event(0xb00f,1,994,704)
assert R(S)==0 and R(T+20)==1 and R(T+12)==0xa600 and not calls
init();W(S,0);W(S+16,0);W(S+4,0xe200);raw(0x81,994,704);event(0xb00d,1,994,704);raw(1,994,704);event(0xb00c,1,994,704)
assert R(S)==1
event(0xb00f,1,994,704);assert R(S)==1 and calls==[('redraw',)]
edge_checks.append('one owned physical contact opens once, no accidental X')
print('PASS right edge toggle',edge_checks)
(p/'evidence/edge-toggle-arm.json').write_text(json.dumps({'target':m['target'],'checks':edge_checks},indent=2))
