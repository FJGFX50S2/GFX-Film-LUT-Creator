# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,json,os,subprocess
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r.parent/'deps'));sys.path.insert(0,str(r/'mac-emulator'));import run
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);case=sys.argv[1]
prior,keys={'off':('leak-menu-off-highlight','o.......'),'strong':('stage3-menu-selected','r....ddddd..o.......')}[case]
out=r/('leak-event-correct-'+case);out.mkdir();a=[]
def asm(addr,st):
 b=bytes(k.asm(st,addr)[0]);assert len(b)<=0xa0 or addr!=0x891d60
 for i in range(0,len(b),4):a.append(dict(at_ms=0,poke=dict(address=addr+i,value=int.from_bytes(b[i:i+4],'little'))))
asm(0x893a00,'b #0x891d60')
asm(0x891d60,'''push {r4,r5,r6,lr}
 mrs r6,apsr
 cmp r0,#0x17
 cmpeq r1,#0x8f
 cmpeq r2,#0x25
 bne done
 movw r4,#0x3dc4
 movt r4,#0x1b0
 ldr r5,[r4]
 movw r4,#0xd178
 movt r4,#0x88
 cmp r5,r4
 bne done
 movw r4,#0x3dcc
 movt r4,#0x1b0
 ldr r5,[r4]
 cmp r5,#6
 bhi done
 movw r4,#0x5008
 movt r4,#0x89
 str r5,[r4]
 done:
 msr apsr_nzcvq,r6
 pop {r4,r5,r6,lr}
 push {r4,r5,r6,r7,r8,sb,sl,fp,lr}
 b #0x893a04''')
a+=run.buttons(keys,350);(out/'actions.json').write_text(json.dumps(a))
env={k:v for k,v in os.environ.items() if not k.startswith(('GFX','XT5','FUJIMOD_'))};env.update(FUJIMOD_HANDOVER_CACHE='0',GFX50S2_READOUT_HZ='54000000')
args=[str(r/'fujimod-emulator'),'boot','--camera',str(r/'stage2-cold/camera.json'),'--cpu-backend','dynarmic','--seconds',str((350+1060*len(keys)+3000)/1000),'--wall-seconds','600','--actions',str(out/'actions.json'),'--load-snapshot',str(r/prior/'private.snap'),'--screenshot',str(out/'screen.png'),'--save-snapshot',str(out/'private.snap')]
with (out/'trace.json').open('wb') as o,(out/'stderr.log').open('wb') as e:q=subprocess.run(args,cwd=out,env=env,stdout=o,stderr=e,timeout=660)
print(q.returncode)
