from pathlib import Path
import hashlib,json,struct
from recover_snapshot_memory import mem
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
root=Path.cwd();p=root/'Drawer-ui27';base=root/'G36-fix-quality-raw/my-inherit/target.bin';b=base.read_bytes();H=lambda v:hashlib.sha256(v).hexdigest();assert H(b)=='01515a9105ea2b0b3c9a1b20773884fd49cecffaa466d701358e67cf6da3cd9b';x=bytearray(b);ks=Ks(KS_ARCH_ARM,KS_MODE_ARM);cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);a=lambda s,n:bytes(ks.asm(s,n)[0]);patch=[]
ss=[mem(q) for q in [root/'Drawer-lab/runs/preview-cold/state.snap',root/'Drawer-lab/runs/lt-native-select/state.snap']+list((root/'G36b-lab/runs').glob('*/state.snap'))]
tables=json.load(open(root/'G36o-lab/evidence/native-map-table-audit.json'));tree=json.load(open(root/'G36c-lab/evidence/native-row-tree.json'))['items']
def put(at,v,cap=None,old=None):
 e=at+len(v);o=b[at:e]
 if cap is not None:
  assert len(v)<=cap and not any(o) and all(not any(s(at,len(v))) for s in ss),(hex(at),len(v),cap)
  for d in tables:
   for k in ('table','value_table'):
    t=int(d[k],16);assert not(t<e and at<t+(d['rows']+1)*8),(hex(at),d)
  for d in tree:
   t=int(d['descriptor'],16);assert not(t<e and at<t+32),(hex(at),d)
 else:
  i=next(cs.disasm(o,at));assert (i.mnemonic,i.op_str)==old,(hex(at),i.mnemonic,i.op_str)
 assert all(e<=q['address'] or at>=q['address']+len(bytes.fromhex(q['patched_hex'])) for q in patch)
 x[at:e]=v;patch.append(dict(address=at,original_hex=o.hex(),patched_hex=v.hex()))
