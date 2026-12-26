# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
from keystone import *
from capstone import *
import json,struct,hashlib
A=Path('A06-ram.bin').read_bytes();S=Path('stock-app.bin').read_bytes();R=Path('r23-app.bin').read_bytes();B=bytearray(A)
assert hashlib.sha256(A).hexdigest()=='603bf6590bdd8ab2fa899e16f7f96046731f0f437e536d6042693fc2372bc3bb'
k=Ks(KS_ARCH_ARM,KS_MODE_ARM);d=Cs(CS_ARCH_ARM,CS_MODE_ARM);log=[]
def put(a,x,label):
 x=bytes(x);B[a:a+len(x)]=x;log.append([hex(a),len(x),label])
def word(a,v,label):put(a,struct.pack('<I',v),label)
def asm(a,s,label):put(a,bytes(k.asm(s,a)[0]),label)
def get(x,a):return struct.unpack_from('<I',x,a)[0]
# Verified catalog first LUT is the previously produced local test table, not fingerprints.
cat=Path('lt-input/priorboot/catalog-24/catalog-luts.bin').read_bytes();lut=cat[:32768]
assert hashlib.sha256(lut).hexdigest()=='d942ebcda1bf352bf2bd339069ccad3a9674d47ba0e941dfc358738c65841ffd'
v=struct.unpack('<16384H',lut);assert max(v)<=4095 and not any(v[3::4])
assert not any(A[0x851000:0x859000]);put(0x851000,lut,'local test LUT')
# Relocate compact slot5 route to separate zero page, NOT old resource code at 0x861100.
K=0x86f000
assert not any(A[K:K+0x1000]) and not any(S[K:K+0x1000]) and not any(R[K:K+0x1000])
asm(K,'''ldrb r3,[r0,#0x5a];cmp r3,#15;bne 0x01f24244;ldrb r3,[r0,#0x59];cmp r3,#1;bne 0x01f24244;ldrb r3,[r0,#0x4b];cmp r3,#0;bne 0x01f24244;ldrb r3,[r0,#0x136];cmp r3,#0;bne 0x01f24244;mov r0,#5;bx lr''','selector')
assert get(A,0x2195834)==get(bytes(k.asm('b #0x1f24244',0x2195834)[0]),0);asm(0x2195834,f'b #{K}','selector hook')
asm(K+0x80,'cmp r0,#5;beq 0x2195908;cmp r0,#1;b 0x2195944','bank dispatch');asm(0x2195940,f'b #{K+0x80}','bank hook')
word(0x180db1c,6,'slot upper bound')
asm(K+0xc0,'''cmp r1,#4;moveq r0,#0;beq 0x11d4258;cmp r1,#5;movweq r0,#0x1000;movteq r0,#0x85;beq 0x11d4274;movw r3,#0xdb1c;b 0x11d426c''','copy route');asm(0x11d4268,f'b #{K+0xc0}','copy hook')
asm(K+0x100,'''cmp r1,#4;moveq r0,#0;bxeq lr;cmp r1,#5;bne fallback;cmp r0,#0;bxeq lr;movw r3,#0x1000;movt r3,#0x85;str r3,[r0];mov r0,#1;bx lr;fallback:push {fp};add fp,sp,#0;b 0x11d42a4''','pointer route');asm(0x11d429c,f'b #{K+0x100}','pointer hook')
put(0x21a2aac,R[0x21a2aac:0x21a2ab0],'work6 -> ctx15')
word(0x232ab9c,K+0x160,'wire serialization pointer')
asm(K+0x160,'mov r3,#22;str r3,[r4,#0x21d];b 0x232ac88','wire22 serialization')
asm(K+0x180,'ldr r1,[r5,#0x21d];cmp r1,#22;bne 0x1f24fd8;mov r3,#6;strb r3,[r4,#5];b 0x232bfd4','wire22 deserialize');asm(0x232bf60,f'b #{K+0x180}','wire decoder hook')
# Preserve stock and RA LUT/parameter data; only add LT work6 to existing lists.
rows=json.loads(Path('lt-input/dual/ra-spc-menu-manifest.json').read_text());meta={x['address']:bytes.fromhex(x['data_hex']) for x in json.loads(Path('lt-input/native/film-meta-align.json').read_text())['patches']}
for row in rows:
 site,dst=int(row['site'],16),int(row['target'],16);src=get(A,site);stride=12 if row['table']=='availability' else 8
 old={};ref={}
 for blob,at,m in [(A,src,old),(R,dst,ref)]:
  for i in range(40):
   v=get(blob,at+i*stride);m[v]=blob[at+i*stride:at+(i+1)*stride]
   if v==0x7ffffffe:break
 want=row['ids'];extra=21 if row['table']=='enum' else 6
 assert list(old)==[v for v in want if v!=extra],(hex(site),list(old),want)
 put(dst,b''.join(ref[v] if v==extra else old[v] for v in want),'LT row insertion');word(site,dst,'LT list pointer')
 if row['table']!='availability':
  m=get(R,site+4);assert m in meta
  put(m,meta[m],'aligned RA/LT metadata');word(site+4,m,'aligned metadata pointer')
