# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
from keystone import *
import ast,re,struct,hashlib,json
A=Path('A07-static.bin').read_bytes();B=bytearray(A);k=Ks(KS_ARCH_ARM,KS_MODE_ARM);log=[]
def put(a,x,desc):
 x=bytes(x);B[a:a+len(x)]=x;log.append((hex(a),len(x),desc))
def w(a,v,desc):put(a,struct.pack('<I',v),desc)
def asm(a,s,desc,limit):
 x=bytes(k.asm(s,a)[0]);assert len(x)<=limit,(desc,len(x),limit);put(a,x,desc)
def load(r,a):return f'movw {r},#{a&65535};movt {r},#{a>>16}'
assert not any(A[0x88e000:0x891000]);assert not any(A[0x827000:0x830000])
# Actual native SD scanner/transaction from the old independently verified R23 probe, relocated.
tree=ast.parse(Path('lt-input/priorboot/boot_scan_build_alt_stage.py').read_text())
scripts={}
for n in tree.body:
 if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ('crc','select','scan'):scripts[n.targets[0].id]=ast.literal_eval(n.value)
M={0x897000:0x88e000,0x898800:0x88e400,0x898900:0x88e500,0x898940:0x88e540,0x898980:0x88e580,0x898700:0x88e700,0x899000:0x88f000,0x898000:0x890000}
def relocate(s):
 for old,new in M.items():
  s=re.sub(fr'movw (r[0-9]+),#0x{old&65535:04x};movt \1,#0x{old>>16:x}',lambda m:load(m[1],new),s)
  s=s.replace(f'bl #0x{old:x}',f'bl #0x{new:x}')
 return s
# Clear old fingerprints; parent color row is withheld until a verified index+first LUT is loaded.
# Default LT test Spectra remains resident on error, unchanged; no SD write.
w(0x896000+26*8,0x7ffffffe,'hide library until valid catalogue');w(0x896000+26*8+4,0,'terminator pointer')
w(0x8975c0,0xffffffff,'unselected');w(0x8975c4,0,'CRC diagnostic')
put(0x897000,bytes(24*32),'remove test fingerprints from list')
put(0x8975d0,bytes(24*4),'remove diagnostic fingerprints')
put(0x88e500,b'A:\\GFXLUT\\INDEX.BIN\0','index path')
put(0x88e540,b'A:\\GFXLUT\\LUT01.BIN\0','numbered file path')
names=json.loads(Path('lt-input/integ/lt-icon-patches.json').read_text())['long_names']
put(0x88e580,b''.join(struct.pack('<I',int(x['address'],16)) for x in names),'12 long-name destinations')
asm(0x88e700,relocate(scripts['crc']),'native CRC32',0x100)
s=relocate(scripts['select'])
# Keep selected LUT/name/index atomic wrt validation; use private 32KiB staging. Capture busy/lifetime remains a separate test gate.
asm(0x88f000,s,'native read and validate exact size CRC/node/reserved, then publish selected LUT/name/index',0x700)
s=relocate(scripts['scan'])
# Native scan read once only; actual file success triggers list count/labels and publish last. 
# Replace old pointer publication with A06 row publication. Copy 22-byte padded names into 32-byte A06 entries.
old='movw r5,#0xb92c;movt r5,#0x17d;movw r0,#0x6000;movt r0,#0x89;str r0,[r5,#20];movw r0,#0x6100;movt r0,#0x89;str r0,[r5,#24];dmb ish;'
assert old in s
new=f'''{load('r5',0x88e000)};ldr r6,[r5];add r5,r5,#32;{load('r7',0x897000)};labelrecord:mov r8,#0;labelcopy:ldrh r9,[r5,r8];strh r9,[r7,r8];add r8,r8,#2;cmp r8,#22;blo labelcopy;add r5,r5,#32;add r7,r7,#32;subs r6,r6,#1;bne labelrecord;{load('r5',0x896000+26*8)};{load('r0',0x896800)};str r0,[r5,#4];dmb ish;movw r0,#0x7001;str r0,[r5];dmb ish;'''
s=s.replace(old,new)
asm(0x890000,s,'native cold scan and publish A06 child names and bounded list',0x900)
assert A[0x256058c:0x2560590]==bytes(k.asm('bl #0x12b655c',0x256058c)[0]);asm(0x256058c,'bl #0x890000','mount-time file hook',4)
# Existing A06 return/highlight path stays; only substitute the commit body for library.
# Leak UI branch preserves exactly A06 state and ignores actual effects.
s=f'''push {{r0-r11,lr}};sub sp,sp,#4;mrs r11,apsr;cmp r0,#0x17;cmpeq r1,#0x8f;cmpeq r2,#0x25;bne forward;{load('r4',0x1b03dc4)};ldr r5,[r4];{load('r3',0x896800)};cmp r5,r3;beq library;{load('r3',0x89a300)};cmp r5,r3;beq leak;b forward;library:ldr r0,[r4,#8];{load('r4',0x88e400)};ldr r5,[r4];cmp r5,#2;bne forward;str r0,[r4,#32];bl #0x88f000;str r0,[r4,#36];b barrier;leak:ldr r0,[r4,#8];cmp r0,#2;bhs forward;{load('r4',0x89a400)};str r0,[r4];barrier:dmb ish;forward:msr apsr_nzcvq,r11;add sp,sp,#4;pop {{r0-r11,lr}};push {{r4-r11,lr}};add fp,sp,#0x20;b #0x215375c'''
# Original 0x899000 area 512B, A06 property guard at 0x899200 untouched.
put(0x899000,bytes(0x200),'replace A06 commit only');asm(0x899000,s,'actual LUT commit and original leak UI',0x200)
# staging canaries: old memory review candidate, not camera-qualified.
for a in (0x827000,0x82f024):w(a,0xa55a3cc3,'staging boundary sentinel')
for p in [0x17edb1c,0x17f5b1c,0x17fdb1c,0x1805b1c]:assert B[p:p+32768]==A[p:p+32768]
Path('A07-sd.bin').write_bytes(B);Path('A07-sd-manifest.json').write_text(json.dumps({'base_sha':hashlib.sha256(A).hexdigest(),'sha':hashlib.sha256(B).hexdigest(),'changes':log},indent=2));print('A07 SD candidate',hashlib.sha256(B).hexdigest(),len(log))
