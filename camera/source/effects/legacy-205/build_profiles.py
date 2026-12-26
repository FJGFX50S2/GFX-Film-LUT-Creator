# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
"""2.0.4 --> selectable Stage2-03 / Stage3-02 effects profiles, candidate only.
No physical SD/camera I/O. Stage3-03 new renderer and crop intentionally excluded.
"""
from pathlib import Path
import sys,json,struct,zlib,zipfile,io,hashlib
import numpy as np
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r.parent/'flash-recover/fitter-fixed'))
sys.path.insert(0,str(r.parent/'stage3-03/deps'))
import core,lz4codec
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM
from unicorn.arm_const import UC_ARM_REG_PC
S=(r.parent/'flash-recover/stock-app.bin').read_bytes()
B=(r.parent/'flash-recover/fixed/fixed-0-app.bin').read_bytes()
M=(r.parent/'flash-recover/fixed/fixed-1-app.bin').read_bytes()
A2=(r/'stage2.bin').read_bytes();A3=(r/'stage3.bin').read_bytes()
assert core.sha(A2)=='94391ded559da75c01c301a7769c98da055bbd21059f74216d66332bd000feeb'
assert core.sha(A3)=='80ae9a181971bba9b5fc411553a0b0194cbe5b32722e94ccbf6c0f0b1ec8d2b1'
K=Ks(KS_ARCH_ARM,KS_MODE_ARM)
OUT=r/'profiles';OUT.mkdir(exist_ok=True)
# Only the explicit effect code/menu ranges. NO colour table, film name/icon,
# global legacy getters, or old -4/-5 blackmist module is imported.
STAGE2=[(0x891210,0x891250),(0x891388,0x891398),(0x8916c8,0x891730),
        (0x892094,0x894890),(0x154fa70,0x154fa78),(0x2153754,0x215375c),
        *((x,x+4) for x in (0x1f306d8,0x1f30b14,0x1f30bc8,0x1f30c54,0x1f38df8,0x1f7f7e4,0x2183220,0x22fe300))]
STAGE3=[(0x88c000,0x88c100),(0x88c208,0x88c400),(0x88c758,0x88c840),
        (0x88cef8,0x88d198),(0x88d330,0x88d350),(0x88d808,0x88d838),(0x88d8a4,0x88da00),
        (0x88e000,0x88f000),(0x891bc0,0x891e00),(0x894890,0x894e64),(0x17db940,0x17db948),
        *((x,x+4) for x in (0x1f356d8,0x1f388d0,0x1f38eac))]
GLOBAL_FLASH=[0x2157a30,0x215a348,0x2165ccc,0x216d50c]
# Reserve verified already blank in Stage3-02 and after removal of Stage2's dead wrappers.
ROW_GUARD=0x88c120
MASK_GUARD=0x88c1a0
def asm(p,code):return bytes(K.asm(code,p)[0])
def put(a,p,code):
 d=asm(p,code);a[p:p+len(d)]=d;return len(d)
def build_app(mask,leak,bm):
 base=M if bm else B
 a=bytearray(base)
 donor=A3 if leak else A2
 for lo,hi in STAGE2+(STAGE3 if leak else []):
  a[lo:hi]=donor[lo:hi]
 # Parent row cache: intercept ONLY when original caller operates on an actual
 # private row in its precise parent. Original flash and all other rows pass.
 assert not any(a[ROW_GUARD:MASK_GUARD])
 parts=['push {r3,r4,ip,lr}','mrs r4,apsr','movw ip,#0x747','cmp r0,ip','bne forward',
        'movw r3,#0x3dc4','movt r3,#0x1b0','ldr r3,[r3]']
 if mask:parts += ['movw ip,#0x2f4','cmp r1,ip','bne check_leak','movw ip,#0xfa5c','movt ip,#0x154','cmp r3,ip','beq blocked']
 parts+=['check_leak:']
 if leak:parts+=['movw ip,#0x2f2','cmp r1,ip','bne forward','movw ip,#0xb92c','movt ip,#0x17d','cmp r3,ip','beq blocked']
 parts+=['forward:','msr apsr_nzcvq,r4','pop {r3,r4,ip,lr}','b #0x1021450','blocked:','msr apsr_nzcvq,r4','mov r0,#0','pop {r3,r4,ip,pc}']
 assert put(a,ROW_GUARD,'\n'.join(parts))<=MASK_GUARD-ROW_GUARD
 # Only exact historical call site. No global flash API hook.
 put(a,0x2153688,f'bl #{ROW_GUARD}')
 # Clamp private border/date mask at entry; always preserve native exit path.
 assert not any(a[MASK_GUARD:0x88c1e4])
 assert put(a,MASK_GUARD,f'and r7,r7,#{mask}\nsub r3,r7,#1\nb #0x89245c')<=0x88c1e4-MASK_GUARD
 put(a,0x892458,f'b #{MASK_GUARD}')
 put(a,0x892904,f'and r1,r7,#{mask}')
 if mask==0:
  # Leak-only: no film-effects row and no border/date activation.
  a[0x154fa70:0x154fa78]=base[0x154fa70:0x154fa78]
  put(a,0x893a38,'b #0x893a88')
 elif mask in (1,2):
  # One selectable row, preserving original first row id/descriptor. Date-only
  # redirects the first row's label and toggles the date bit instead of frame.
  a[0x8916d0:0x8916d8]=struct.pack('<II',0x7ffffffe,0)
  a[0x8916f8:0x8916fc]=bytes(4)
  put(a,0x893a3c,'cmp r5,#0')
  put(a,0x893a50,f'and r7,r7,#{mask}')
  if mask==2:
   a[0x894800:0x894820]=a[0x894820:0x894840]
   put(a,0x893a54,'mov r8,#2')
 # Force clear exact private state at each soft boot; preserve stock bytes.
 a[0x895000:0x895014]=bytes(20)
 for addr in GLOBAL_FLASH:assert a[addr:addr+8]==S[addr:addr+8]
 assert a[0x851000:0x859000]==base[0x851000:0x859000]
 assert a[0x894e64:0x894ff4]==base[0x894e64:0x894ff4]
 assert a[0x22aa344:0x22aa348]==base[0x22aa344:0x22aa348]
 return bytes(a)
