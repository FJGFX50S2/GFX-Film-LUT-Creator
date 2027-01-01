from pathlib import Path
import hashlib,struct,json
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];b=(p.parent/'setup-exclude/target.bin').read_bytes();H=lambda b:hashlib.sha256(b).hexdigest()
assert H(b)=='8d41cedf8ac8dc0c4187e2d3517d1bf1f04c9aa6811a196a7d4eec2a9d25894d'
A=0x892100;hook=0x89d918;ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0])
# Scope: tested ordinary source popups, regardless of MY slot/index. Immutable
# original six-word signature (category/type, command, metadata, row table start/end)
# must match exactly. Never rewrite live UI descriptor or parent. Native cross-row
# route uses the actual alias descriptor; confirmation/BACK send original full packets.
rules=[(0x154c844,432),(0x154f69c,432),(0x154fe14,432),(0x154f57c,432)]
code=asm("""
ldr r7,=0x1b03dc4
ldr sb,[r7]
ldr r1,=0x17d6a44
subs r2,sb,r1
blo legacy
cmp r2,#0x1e0
bhi legacy
tst r2,#31
bne legacy
ldr r1,[sb,#16]
ldr r2,=0x17d85fc
cmp r1,r2
bne legacy
ldr r0,[r7,#4]
ldr r1,[sb,#28]
cmp r0,r1
bne legacy
ldr r1,=0x1b04974
ldrb r1,[r1]
cmp r1,#1
bne legacy
ldr r1,=0x36112f8
ldr r1,[r1]
cmp r1,#9
cmpne r1,#11
cmpne r1,#15
bne legacy
adr r8,rules
match:
ldmia r8!,{r5,r6}
cmp r5,#0
beq legacy
ldr r1,[sb]
ldr r2,[r5]
cmp r1,r2
bne match
ldr r1,[sb,#4]
ldr r2,[r5,#4]
cmp r1,r2
bne match
ldr r1,[sb,#8]
ldr r2,[r5,#8]
cmp r1,r2
bne match
ldr r1,[sb,#12]
ldr r2,[r5,#12]
cmp r1,r2
bne match
ldr r1,[sb,#20]
ldr r2,[r5,#20]
cmp r1,r2
bne match
ldr r1,[sb,#24]
ldr r2,[r5,#24]
cmp r1,r2
bne match
ldr r1,[r4,#20]
cmp r1,#144
blo legacy
cmp r1,#376
blo outside
cmp r1,r6
blo consumed
mov r0,r7
ldr r2,[r4,#24]
mov r3,r6
push {ip,lr}
bl #0x89b478
pop {ip,lr}
cmn r0,#1
beq consumed
ldr r1,[r7,#8]
cmp r0,r1
beq confirm
@ Original cross-row implementation; current descriptor and native id retained.
ldr r0,[r7,#4]
b #0x89da64
outside:
ldr r1,[r4,#24]
cmp r1,#101
blo consumed
movw r2,#708
cmp r1,r2
bhi consumed
ldr r8,=0x894cdc
b send
confirm:
ldr r8,=0x894e10
send:
ldr r0,[r4,#16]
cmp r0,#0
beq consumed
ldr r1,=0x89d400
ldr r2,[r1,#4]
cmp r2,r0
strne r2,[r1,#8]
strne r0,[r1,#4]
mov r2,#0
str r2,[r1]
str r2,[r1,#12]
ldr r1,=0x89e5d0
ldr r3,[r1,#12]
cmp r3,r0
streq r2,[r1]
ldr r1,=0x89e5b0
str r2,[r1]
mov r0,r8
push {ip,lr}
bl #0x12cdcf4
pop {ip,lr}
consumed:
b #0x89dc4c
legacy:
ldr r0,=0x36112f8
b #0x89d91c
.balign 4
rules:
"""+''.join(f'.word {a:#x},{w}\n' for a,w in rules)+'.word 0,0\n.ltorg',A)
assert len(code)<=0x892400-A and not any(b[A:A+len(code)])
for f in (root/'G36b-lab/runs').glob('*/state.snap'):
 assert not any(mem(f)(A,len(code))),f
for d in json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json')):
 for k in ('table','value_table'):
  t=int(d[k],16);assert not(t<A+len(code) and A<t+(d['rows']+1)*8)
for d in json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']:
 t=int(d['descriptor'],16);assert not(t<A+len(code) and A<t+32)
i=next(Cs(CS_ARCH_ARM,CS_MODE_ARM).disasm(b[hook:hook+4],hook));assert (i.mnemonic,i.op_str)==('ldr','r0, [pc, #0x37c]')
assert struct.unpack_from('<I',b,hook+8+0x37c)[0]==0x36112f8
x=bytearray(b);patch=[]
for a,z in [(A,code),(hook,asm(f'b #{A:#x}',hook))]:
 patch.append(dict(address=a,original_hex=b[a:a+len(z)].hex(),patched_hex=z.hex()));x[a:a+len(z)]=z
m=dict(base=H(b),target=H(x),scope='EXPERIMENT R22 MY alias popup inheritance, exact dynamic slot + parent + six-word source signature, only IQ size/quality/RAW and shooting selfie. Native current descriptor/id retained. No change to existing category routes.',rules=rules,patches=patch)
(p/'target.bin').write_bytes(x);(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],len(code))