A=0x890300;S=0x894b40;E=0x890a00;D=0x891f10;GT=0x892ba0
# Original native submit buffer: actual R22 records show r0=0, fixed descriptor and two native source buffers.
# Copy on submit into R22's existing alternating shadow buffers; never mutate submitted original or raw LCD registers.
# Prototype physical DISP toggles only on press; original display switch is always passed through; no LUT invocation.
fontstrings={
' ': '00000/00000/00000/00000/00000/00000/00000','-':'00000/00000/00000/11111/00000/00000/00000','_':'00000/00000/00000/00000/00000/00000/11111','?':'01110/10001/00001/00010/00100/00000/00100',
'0':'01110/10001/10011/10101/11001/10001/01110','1':'00100/01100/00100/00100/00100/00100/01110','2':'01110/10001/00001/00010/00100/01000/11111','3':'11110/00001/00001/01110/00001/00001/11110','4':'00010/00110/01010/10010/11111/00010/00010','5':'11111/10000/10000/11110/00001/00001/11110','6':'01110/10000/10000/11110/10001/10001/01110','7':'11111/00001/00010/00100/01000/01000/01000','8':'01110/10001/10001/01110/10001/10001/01110','9':'01110/10001/10001/01111/00001/00001/01110',
'A':'01110/10001/10001/11111/10001/10001/10001','B':'11110/10001/10001/11110/10001/10001/11110','C':'01111/10000/10000/10000/10000/10000/01111','D':'11110/10001/10001/10001/10001/10001/11110','E':'11111/10000/10000/11110/10000/10000/11111','F':'11111/10000/10000/11110/10000/10000/10000','G':'01111/10000/10000/10111/10001/10001/01111','H':'10001/10001/10001/11111/10001/10001/10001','I':'01110/00100/00100/00100/00100/00100/01110','J':'00111/00010/00010/00010/10010/10010/01100','K':'10001/10010/10100/11000/10100/10010/10001','L':'10000/10000/10000/10000/10000/10000/11111','M':'10001/11011/10101/10101/10001/10001/10001','N':'10001/11001/10101/10011/10001/10001/10001','O':'01110/10001/10001/10001/10001/10001/01110','P':'11110/10001/10001/11110/10000/10000/10000','Q':'01110/10001/10001/10001/10101/10010/01101','R':'11110/10001/10001/11110/10100/10010/10001','S':'01111/10000/10000/01110/00001/00001/11110','T':'11111/00100/00100/00100/00100/00100/00100','U':'10001/10001/10001/10001/10001/10001/01110','V':'10001/10001/10001/10001/10001/01010/00100','W':'10001/10001/10001/10101/10101/10101/01010','X':'10001/10001/01010/00100/01010/10001/10001','Y':'10001/10001/01010/00100/00100/00100/00100','Z':'11111/00001/00010/00100/01000/10000/11111',
'.':'00000/00000/00000/00000/00000/00110/00110','+':'00000/00100/00100/11111/00100/00100/00000','&':'01100/10010/10100/01000/10101/10010/01101','<':'00001/00010/00100/01000/00100/00010/00001','>':'10000/01000/00100/00010/00100/01000/10000'}
font=bytes(int(c,2) for ch in range(32,96) for c in fontstrings.get(chr(ch),fontstrings['?']).split('/'))
source=f'''
push {{r0-r12,lr}}
mrs r10,apsr
ldr r6,={S:#x}
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#0
bne hide
ldr r0,[sp]
cmp r0,#0
bne exit
ldr r1,[sp,#4]
ldr r2,=0x1810f04
cmp r1,r2
bne exit
ldmia r1,{{r0-r3}}
ldr r11,=0x03000400
cmp r0,r11
ldr r11,=0x057ed000
cmpeq r1,r11
ldr r11,=0x05f40000
cmpeq r2,r11
ldr r11,=0x00753000
cmpeq r3,r11
movwne r0,#0xe101
bne reject
ldr r8,[sp,#8]
cmp r8,r1
cmpne r8,r2
movwne r0,#0xe102
bne reject
bl scope
cmp r0,#1
bne hide
b #0x88ef00
ldr r7,[r6]
movw r5,#1024
ldr r11,={640*4096:#x}
/* Original native overlay may include a focus box or display text in the drawer band.
   Do not reject because painted pixels exist. We never modify the source: closed is exact passthrough, open copies to private shadow and paints only the drawer rect. */
copy_draw:
ldr r0,=0x89caf8
ldr r1,[r0]
ldr r4,=0x5bad000
cmp r1,r4
ldreq r4,=0x6300000
str r4,[r0]
mov r0,r4
mov r1,r8
mov r2,#0x360000
bl #0x12bcc50
str r4,[sp,#8]
cmp r7,#0
bne open_panel
mov r0,r4
bl #0x88fdb4
movw r0,#0xe200
b done
open_panel:
add r0,r4,r11
mov r1,r5
mov r2,#128
ldr r3,=0x17212a98
bl fill
mov r0,r4
mov r1,r7
bl panel
movw r0,#0xe300
done:
str r7,[r6,#16]
dmb sy
str r0,[r6,#4]
ldr r0,[r6,#8]
add r0,r0,#1
str r0,[r6,#8]
str r4,[r6,#12]
b exit
hide:
ldr r0,=0x1c4c930
ldmia r0,{{r1,r2}}
cmp r1,#2
cmpeq r2,#2
moveq r0,#0
streq r0,[r6]
mov r0,#0
reject:
bl #0x88f900
bl #0x88fe1c
mvn r1,#0
str r1,[r6,#16]
str r0,[r6,#4]
exit:
msr apsr_nzcvq,r10
pop {{r0-r12,lr}}
push {{r4-r8,sb,fp,lr}}
b #0x127ec30
scope:
push {{r1-r3,lr}}
ldr r0,=0x36112f8
ldr r0,[r0]
cmp r0,#8
cmpne r0,#9
cmpne r0,#11
bne no_scope
ldr r0,=0x1c4c930
ldmia r0,{{r1,r2}}
cmp r1,r2
bne no_scope
cmp r1,#1
bhi no_scope
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#0
bne no_scope
ldr r0,=0x2c99270
ldrb r2,[r0,#0x5a]
cmp r2,#15
ldrbeq r2,[r0,#0x59]
cmpeq r2,#1
ldrbeq r2,[r0,#0x4b]
cmpeq r2,#0
ldrbeq r2,[r0,#0x136]
cmpeq r2,#0
bne no_scope
ldr r0,=0x88e400
ldr r0,[r0]
cmp r0,#2
bne no_scope
ldr r0,=0x88e000
ldr r1,[r0]
cmp r1,#1
blo no_scope
cmp r1,#24
bhi no_scope
ldr r0,=0x8975c0
ldr r0,[r0]
cmp r0,r1
bhs no_scope
mov r0,#1
pop {{r1-r3,pc}}
no_scope:
mov r0,#0
pop {{r1-r3,pc}}
fill:
push {{r4-r7,lr}}
mov r4,r0
mov r5,r1
mov r6,r2
mov r7,r3
fillrow:
mov r0,r4
mov r1,r5
fillpix:
str r7,[r0],#4
subs r1,r1,#1
bne fillpix
add r4,r4,#0x1000
subs r6,r6,#1
bne fillrow
pop {{r4-r7,pc}}
panel:
push {{r4-r11,lr}}
sub sp,sp,#4
mov r4,r0
ldr r5,=0x8975c0
ldr r5,[r5]
ubfx r6,r1,#8,#5
ldr r0,=0x88e000
ldr r7,[r0]
ldr r8,={640*4096:#x}
add r8,r4,r8
mov r9,#0
panelcol:
cmp r9,#3
bhs panelend
add r10,r6,r9
cmp r10,r7
bhs panelend
mov r0,#252
mul r11,r9,r0
add r11,r8,r11,lsl #2
add r11,r11,#352
add r0,r11,#36
add r0,r0,#0xe000
mov r1,#234
mov r2,#100
cmp r10,r5
moveq r3,#1
movne r3,#0
bl #0x88fd00
ldr r1,=0x88e020
add r1,r1,r10,lsl #5
add r0,r11,#504
add r0,r0,#0x32000
mvn r2,#0
bl label
add r9,r9,#1
b panelcol
panelend:
/* All three controls occupy the same full-height hit regions shown in the approved layout. */
add r0,r8,#32
add r0,r0,#0x15000
mov r1,#72
mov r2,#86
mov r3,#0
bl #0x88fd00
add r0,r8,#176
add r0,r0,#0x32000
adr r1,left
mvn r2,#0
cmp r6,#0
ldreq r2,=0x8395a8ff
bl label
movw r0,#3408
add r0,r8,r0
add r0,r0,#0x15000
mov r1,#74
mov r2,#86
mov r3,#0
bl #0x88fd00
movw r0,#3556
add r0,r8,r0
add r0,r0,#0x32000
adr r1,right
mvn r2,#0
add r3,r6,#3
cmp r3,r7
ldrhs r2,=0x8395a8ff
bl label
movw r0,#3768
add r0,r8,r0
add r0,r0,#0x15000
mov r1,#74
mov r2,#86
mov r3,#0
bl #0x88fd00
movw r0,#3916
add r0,r8,r0
add r0,r0,#0x32000
adr r1,close
mvn r2,#0
bl label
add sp,sp,#4
pop {{r4-r11,pc}}
label:
push {{r4-r9,lr}}
sub sp,sp,#4
mov r4,r0
mov r5,r1
str r2,[sp]
mov r6,#0
lenloop:
cmp r6,#11
bhs lenend
add r0,r5,r6,lsl #1
ldrh r0,[r0]
cmp r0,#0
beq lenend
add r6,r6,#1
b lenloop
lenend:
cmp r6,#0
beq labelend
mov r7,#3
cmp r6,#9
movls r7,#4
cmp r6,#1
moveq r7,#6
add r8,r7,r7,lsl #1
lsl r8,r8,#1
mul r0,r6,r8
sub r0,r0,r7
sub r4,r4,r0,lsl #1
mov r9,#0
labelchar:
add r0,r5,r9,lsl #1
ldrh r1,[r0]
cmp r1,#97
blo glyphcase
cmp r1,#122
subls r1,r1,#32
glyphcase:
cmp r1,#32
movlo r1,#63
cmp r1,#95
movhi r1,#63
mov r0,r4
mov r2,r7
ldr r3,[sp]
bl glyph
add r4,r4,r8,lsl #2
add r9,r9,#1
cmp r9,r6
blo labelchar
labelend:
add sp,sp,#4
pop {{r4-r9,pc}}
glyph:
push {{r4-r11,lr}}
mov r4,r0
mov r6,r2
sub r1,r1,#32
rsb r1,r1,r1,lsl #3
ldr r5,=font_data
add r5,r5,r1
mov r7,#7
glyphrow:
ldrb r8,[r5],#1
mov r9,r4
mov r10,#5
glyphcol:
tst r8,#16
beq no_pixel
mov r0,r9
mov r11,#4
glyph_y:
mov r1,r0
mov r2,r6
glyph_x:
str r3,[r1],#4
subs r2,r2,#1
bne glyph_x
add r0,r0,#0x1000
subs r11,r11,#1
bne glyph_y
no_pixel:
add r9,r9,r6,lsl #2
lsl r8,r8,#1
subs r10,r10,#1
bne glyphcol
add r4,r4,#0x4000
subs r7,r7,#1
bne glyphrow
pop {{r4-r11,pc}}
.ltorg
.align 2
handle:.hword 76,85,84,0
close:.hword 88,0
left:.hword 60,0
right:.hword 62,0
.align 2
font_data:
.byte {','.join(map(str,font))}
.align 2
'''
# Need hook guard scope entry to be located by disassembly; embed same short scope in input observer or call function entry.
bin=a(source,A);put(A,bin,E-A)
# Find actual scope address from the first BL in top-level render entry (before calls to fill).
insns=list(cs.disasm(bin,A));scope=int(next(i.op_str[1:] for i in insns if i.mnemonic=='bl'),16)
# Actual native single-finger source sender. One owned gesture per session.
# Sender is called from original parser 0x124ccb4, LR 0x124cd38; non-native or unrelated events pass exact original.
# UI09-LAB separate staged color worker, no changes to existing R22 native LUT loader.
for name,at,cap in [('switch.s',0x88f200,0x400),('stage_file.s',0x88f600,0x400),('check3.s',0x88fa00,0xa0),('check3_detail.s',0x88fc20,0xe0),('glass_card.s',0x88fd00,0x200),('apply_native.s',0x88faa0,0xa0),('swap.s',0x88fb40,0x60),('publish.s',0x88fba0,0x360)]:
 z=(p/'source'/name).read_text().split('*/',1)[-1].replace('@SCOPE@',hex(scope)).replace('@STATE@',hex(S))
 if name=='glass_card.s': z=z.replace('@NAV@',hex(nav))
 code=a(z,at);put(at,code,cap)
 if name=='switch.s':
  swin=list(cs.disasm(code,at))
  calls=[int(i.op_str[1:],16) for i in swin if i.mnemonic=='bl' and 0x88f200<=int(i.op_str[1:],16)<0x88f600]
  assert len(calls)==1,calls
  redraw=calls[0]
  rest=next(i.address for i in swin if i.mnemonic=='movw' and i.op_str=='ip, #0xd214')
  queue=next(i.address for i in swin if i.mnemonic=='movw' and i.op_str=='ip, #0xd215')
  nav=at+len(code);assert nav==0x88f580
  nav_src=(p/'source/nav_ok.s').read_text().split('*/',1)[-1].replace('@REDRAW@',hex(redraw)).replace('@REST@',hex(rest)).replace('@QUEUE@',hex(queue))
  put(nav,a(nav_src,nav),0x88f600-nav)
  retry_src=(p/'source/retry_redraw.s').read_text().split('*/',1)[-1].replace('@REDRAW@',hex(redraw)).replace('@NAV@',hex(nav)).replace('@SCOPE@',hex(scope)).replace('@STATE@',hex(S))
  put(0x88f800,a(retry_src,0x88f800),0x100)
  for n,addr,cap in [('render_diag.s',0x88f900,0x100),('touch_diag.s',0x88f740,0xc0)]:
   put(addr,a((p/'source'/n).read_text().split('*/',1)[-1],addr),cap)
 if name=='glass_card.s':
  assert code[0x88fe2c-at:0x88fe2c-at+4]==bytes.fromhex('b0402de9') and code[0x88fe28-at:0x88fe28-at+4]==bytes.fromhex('1eff2fe1')
