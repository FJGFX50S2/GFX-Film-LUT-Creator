# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
from keystone import *
import struct,hashlib,json
p=Path('menu-root/candidate.bin');b=bytearray(p.read_bytes());k=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(a,s):return bytes(k.asm(s,a)[0])
def put(a,s):x=asm(a,s);b[a:a+len(x)]=x
# Root popup shares the root screen channel rather than Screen Settings' channel.
struct.pack_into('<I',b,0x896800,0x80062)
# Commit routing remains restricted to our child descriptor, and leak still uses 0x8f.
assert not any(b[0x89af40:0x89afc0])
put(0x89900c,'b #0x89af40')
put(0x89af40,'''cmp r0,#0x17;bne #0x899090;cmp r2,#0x25;bne #0x899090;
cmp r1,#0x62;bne leakcheck;
movw r4,#0x3dc4;movt r4,#0x1b0;ldr r5,[r4];movw r3,#0x6800;movt r3,#0x89;cmp r5,r3;bne #0x899090;b #0x89904c;
leakcheck:cmp r1,#0x8f;bne #0x899090;movw r4,#0x3dc4;movt r4,#0x1b0;ldr r5,[r4];movw r3,#0xa300;movt r3,#0x89;cmp r5,r3;bne #0x899090;b #0x899074''')
# Exact cache channel/property pair. Actual cache record's screen must match its argument.
assert not any(b[0x89af00:0x89af40])
put(0x89a80c,'b #0x89af00')
put(0x89af00,'''cmp r0,#0x62;bne leak;
movw r4,#0x7002;cmp r3,r4;beq #0x89a83c;b #0x89a8e0;
leak:cmp r0,#0x8f;bne #0x89a8e0;movw r4,#0x7004;cmp r3,r4;beq #0x89a82c;b #0x89a8e0''')
put(0x89a8a8,'cmp r5,r0')
p.write_bytes(b)
m=json.loads(Path('menu-root/manifest.json').read_text());m['candidate_sha']=hashlib.sha256(b).hexdigest();m['root_screen_popup']=True;Path('menu-root/manifest.json').write_text(json.dumps(m,indent=2));print(m)
