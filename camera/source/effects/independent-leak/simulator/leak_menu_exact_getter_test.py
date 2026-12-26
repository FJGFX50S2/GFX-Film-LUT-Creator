# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,os,json,subprocess
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r.parent/'deps'));sys.path.insert(0,str(r/'mac-emulator'));import run
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);b=(r.parent/'stage2-app.bin').read_bytes()
out=r/'leak-menu-exact-parent';out.mkdir()
pokes=[v for v in json.loads((r/'leak-menu-scoped-event/actions.json').read_text()) if 'poke' in v and (v['poke']['address']==0x893a00 or v['poke']['address']==0x895008 or 0x891d60<=v['poke']['address']<0x891e00)]
def asm(a,st,blank=False):
 x=bytes(k.asm(st,a)[0]);assert not blank or not any(b[a:a+len(x)])
 for i in range(0,len(x),4):pokes.append(dict(at_ms=0,poke=dict(address=a+i,value=int.from_bytes(x[i:i+4],'little'))))
# Exactly observed native menu getter caller; no global get/set function changes.
assert b[0x1f356d8:0x1f356dc]==bytes(k.asm('bl #0x2165ccc',0x1f356d8)[0])
asm(0x1f356d8,'bl #0x88c2d0')
asm(0x88c2d0,'''push {r4,r5,r6,lr}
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
 beq scoped
 movw r4,#0xb92c
 movt r4,#0x17d
 cmp r5,r4
 bne original
 scoped:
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
 b #0x2165ccc''',True)
pokes+=run.buttons('d..o.........',350);(out/'actions.json').write_text(json.dumps(pokes))
env={k:v for k,v in os.environ.items() if not k.startswith(('GFX','XT5','FUJIMOD_'))};env.update(FUJIMOD_HANDOVER_CACHE='0',GFX50S2_READOUT_HZ='54000000')
arg=[str(r/'fujimod-emulator'),'boot','--camera',str(r/'stage2-cold/camera.json'),'--cpu-backend','dynarmic','--seconds','16','--wall-seconds','600','--actions',str(out/'actions.json'),'--load-snapshot',str(r/'leak-child-layout7/private.snap'),'--screenshot',str(out/'screen.png'),'--save-snapshot',str(out/'private.snap')]
with (out/'trace.json').open('wb') as o,(out/'stderr.log').open('wb') as e:q=subprocess.run(arg,cwd=out,env=env,stdout=o,stderr=e,timeout=660)
print(q.returncode)
