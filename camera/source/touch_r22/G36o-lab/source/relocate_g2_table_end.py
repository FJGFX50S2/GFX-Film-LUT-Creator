"""LAB repair exact G36l delta: move G2 first code chunk out of user-settings
row table sentinel pointer. Preserve all existing branches and candidate logic."""
from pathlib import Path
import hashlib,json,struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];r=p.parent;g=r/'G36l-lab';b=(g/'target.bin').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest();assert H(b)==json.load(open(g/'evidence/manifest.json'))['target']
old=0x89aa6c;new=0x89ae5c
g3=json.load(open(r/'G36i-lab/evidence/manifest.json'));src=next(q for q in g3['patches'] if q['address']==old);code=bytes.fromhex(src['patched_hex']);n=len(code);assert n==148 and b[old:old+n]==code
base=bytes.fromhex(src['original_hex']);assert len(base)==n and not any(base)
for f in [g/'runs/cold-bracket/state.snap',r/'G36b-lab/runs/button-dial-page2/state.snap',r/'G36b-lab/runs/screen-settings-settle/state.snap',r/'G36b-lab/runs/setup-root/state.snap']:
 if f.exists():assert not any(mem(f)(new,n)),str(f)
assert not any(b[new:new+n])
assert b[old-4:old]==struct.pack('<I',0x7ffffffe)
c=Cs(CS_ARCH_ARM,CS_MODE_ARM);out=bytearray(b);diffs=[]
def relocate_word(w,a,dest):
 target=a+8+((w&0xffffff)-(0x1000000 if w&0x800000 else 0))*4
 mapped=new+(target-old) if old<=target<old+n else target
 if a==dest and mapped==target:return w,None
 delta=mapped-dest-8;assert delta%4==0 and -(1<<25)<=delta<(1<<25)
 return (w&0xff000000)|((delta//4)&0xffffff),(hex(a),hex(dest),hex(target),hex(mapped))
for q in g3['patches']:
 a=q['address'];v=bytes.fromhex(q['patched_hex']);assert len(v)%4==0
 loc=new if a==old else a
 for off in range(0,len(v),4):
  w=struct.unpack_from('<I',v,off)[0];dest=loc+off;w2=w
  if (w&0x0e000000)==0x0a000000:
   w2,d=relocate_word(w,a+off,dest)
   if d:diffs.append(d)
  if a==old or w2!=w:out[dest:dest+4]=struct.pack('<I',w2)
out[old:old+n]=base
assert out[old-4:old+4]==struct.pack('<2I',0x7ffffffe,0)
# Record minimal disjoint changed ranges, original bytes exact.
changed=[i for i,(x,y) in enumerate(zip(b,out)) if x!=y];ranges=[]
for i in changed:
 if ranges and i==ranges[-1][1]:ranges[-1][1]+=1
 else:ranges.append([i,i+1])
# coalesce within same instruction/region for correct runtime overlay and readability
ranges2=[]
for a,e in ranges:
 a=a&~3;e=(e+3)&~3
 if ranges2 and a<=ranges2[-1][1]:ranges2[-1][1]=max(ranges2[-1][1],e)
 else:ranges2.append([a,e])
m=dict(base=H(b),target=H(out),patches=[dict(address=a,original_hex=b[a:e].hex(),patched_hex=bytes(out[a:e]).hex()) for a,e in ranges2],scope='LAB relocation preserving native user-settings sentinel, G36l exact code',code_old=hex(old),code_new=hex(new),branch_relocations=diffs,unique_changed_bytes=len(changed))
(p/'target.bin').write_bytes(out);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],len(changed),diffs,flush=True)