for ad,n in [(0x14e25e8,12),(0x14e27e8,12),(0x14e2628,4),(0x14e2828,4)]:put(ad,R[ad:ad+n],'enum index')
# Exact resources from already-tested old implementation. Not enabling any effects/crop hooks.
# UI resource-only blocks; no dispatcher hook from R23 copied into core ISP.
for lo,hi in [(0x850000,0x851000),(0x85c000,0x86d000),(0x879000,0x88d000),(0x891000,0x892400)]:
 assert not any(A[lo:hi]) and not any(S[lo:hi]),hex(lo)
 put(lo,R[lo:hi],'old resource definitions and helper code, only selected UI entry points enabled')
assert not any(A[0x88da00:0x88da88]);put(0x88da00,R[0x88da00:0x88da88],'resource metadata helper referenced by 0x8626c0 / 0x862720 / 0x862780')
for x in json.loads(Path('lt-input/integ/lt-icon-patches.json').read_text())['patches']:
 ad=x['address'];put(ad,bytes.fromhex(x['data_hex']),x['kind'])
# LT no longer describes 800T. Replace only bounded known text strings; all four localizations.
generic={
0x85c1b8:'Custom color',0x85c1d4:'SD card profile',0x85c240:'Custom LUT',0x85c264:'Loaded from SD',0x85c286:'Color profile.',0x85c2a8:'Choose in camera',0x85c2ce:'Color library.',0x85c32c:'Custom camera color profile',0x85c364:'Loaded from the SD card.',
0x85c540:'自定义色彩',0x85c54c:'SD卡配方',0x85c59c:'自定义色彩库',0x85c5aa:'机内选择配方',0x85c5b8:'从SD卡加载',0x85c5c6:'使用所选色表。',0x85c5d6:'保持原厂显影。',0x85c624:'加载SD卡的自定义色表',0x85c63e:'在色彩库内选择。',
0x85c7f8:'自訂色彩庫',0x85c804:'SD卡配方',0x85c854:'自訂色彩庫',0x85c862:'機內選擇配方',0x85c870:'從SD卡載入',0x85c87e:'使用所選色表。',0x85c88e:'保留原廠顯影。',0x85c8dc:'載入SD卡的自訂色表',0x85c8f6:'在色彩庫內選擇。',
0x85cab0:'カスタムカラー',0x85cac0:'SDカード設定',0x85cb14:'カスタム色',0x85cb22:'LUT設定',0x85cb30:'SDカードから',0x85cb40:'色を選択します。',0x85cb52:'色彩設定。',0x85cb9c:'SDカードのカスタム色。',0x85cbb6:'カメラ内の色彩ライブラリ。'}
for ad,t in generic.items():
 n=0
 while B[ad+n:ad+n+2]!=b'\0\0':n+=2
 v=t.encode('utf-16le')+b'\0\0';assert len(v)<=n+2,(hex(ad),t,n)
 put(ad,v+bytes(n+2-len(v)),'generic LT description')
# R23 UI resource functions only; retain private A06 callbacks for custom menu valid stock IDs.
# Old firmware wrappers all branch to original entry continuation for standard resources.
# Leave nonresource mode/effects hooks (213b...,216b...,3a9...,3aa...,3b8...) untouched.
for p in range(0x3700000,0x3c00000,4):
 if get(R,p)!=0xe51ff004 or get(S,p)==0xe51ff004:continue
 j=get(R,p+4)
 if not (0x860000<=j<0x863000 or 0x879000<=j<0x87b000):continue
 if not (0x37d0000<=p<0x37e0000 or 0x3870000<=p<0x38a0000 or p==0x39813c4 or 0x3ba0000<=p<0x3bb0000):continue
 if A[p:p+8]==S[p:p+8]:put(p,R[p:p+8],'resource lookup entry')
 else:
  # Existing A06 text hook: replace its exact original-instruction fallback with absolute R23 helper.
  # Existing scoped private names remain first and untouched; stock path stays R23 fallback.
  t=get(A,p+4);assert 0x898000<=t<0x898b00
  old=S[p:p+8]+struct.pack('<II',0xe51ff004,p+8)
  z=A[t:t+0x100].find(old);assert z>=0,(hex(p),hex(t))
  put(t+z,struct.pack('<II',0xe51ff004,j)+bytes(8),'A06 scoped text fallback chain')
# No other effects, crop, FC, or old menu handler.
for x in [0x17edb1c,0x17f5b1c,0x17fdb1c,0x1805b1c]:assert B[x:x+32768]==A[x:x+32768]
# no changes to A06 custom parent descriptors, callbacks, highlights (apart from resource fallback)
for lo,hi in [(0x896000,0x898000),(0x899000,0x89b000)]:assert B[lo:hi]==A[lo:hi]
Path('A07-static.bin').write_bytes(B);Path('A07-core-manifest.json').write_text(json.dumps({'base_sha':hashlib.sha256(A).hexdigest(),'sha':hashlib.sha256(B).hexdigest(),'changes':log},indent=2));print('A07 static',hashlib.sha256(B).hexdigest(),len(log))
