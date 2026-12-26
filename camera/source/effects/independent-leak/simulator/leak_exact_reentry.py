# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,json,os,subprocess
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r.parent/'deps'));sys.path.insert(0,str(r/'mac-emulator'));import run
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);out=r/'leak-exact-reentry';out.mkdir();a=[]
def asm(addr,st):
 b=bytes(k.asm(st,addr)[0])
 for i in range(0,len(b),4):a.append(dict(at_ms=0,poke=dict(address=addr+i,value=int.from_bytes(b[i:i+4],'little'))))
# Exact second caller measured by global diagnostic. No global function patch.
asm(0x2183220,'bl #0x88c208')
asm(0x88c208,'''push {r4,r5,r6,lr}
 mrs r6,apsr
 movw r4,#0x7f2
 cmp r0,r4
 bne original
 movw r4,#0x3dc4
 movt r4,#0x1b0
 ldr r5,[r4]
 movw r4,#0xd178
 movt r4,#0x88
 cmp r5,r4
 bne original
 movw r4,#0x5008
 movt r4,#0x89
 ldr r0,[r4]
 cmp r0,#6
 movhi r0,#0
 msr apsr_nzcvq,r6
 pop {r4,r5,r6,pc}
 original:
 msr apsr_nzcvq,r6
 pop {r4,r5,r6,lr}
 b #0x893f00''')
a+=run.buttons('r.......',350);(out/'actions.json').write_text(json.dumps(a))
env={k:v for k,v in os.environ.items() if not k.startswith(('GFX','XT5','FUJIMOD_'))};env.update(FUJIMOD_HANDOVER_CACHE='0',GFX50S2_READOUT_HZ='54000000')
args=[str(r/'fujimod-emulator'),'boot','--camera',str(r/'stage2-cold/camera.json'),'--cpu-backend','dynarmic','--seconds','12','--wall-seconds','600','--actions',str(out/'actions.json'),'--load-snapshot',str(r/'leak-menu-exact-parent/private.snap'),'--screenshot',str(out/'screen.png'),'--save-snapshot',str(out/'private.snap')]
with (out/'trace.json').open('wb') as o,(out/'stderr.log').open('wb') as e:q=subprocess.run(args,cwd=out,env=env,stdout=o,stderr=e,timeout=660)
print(q.returncode)