vg=(p/'source/vg_drawer.s').read_text().split('*/',1)[-1].replace('@SCOPE@',hex(scope)).replace('@FONT@','0x890840')
vg_draw,vg_submit=vg.split(".org 0x700")
put(0x88e800,a(vg_draw,0x88e800),0x700)
put(0x888000,a((p/'source/small_edge.s').read_text(),0x888000),0xf00)
put(0x88ef00,a(vg_submit,0x88ef00),0x100)
put(0x127e74c,a('bl #0x88e800',0x127e74c),old=('bl','#0x136d030'))
event=(p/'source/gesture_ui03.s').read_text().split('*/',1)[-1].replace('@SCOPE@',hex(scope)).replace('@STATE@',hex(S)).replace('@REDRAW@',hex(redraw)).replace('@NAV@',hex(nav))
put(E,a(event,E),0x891000-E)
# UI20: native UI periodic event after original processing, no SD/ISP in touch sender.
for name,at,cap in [('queue_selection.s',0x887000,0x80),('cancel_selection.s',0x887080,0x20),('raw_cancel_selection.s',0x8870a0,0x60),('pending_context.s',0x887100,0x100),('selection_poll.s',0x887200,0x200),('photo_ready.s',0x887400,0x80),('receive_cancel.s',0x887480,0x100)]:
 z=(p/'source'/name).read_text().split('*/',1)[-1].replace('@SCOPE@',hex(scope)).replace('@REDRAW@',hex(redraw))
 put(at,a(z,at),cap)
