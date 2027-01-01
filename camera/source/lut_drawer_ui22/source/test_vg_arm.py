from pathlib import Path
import json,hashlib,struct
from unicorn import *
from unicorn.arm_const import *
p=Path('Drawer-ui27');b=(p/'target.bin').read_bytes();m=json.load(open(p/'evidence/manifest.json'));assert hashlib.sha256(b).hexdigest()==m['target'];u=Uc(UC_ARCH_ARM,UC_MODE_ARM)
for a,n in [(0x880000,0x20000),(0x5c000,0x1000),(0x180f000,0x1000),(0x18b7000,0x1000),(0x1a42000,0x1000),(0x1c8d000,0x2000),(0x189f000,0x1000),(0x127e000,0x1000),(0x136d000,0x2000),(0x1810000,0x2000),(0x1b03000,0x3000),(0x3611000,0x1000),(0x1c4c000,0x1000),(0x2c99000,0x3000),(0x7000000,0x10000)]:u.mem_map(a,n)
for q in m['patches']:
 a=q['address'];v=bytes.fromhex(q['patched_hex'])
 if 0x880000<=a<0x8a0000:u.mem_write(a,v)
S=0x894b40;T=0x88ff00;P=0x7000000;CFG=0x2c99270;A=0x57ed000;B=0x5f40000
W=lambda a,v:u.mem_write(a,struct.pack('<I',v));R=lambda a:struct.unpack('<I',u.mem_read(a,4))[0]
cat=Path('G36-fix-quality-raw/my-inherit/app/GFXLUT/INDEX.BIN').read_bytes();u.mem_write(0x88e000,cat);W(0x88e400,2);W(0x8975c0,2)
W(0x36112f8,11);W(0x1b04974,0);u.mem_write(CFG+0x5a,b'\x0f');u.mem_write(CFG+0x59,b'\x01');u.mem_write(0x1810f04,struct.pack('<4I',0x03000400,A,B,0x00753000))
orig=struct.pack('<4f',.1,.2,.3,.4);current=orig;rects=[];ret=[];get=[];sets=[]
def reg(n):return u.reg_read(globals()['UC_ARM_REG_'+n])
def hook(u,a,n,_):
 global current
 r0,r1,r2,r3=[reg('R'+str(i)) for i in range(4)]
 if a==0x136d544:
  assert (r0,r1)==(0x1121,4);get.append(1);u.mem_write(r2,current)
 elif a==0x136d390:
  assert(r0,r1)==(0x1121,4);current=bytes(u.mem_read(r2,16));sets.append(current)
 elif a==0x136e2a8:
  assert 0<=r0<1024 and 0<=r1<768 and r2>0 and r3>0 and r0+r2<=1024 and r1+r3<=768,(r0,r1,r2,r3)
  rects.append((r0,768-r1-r3,r2,r3,current))
 elif a==0x136d030:ret.append('flush');u.emu_stop();return
 elif a==0x127ec30:ret.append(('submit',r2));u.emu_stop();return
 else:return
 u.reg_write(UC_ARM_REG_PC,reg('LR'))
for a in [0x136d544,0x136d390,0x136e2a8,0x136d030,0x127ec30]:u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
def init(state,disp=0,mode=11):
 global current
 u.mem_write(T,bytes(64));u.mem_write(S,bytes(64));W(S,state);W(0x36112f8,mode);W(0x1c4c930,disp);W(0x1c4c934,disp);W(0x1b04974,0);W(0x18b7a78,1);W(0x180f030,0);W(0x180f034,1);W(0x180f038,1);W(0x189f564,0);W(0x189f574,0);u.mem_write(0x1c8e50b,b'\0\0');W(0x5c184,10000);current=orig;rects.clear();get.clear();sets.clear();ret.clear()
