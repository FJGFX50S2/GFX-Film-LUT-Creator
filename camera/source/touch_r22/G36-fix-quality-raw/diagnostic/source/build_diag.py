from pathlib import Path
import hashlib, json, struct
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from recover_snapshot_memory import mem
p=Path(__file__).resolve().parents[1];root=p.parents[1];base=root/'G36zj-lab/target.bin';b=base.read_bytes();h=lambda v:hashlib.sha256(v).hexdigest()
assert h(b)=='1a0f344f73a713aeffd0667dbc9f1b37b4da63b9eee417a38f357b2faba22673'
x=bytearray(b);patch=[];ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);asm=lambda s,a:bytes(ks.asm(s,a)[0])
scenes=['iq-quality-G3','F36-raw-recording-native','F36-raw-row2-native','F36-raw-back-native']
snap=[mem(root/'G36b-lab/runs'/s/'state.snap') for s in scenes]
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'))
tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
def put(a,s,cap=None,old=None):
 n=asm(s,a);e=a+len(n);o=b[a:e]
 if cap is not None:
  assert len(n)<=cap,(hex(a),len(n),cap)
  assert not any(o) and all(not any(r(a,len(n))) for r in snap),(hex(a),'nonzero')
  for d in tables:
   for k in ('table','value_table'):
    t=int(d[k],16);assert not(t<e and a<t+(d['rows']+1)*8),(hex(a),d)
  for d in tree:
   t=int(d['descriptor'],16);assert not(t<e and a<t+32),(hex(a),d)
 else:
  i=next(cs.disasm(o,a));assert len(n)==4 and (i.mnemonic,i.op_str)==old,(hex(a),i.mnemonic,i.op_str,old)
 assert all(e<=q['address'] or a>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 x[a:e]=n;patch.append(dict(address=a,original_hex=o.hex(),patched_hex=n.hex()));return len(n)
SCOPE=0x89e170;REC=0x896e5c;DRAW=0x89e458;GATE=0x89e4e4;SEND=0x89d864;RECV=0x89d8a0;DATA=0x89d8f0
# Exact known descriptors only, active GUI only. Return 1=quality or 2=RAW.
put(SCOPE,'''
push {r1-r3,lr}
ldr r1,=0x1b04974
ldrb r1,[r1]
cmp r1,#1
bne no
ldr r1,=0x1b03dc4
ldmia r1,{r1,r2}
ldr r3,=0x154f57c
cmp r1,r3
movweq r3,#0x15e
cmpeq r2,r3
moveq r0,#1
popeq {r1-r3,pc}
ldr r3,=0x154f69c
cmp r1,r3
movweq r3,#0x15f
cmpeq r2,r3
moveq r0,#2
movne r0,#0
pop {r1-r3,pc}
no:
mov r0,#0
pop {r1-r3,pc}
.ltorg
''',0x89e200-SCOPE)
# Capture B00F at dispatch and sender. This only observes, does not alter acceptance.
put(REC,f'''
push {{r4-r8,lr}}
mov r4,r0
mov r5,r1
ldr r0,[r4]
movw r1,#0xb00f
cmp r0,r1
bne done
bl #{SCOPE:#x}
cmp r0,#0
beq done
mov r6,r0
cmp r5,#2
bne coordinates
ldr r0,=0x89caf4
ldmia r0,{{r1,r2}}
orrs r0,r1,r2
moveq r5,#2
beq coordinates
cmp r1,#0
cmpne r2,#0
movne r5,#3
moveq r5,#4
coordinates:
ldr r1,[r4,#0x14]
ldr r2,[r4,#0x18]
mov r7,#15
cmp r1,#400
blo save
mov r7,#14
cmp r1,#432
blo save
movw r0,#1007
cmp r1,r0
bhi save
cmp r6,#1
moveq r0,#60
moveq r8,#7
movne r0,#214
movne r8,#3
mov r3,#0
loop:
cmp r3,r8
bhs save
cmp r2,r0
blo save
add r1,r0,#67
cmp r2,r1
movls r7,r3
bls save
add r0,r0,#77
add r3,r3,#1
b loop
save:
ldr r0,={DATA:#x}
str r6,[r0]
orr r7,r7,r5,lsl #4
str r7,[r0,#4]
done:
pop {{r4-r8,pc}}
.ltorg
''',0x896f48-REC)
put(DRAW,f'''
push {{r0-r12,lr}}
mrs ip,apsr
bl #{SCOPE:#x}
cmp r0,#0
beq old
ldr r5,={DATA:#x}
ldr r1,[r5]
cmp r1,r0
moveq r3,#0
ldreq r3,[r5,#4]
movne r3,#15
strne r0,[r5]
strne r3,[r5,#4]
lsl r1,r3,#4
ldr r2,=0x36112f8
ldr r2,[r2]
and r2,r2,#15
orr r1,r1,r2,lsl #12
ldr r2,=0x1b03dc4
ldr r2,[r2,#8]
and r2,r2,#15
orr r1,r1,r2
ldr r2,=0x2db780
add r2,r4,r2
ldr r0,=0x89ddc8
mov r3,#4
b #0x89dd40
old:
msr apsr_nzcvq,ip
pop {{r0-r12,lr}}
b #0x897e80
.ltorg
''',GATE-DRAW)
put(GATE,f'''
bl #{SCOPE:#x}
cmp r0,#0
bne #0x89df0c
bl #0x899a20
b #0x899b24
''',0x89e500-GATE)
put(SEND,f'''
push {{r0-r7,r12,lr}}
mrs r12,apsr
push {{r12,lr}}
mov r1,#1
bl #{REC:#x}
pop {{r12,lr}}
msr apsr_nzcvq,r12
pop {{r0-r7,r12,lr}}
b #0x89a6c4
''',RECV-SEND)
put(RECV,f'''
push {{r0-r7,r12,lr}}
mrs r12,apsr
push {{r12,lr}}
mov r0,r4
mov r1,#2
bl #{REC:#x}
pop {{r12,lr}}
msr apsr_nzcvq,r12
pop {{r0-r7,r12,lr}}
push {{r12,lr}}
b #0x898f78
''',DATA-RECV)
assert not any(b[DATA:DATA+8]) and all(not any(r(DATA,8)) for r in snap)
put(0x12cdcf4,f'b #{SEND:#x}',old=('b','#0x89a6c4'))
put(0x898f74,f'b #{RECV:#x}',old=('push','{ip, lr}'))
put(0x899b20,f'b #{GATE:#x}',old=('bl','#0x899a20'))
put(0x89dfb4,f'bl #{DRAW:#x}',old=('bl','#0x897e80'))
(p/'target.bin').write_bytes(x)
m=dict(base=h(b),target=h(x),patches=patch,scope='diagnostic-only exact IQ quality / RAW recording. MSTA=mode, stage, target, actual; S0 no report, S1 sender, S2 receiver both display pointers zero, S3 both nonzero, S4 only one nonzero; T F left of popup/E blank or boundary; row index zero-based. No menu behavior changes.')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