assert not any(b[0x887800:0x887840]) and all(not any(s(0x887800,64)) for s in ss)
put(0x1f7127c,a('bl #0x887200',0x1f7127c),old=('bl','#0x1f3c124'))
put(0x20a8dc0,a('b #0x887480',0x20a8dc0),old=('mov','r0, r6'))
assert not any(b[0x88ff00:0x88ff40]) and all(not any(s(0x88ff00,64)) for s in ss)

R=0x891cd4
raw=(p/'source/raw_origin.s').read_text().split('*/',1)[-1].replace('@SCOPE@',hex(scope)).replace('@STATE@',hex(S))
put(R,a(raw,R),0x891dc0-R)
diagnostic=(p/'source/diagnostic.s').read_text().split('*/',1)[-1].replace('@SCOPE@',hex(scope)).replace('@STATE@',hex(S))
put(0x891dc0,a(diagnostic,0x891dc0),D-0x891dc0)
put(0x124c270,a(f'b #{R:#x}',0x124c270),old=('cmp','r7, #0'))

gate=f'''
ldr r0,=0x1b04974
ldrb r0,[r0]
cmp r0,#1
beq #0x89df0c
b #0x89e4e4
.ltorg
'''
draw=f'''
push {{r0-r12,lr}}
mrs ip,apsr
ldr r0,=0x88ff00
ldr r1,[r0,#12]
lsr r2,r1,#8
cmp r2,#0xcd
ldreq r1,[r0,#16]
cmp r1,#0
ldreq r1,[r0,#16]
cmp r1,#0
bne showcode
ldr r0,={S:#x}
ldr r1,[r0,#36]
cmp r1,#0
ldreq r1,[r0,#4]
cmp r1,#0
movweq r1,#0xa000
showcode:
movw r2,#0xa100
cmp r1,r2
bne drawcode
ldr r0,=0x88ff00
ldr r2,[r0,#28]
cmp r2,#0
movne r1,r2
drawcode:
ldr r2,=0x2db780
add r2,r4,r2
ldr r0,=0x89ddc8
mov r3,#4
b #0x89dd40
.ltorg
'''
put(GT,a(gate,GT),0x60);put(D,a(draw,D),0x892000-D)
assert all(not any(s(S,64)) for s in ss) and not any(b[S:S+64])
put(0x127ec2c,a(f'b #{A:#x}',0x127ec2c),old=('push','{r4, r5, r6, r7, r8, sb, fp, lr}'))
put(0x12cdcf4,a(f'b #{E:#x}',0x12cdcf4),old=('b','#0x89d864'))
put(0x899b20,a(f'b #{GT:#x}',0x899b20),old=('b','#0x89e4e4'))
put(0x89dfb4,a(f'bl #{D:#x}',0x89dfb4),old=('bl','#0x89e458'))
(p/'target.bin').write_bytes(x)
m=dict(base=H(b),target=H(x),patches=patch,scope_address=hex(scope),scope='UI15-LAB: normal D314 rendering plus D316 deferred decoration; full error word protected, no long-swipe open, exclude exact text DISP mode; UI11 split diagnostics; UI10 three cards with previous/next/close buttons, full-width 1024x128 at y640 with lightweight glass appearance, temporary private shadow coverage, original UI remains untouched, direct selection staged 32KiB CRC checked, reversible source swap, native XP4 apply verified, names/index published only after three-table equality, bounded preview-only test.')
(p/'evidence/manifest.json').write_text(json.dumps(m,indent=2));print(m['target'],[(hex(q['address']),len(bytes.fromhex(q['patched_hex']))) for q in patch])