def frame(plane=0xff,w=1024,h=768):
 u.mem_write(P+0x100,bytes([plane]));ret.clear()
 for k,v in dict(R5=P+0x100,R6=h,R10=w,SP=P+0x8000,LR=P+0x200,CPSR=0x13).items():u.reg_write(globals()['UC_ARM_REG_'+k],v)
 u.emu_start(0x88e800,0x136d034,count=2000000);assert ret==['flush'],(hex(reg('PC')),hex(reg('LR')),hex(reg('SP')),len(rects),[hex(reg('R'+str(i))) for i in range(13)]);assert current==orig

def submit(src=A):
 ret.clear()
 for k,v in dict(R0=0,R1=0x1810f04,R2=src,SP=P+0x8000,LR=P+0x200,CPSR=0x13).items():u.reg_write(globals()['UC_ARM_REG_'+k],v)
 u.emu_start(0x890300,0x127ec34,count=1000000);assert ret==[('submit',src)],ret
checks=[]
init(0);frame();assert len(rects)>=12 and all(970<=x and x+w<=1024 and 660<=y and y+h<=768 for x,y,w,h,_ in rects);submit();assert R(S+4)==0xe200 and R(S+12)==A and R(T+56)==0;checks.append('closed right-edge native-style toggle, original color restored and source pointer unchanged')
for state in [1,0x301,0x1501]:
 init(state);frame();assert all(0<=x and x+w<=1024 and 640<=y and y+h<=768 for x,y,w,h,_ in rects);n=len(rects);submit(B);assert R(S+4)==0xe300 and R(S+16)==state and R(S+12)==B;checks.append({'page':state,'native_rectangles':n})
for test in ['text','menu','plane','width','mode']:
 init(1,disp=2 if test=='text' else 0,mode=15 if test=='mode' else 11)
 if test=='menu':W(0x1b04974,1)
 frame(plane=4 if test=='plane' else 0xff,w=1280 if test=='width' else 1024);assert not rects and not get and not sets;checks.append(test+' no added draw')
init(0);W(T+20,1);W(T+24,10000);u.mem_write(0x1c8e50c,b'\x01');frame();assert R(S)==1 and R(T+20)==0 and R(T+52)==1;submit();assert R(S+4)==0xe300 and R(S+16)==1;checks.append('pending open consumed before drawing actual frame, not after submission')
init(1);submit();assert R(S+4)==0xe150 and R(T+28)==0xe150;checks.append('submit without native draw rejected, original buffer unchanged')
init(1);frame();W(S,0);submit();assert R(S+4)==0xe151 and R(T+28)==0xe151;checks.append('state changed between draw and submit rejected')
print('PASS',checks);(p/'evidence/vg-arm.json').write_text(json.dumps({'target':m['target'],'checks':checks,'scope':'actual ARM native calls mocked for color/rect argument and bounds, actual OEM emulator tested separately'},indent=2))
nav=[]
for old,desired,code in [(1,0x301,0xa303),(0x301,1,0xa400),(0x301,0,0xa200),(0x1201,0x1501,0xa315)]:
 init(old);W(S+16,old);W(T+20,old<<16|desired);W(T+24,10000);u.mem_write(0x1c8e50c,b'\x01')
 frame();assert R(S)==desired and R(T+20)==0 and R(T+12)==code
 submit();assert R(S+16)==desired and R(S+4)==(0xe300 if desired else 0xe200)
 nav.append((hex(old),hex(desired),hex(code)))
for mode in ['mismatch','expired','unsafe','queue']:
 init(1);W(S+16,1);W(T+20,0x10301);W(T+24,10000);u.mem_write(0x1c8e50c,b'\x01')
 if mode=='mismatch':W(S,0x601)
 if mode=='expired':W(0x5c184,10101)
 if mode=='unsafe':W(0x189f574,1)
 if mode=='queue':W(0x180f030,1)
 old=R(S);frame();assert R(S)==old and R(T+20)==0 and R(T+16)==0xd31a
 nav.append(mode+' rejected')
print('PASS pending native navigation',nav)
(p/'evidence/vg-nav-arm.json').write_text(json.dumps({'target':m['target'],'checks':nav},indent=2))