def spans_union(app,base,leak):
 # Preserve every existing base record byte-for-byte incl. form metadata
 # extents required by the fitter's locate() checks, plus changed exact words.
 spans=[(x,x+n) for x,n,_ in base.records]
 b=bytearray(S)
 for x,n,i in base.records:b[x:x+n]=base.delta[i:i+n]
 diff=np.flatnonzero(np.frombuffer(app,'<u4')!=np.frombuffer(b,'<u4'))*4
 if len(diff):
  for g in np.split(diff,np.where(np.diff(diff)>4)[0]+1):spans.append((int(g[0]),int(g[-1]+4)))
 spans.append((0x895000,0x895014))
 spans.sort();merged=[]
 for lo,hi in spans:
  if merged and lo<=merged[-1][1]:merged[-1]=(merged[-1][0],max(hi,merged[-1][1]))
  else:merged.append((lo,hi))
 # Coalesce gaps only inside private effect reserved area, not application
 # code or original data. Allow ≤ 8 byte gap, never widen original hooks.
 final=[]
 for lo,hi in merged:
  if final and 0x88c000<=final[-1][0] and lo<0x895014 and lo-final[-1][1]<=8:final[-1]=(final[-1][0],hi)
  else:final.append((lo,hi))
 return final
def profile(mask,leak,bm,validate=True):
 app=build_app(mask,leak,bm)
 base,_=core._templates(None,bool(bm))
 spans=spans_union(app,base,leak)
 delta=b''.join(struct.pack('<II',lo,hi-lo)+app[lo:hi]+bytes((-(hi-lo))%4) for lo,hi in spans)+bytes(8)
 print('candidate',mask,leak,bm,'decoded',len(delta),'records',len(spans),flush=True)
 if len(delta)>304988:raise RuntimeError(f'original loader bound exceeded {len(delta)}')
 packed=lz4codec.fixed_size(delta,core.PAYLOAD_LEN)
 assert lz4codec.independent_decode(packed,len(delta))==lz4codec.decode(packed,len(delta))==delta
 init,boot,cfg=base.files;newboot=bytearray(boot);struct.pack_into('<I',newboot,0xc10,len(delta));newboot[core.PAYLOAD_OFFSET:core.PAYLOAD_OFFSET+len(packed)]=packed
 newinit=bytearray(init);struct.pack_into('<II',newinit,core.CHECK_OFFSET,len(newboot),zlib.crc32(newboot))
 z=core._zip((bytes(newinit),bytes(newboot),cfg))
 name=f'R23-effects-f{mask}-l{int(leak)}-b{int(bm)}.zip'
 with zipfile.ZipFile(io.BytesIO(z)) as o:assert tuple(o.namelist())==core.FILENAMES and o.testzip() is None
 if validate:
  u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x4240000);u.mem_write(0,S);u.mem_map(0x5000000,0x40000);u.mem_write(0x5000000,bytes(newboot));u.mem_map(0x6400000,0x50000)
  u.emu_start(0x5000704,0x5000898,count=9000000)
  assert u.reg_read(UC_ARM_REG_PC)==0x5000898 and bytes(u.mem_read(0x6400000,len(delta)))==delta and bytes(u.mem_read(0,len(S)))==app
 (OUT/name).write_bytes(z)
 # Application only for local isolated simulation, never included in deliverable.
 if not bm and (mask in (1,2,3) and not leak or mask in (0,3) and leak):
  (OUT/(name+'.app')).write_bytes(app)
 return {'mask':mask,'leak':bool(leak),'blackmist':bool(bm),'name':name,'sha':core.sha(z),'delta_sha':core.sha(delta),'size':len(delta),'records':len(spans),'crc':f'{zlib.crc32(newboot):08X}','app_sha':core.sha(app),'actual_arm_loader':'PASS' if validate else 'not run'}
if __name__=='__main__':
 reports=[]
 for leak in (0,1):
  for mask in (0,1,2,3):
   if not leak and not mask:continue
   for bm in (0,1):
    try:reports.append(profile(mask,leak,bm))
    except Exception as e:print('FAILED',mask,leak,bm,str(e),flush=True);reports.append({'mask':mask,'leak':leak,'blackmist':bm,'error':str(e)})
    (OUT/'report.json').write_text(json.dumps(reports,indent=2))
