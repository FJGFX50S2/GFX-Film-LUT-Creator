# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
import hashlib,struct,json
from keystone import *
b=bytearray(Path('ram/fix.bin').read_bytes());base=bytes(b)
assert hashlib.sha256(base).hexdigest()=='5fd554181bd33c0efa9d1f5bedd5ee62186fd6a10171fe13a4a70f2e6c95ef1c'
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);writes=[]
def ld(r,a):return f'movw {r},#{a&65535};movt {r},#{a>>16}'
def code(a,s,limit=None):
 z=bytes(k.asm(s,a)[0]);assert not any(a<e and a+len(z)>l for l,e in writes)
 if limit:assert len(z)<=limit and not any(base[a:a+limit])
 b[a:a+len(z)]=z;writes.append((a,a+len(z)))
# Redirect ONLY the quick-list close event from an actual FN shortcut child to the same native child pop/commit event as IQ.
# For ordinary Fn, IQ, the library from user settings, and every other popup the event/regs are identical to the previous build.
code(0x2134148,'b #0x899980')
code(0x899980,f'''
push {{r2,r3,r4,ip,lr}};mrs ip,apsr;
cmp r0,#2;bne old;cmp r1,#0x25;cmpne r1,#0x22;bne old;
{ld('r2',0x8993fc)};ldr r3,[r2];cmp r3,#1;bne old;
{ld('r2',0x1b03dc4)};ldr r3,[r2];{ld('r4',0x896800)};cmp r3,r4;bne old;
ldr r3,[r2,#0xb80];cmp r3,#2;bne old;
ldr r3,[r2,#0xb8c];{ld('r4',0x150ed04)};cmp r3,r4;bne old;
mov r2,lr;bl #0x8990c0;cmp r4,#0;beq old;mov r0,#0x17;cmp r4,#1;moveq r1,#0x22;
old:msr apsr_nzcvq,ip;pop {{r2,r3,r4,ip,lr}};b #0x899740
''',0x180)
Path('ram/exit.bin').write_bytes(b);old=json.loads(Path('fix-writes.json').read_text());Path('exit-writes.json').write_text(json.dumps(old+[[hex(a),hex(e)] for a,e in writes]));print('exit candidate',hashlib.sha256(b).hexdigest(),sum(x!=y for x,y in zip(base,b)))
