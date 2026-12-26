# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,json,os,subprocess
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r.parent/'deps'));sys.path.insert(0,str(r/'mac-emulator'));import run
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);out=r/'leak-gray-raw-setup';out.mkdir()
a=[]
for p in [r/'leak-menu-probe-actions.json',r/'leak-menu-layout7-actions.json',r/'leak-menu-exact-parent/actions.json']:
 a +=[x for x in json.loads(p.read_text()) if 'poke' in x]
def asm(addr,st):
 b=bytes(k.asm(st,addr)[0])
 for i in range(0,len(b),4):a.append(dict(at_ms=0,poke=dict(address=addr+i,value=int.from_bytes(b[i:i+4],'little'))))
asm(0x893680,'b #0x88d8a4')
asm(0x88d8a4,'''push {r2-r4,lr}
 mrs r4,apsr
 cmp r0,#9
 bne original
 movw r2,#0x2f2
 cmp r1,r2
 bne original
 movw r2,#0x3dc4
 movt r2,#0x1b0
 ldr r2,[r2]
 movw r3,#0xb92c
 movt r3,#0x17d
 cmp r2,r3
 bne original
 movw r2,#0x3f08
 movt r2,#0x1c9
 ldrb r3,[r2,#0x71]
 cmp r3,#0
 beq original
 msr apsr_nzcvq,r4
 mov r0,#2
 pop {r2-r4,pc}
 original:
 msr apsr_nzcvq,r4
 pop {r2-r4,lr}
 push {r2-r4,lr}
 b #0x893684''')
a+=run.buttons('l..dddd..r.....',350);(out/'actions.json').write_text(json.dumps(a))
env={k:v for k,v in os.environ.items() if not k.startswith(('GFX','XT5','FUJIMOD_'))};env.update(FUJIMOD_HANDOVER_CACHE='0',GFX50S2_READOUT_HZ='54000000')
arg=[str(r/'fujimod-emulator'),'boot','--camera',str(r/'stage2-cold/camera.json'),'--cpu-backend','dynarmic','--seconds','19','--wall-seconds','600','--actions',str(out/'actions.json'),'--load-snapshot',str(r/'exact-quality-rawplus-state/private.snap'),'--screenshot',str(out/'screen.png'),'--save-snapshot',str(out/'private.snap')]
with (out/'trace.json').open('wb') as o,(out/'stderr.log').open('wb') as e:q=subprocess.run(arg,cwd=out,env=env,stdout=o,stderr=e,timeout=660)
print(q.returncode)
