# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
import json,struct,hashlib
from keystone import *
A=Path('A08-border.bin').read_bytes();F1=Path('old-f1.bin').read_bytes();F3=Path('old-f3.bin').read_bytes();BM=Path('old-f3-bm.bin').read_bytes();S=Path('stock-app.bin').read_bytes();B=bytearray(A);k=Ks(KS_ARCH_ARM,KS_MODE_ARM);changes=[]
assert hashlib.sha256(A).hexdigest()=='20d870855b6fc621c5d66ef8beb6c1b0294661a719646df3ab97b736fed3e7f1'
def put(a,b,label):
 b=bytes(b);B[a:a+len(b)]=b;changes.append([hex(a),len(b),label])
def asm(a,s,label):put(a,k.asm(s,a)[0],label)
for lo,hi in [(0x8916c8,0x891730),(0x892840,0x8928c0),(0x892900,0x89296c),(0x893740,0x8937c0),(0x893a00,0x893a94)]:
 for p in range(lo,hi):
  if F1[p]!=F3[p]:assert A[p] in (F1[p],F3[p]);B[p]=F3[p]
 changes.append([hex(lo),hi-lo,'old 2.0.11 border+date changes'])
# Old 2-row labels: both metadata fields valid.
assert struct.unpack_from('<3I',B,0x8916f0)==(0,0x2025,0x2025)
assert struct.unpack_from('<3I',B,0x891720)==(0,0x2026,0x2026)
asm(0x893b60,'and r7,r7,#3;sub r3,r7,#1;b #0x89245c','restore both effect bits, relocated helper')
# Blackmist only original tested -4 clarity response.
assert not any(A[0x894e64:0x894ff0]) and not any(S[0x894e64:0x894ff0]);assert A[0x22aa344:0x22aa348]==S[0x22aa344:0x22aa348]
put(0x894e64,BM[0x894e64:0x894ff0],'2.0.11 blackmist hook and response curve')
put(0x22aa344,BM[0x22aa344:0x22aa348],'original driver call trampoline')
for lo,hi in [(0x88c000,0x88e000),(0x88e000,0x891000),(0x896000,0x89b000),(0x851000,0x859000),(0x17edb1c,0x180db1c),(0x895000,0x895014)]:assert B[lo:hi]==A[lo:hi]
Path('A09-date-bm.bin').write_bytes(B);Path('A09-date-bm-manifest.json').write_text(json.dumps({'base_sha':hashlib.sha256(A).hexdigest(),'sha':hashlib.sha256(B).hexdigest(),'changes':changes},indent=2));print(hashlib.sha256(B).hexdigest())
