from pathlib import Path
from keystone import *
from capstone import *
import struct,hashlib,json
src=Path('A05-ram.bin').read_bytes();assert hashlib.sha256(src).hexdigest()=='e343223dc5f64e7948c0d8b641fde90d3496a1071722f78754792d6d8c272130'
b=bytearray(src);k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(a,s):return bytes(k.asm(s,a)[0])
def load(r,a):return f'movw {r},#{a&65535};movt {r},#{a>>16}'
def put(a,data):b[a:a+len(data)]=data
P,C,LC,CTX=0x17db92c,0x896800,0x89a300,0x1b03dc4
# only allocate previously unused private A04 area
cache,pre=0x89a800,0x89a900
assert not any(src[cache:0x89aa00])
# Real 0x1022114 type2 cache validation rejected 7002 / 7004.
# Allow exact known private records only, with original screen, category, root,
# active descriptor, valid selected range and packet property. Original low IDs and errors unchanged.
s=f'''bls #0x1022264;push {{r1,r4-r7,lr}};mrs r7,apsr;cmp r0,#0x8f;bne fail;movw r4,#0x7002;cmp r3,r4;beq library;movw r4,#0x7004;cmp r3,r4;bne fail;{load('r5',LC)};mov r6,#2;b context;library: {load('r5',C)};mov r6,#24;context: {load('r4',CTX)};ldr r4,[r4];cmp r4,r5;beq record;{load('r5',P)};cmp r4,r5;bne fail;{load('r4',CTX)};ldr r4,[r4,#8];cmp r6,#24;cmpeq r4,#26;beq record;cmp r6,#2;cmpeq r4,#25;bne fail;record: mov r4,#44;mla r4,r4,r0,r2;ldrb r5,[r4];cmp r5,#2;bne fail;ldrh r5,[r4,#2];cmp r5,#0x8f;bne fail;ldrb r5,[r4,#4];cmp r5,#8;bne fail;ldr r5,[r4,#8];cmp r5,#4;bne fail;ldr r5,[r4,#0x18];cmp r5,r6;bhs fail;msr apsr_nzcvq,r7;pop {{r1,r4-r7,lr}};b #0x1022264;fail: msr apsr_nzcvq,r7;pop {{r1,r4-r7,lr}};b #0x102225c'''
code=asm(cache,s);assert len(code)<0x100;put(cache,code)
assert src[0x1022258:0x102225c]==asm(0x1022258,'bls #0x1022264');put(0x1022258,asm(0x1022258,f'b #{cache}'))
# Parent packet must be published before the native transition notification, not only after redraw.
# Only direct return from these two children to the real P with matching restored row.
s=f'''push {{r0-r3,r4-r6,lr}};mrs r6,apsr;cmp r0,#0x17;bne forward;cmp r1,#0x8f;bne forward;{load('r4',CTX)};ldr r5,[r4];{load('ip',P)};cmp r5,ip;bne forward;movw ip,#0x7002;cmp r3,ip;beq library;movw ip,#0x7004;cmp r3,ip;bne forward;mov ip,#25;b row;library:mov ip,#26;row:ldr r5,[r4,#8];cmp r5,ip;bne forward;mov r0,#0x8f;bl #0x1022560;forward:msr apsr_nzcvq,r6;pop {{r0-r3,r4-r6,lr}};b #0x2158048'''
code=asm(pre,s);assert len(code)<0x100;put(pre,code)
assert src[0x1f39204:0x1f39208]==asm(0x1f39204,'bl #0x2158048');put(0x1f39204,asm(0x1f39204,f'bl #{pre}'))
assert all(b[a:a+32768]==src[a:a+32768] for a in (0x17edb1c,0x17f5b1c,0x17fdb1c,0x1805b1c))
Path('A06-ram.bin').write_bytes(b)
edits=[]
for a,e in [(0x1022258,0x102225c),(0x1f39204,0x1f39208),(cache,0x89aa00)]:
 while a<e:
  if b[a]==src[a]:a+=1;continue
  q=a+1
  while q<e and b[q]!=src[q]:q+=1
  edits.append(dict(address=hex(a),old=src[a:q].hex(),new=b[a:q].hex()));a=q
m={'base_sha':hashlib.sha256(src).hexdigest(),'candidate_sha':hashlib.sha256(b).hexdigest(),'changed_bytes':sum(len(x['old'])//2 for x in edits),'edits':edits,'scope':'private UI cache allowlist and parent notification refresh; no LUT or effect code'}
Path('A06-delta.json').write_text(json.dumps(m,indent=2));print(m['candidate_sha'],m['changed_bytes'])
