from pathlib import Path
from keystone import *
from capstone import *
import struct,hashlib,json
src=Path('expected-a04.bin').read_bytes();assert hashlib.sha256(src).hexdigest()=='022dbc991c3d4757f27c02809c1a63c3a51407cd9929a92bec4314f354da9d59'
b=bytearray(src);k=Ks(KS_ARCH_ARM,KS_MODE_ARM);d=Cs(CS_ARCH_ARM,CS_MODE_ARM)
# Two exact stock BL call sites: return from child (r7 = outgoing descriptor property),
# and native focus resolver, before native cursor/scroll calculations. No forced cursor writes.
ret,resolve,marker=0x89a500,0x89a600,0x89a700
assert not any(src[ret:marker+4])
def asm(a,s):return bytes(k.asm(s,a)[0])
def put(a,data):b[a:a+len(data)]=data
def load(r,a):return f'movw {r},#{a&65535};movt {r},#{a>>16}'
ctx=0x1b03dc4;P=0x17db92c
# Preserve r0-r3 and outgoing flags for original call; r4-r6 serve as saved scratch.
# Set scoped token only during actual return (0x17), from our property, to P.
# Restore previous token on exit even on failed callback; this is only synchronous UI routing.
s=f'''push {{r4-r8,lr}};mrs r8,apsr;{load('r4',marker)};ldr r5,[r4];mov r6,#0;cmp r1,#0x17;bne call;{load('ip',ctx)};ldr ip,[ip];{load('r6',P)};cmp ip,r6;mov r6,#0;bne call;movw ip,#0x7002;cmp r7,ip;movweq r6,#0x7001;beq call;movw ip,#0x7004;cmp r7,ip;movweq r6,#0x7003;call: str r6,[r4];msr apsr_nzcvq,r8;bl #0x1f38d3c;str r5,[r4];pop {{r4-r8,pc}}'''
# ip must be caller-clobbered per ABI; args intact, flags restored.
code=asm(ret,s);assert len(code)<0x100;put(ret,code)
s=f'''push {{r4-r7,lr}};mrs r7,apsr;cmp r1,#0x17;cmpeq r3,#9;bne old;{load('r4',ctx)};ldr r4,[r4];{load('r5',P)};cmp r4,r5;bne old;{load('r4',marker)};ldr r4,[r4];movw r5,#0x7001;cmp r4,r5;beq own;movw r5,#0x7003;cmp r4,r5;bne old;own:mov r0,r4;msr apsr_nzcvq,r7;pop {{r4-r7,pc}};old:msr apsr_nzcvq,r7;pop {{r4-r7,lr}};b #0x2182a80'''
code=asm(resolve,s);assert len(code)<0x100;put(resolve,code)
for a,old,new in [(0x1f39218,0x1f38d3c,ret),(0x1f38eac,0x2182a80,resolve)]:
 assert src[a:a+4]==asm(a,f'bl #{old}');put(a,asm(a,f'bl #{new}'))
assert all(b[a:a+32768]==src[a:a+32768] for a in (0x17edb1c,0x17f5b1c,0x17fdb1c,0x1805b1c))
Path('A05-ram.bin').write_bytes(b)
edits=[];i=0
for a,e in [(0x1f38eac,0x1f38eb0),(0x1f39218,0x1f3921c),(ret,marker+4)]:
 p=a
 while p<e:
  if b[p]==src[p]:p+=1;continue
  q=p+1
  while q<e and b[q]!=src[q]:q+=1
  edits.append(dict(address=hex(p),old=src[p:q].hex(),new=b[p:q].hex()));p=q
manifest={'base_sha':hashlib.sha256(src).hexdigest(),'candidate_sha':hashlib.sha256(b).hexdigest(),'edits':edits,'changed_bytes':sum(len(x['old'])//2 for x in edits),'scope':'native return focus resolver only, no LUT/effects/persistent writes'}
Path('A05-delta.json').write_text(json.dumps(manifest,indent=2));print(manifest['candidate_sha'],manifest['changed_bytes'])
