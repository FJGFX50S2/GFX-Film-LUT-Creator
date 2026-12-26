# Project-authored historical excerpt; see camera/source/README.md and repository license.
from pathlib import Path
from keystone import *
from capstone import *
import struct,hashlib,numpy as np,json
base=Path('realleft/package/integrated-restored.bin').read_bytes();oldroot=Path('A12Rlab/candidate/integrated-restored.bin').read_bytes()
assert hashlib.sha256(base).hexdigest()=='22063ad8239d72a9461398ae9cd7cdd5777544d133f72091d68145770f6fda43'
assert hashlib.sha256(oldroot).hexdigest()=='52ee161940326a9ac46a33a63c8f98ad1a2befc8796da955ce1bdb3e7b15c6a6'
b=bytearray(base);k=Ks(KS_ARCH_ARM,KS_MODE_ARM);d=Cs(CS_ARCH_ARM,CS_MODE_ARM)
def asm(a,s):return bytes(k.asm(s,a)[0])
def put(a,z):b[a:a+len(z)]=z
def w(a,v):put(a,struct.pack('<I',v))
def code(a,s,n):
 z=asm(a,s);assert len(z)<=n,(hex(a),len(z),n);put(a,z+bytes(n-len(z)))
def cp(a,z):put(a,oldroot[a:z])
U=0x17d88bc;S=0x17db92c;C=0x896800;T=0x89aa00;V=0x89ab00
assert not any(base[T:0x89ae00])
# preserve entire user menu 11 native rows, append private library, terminal until card verified
a,z=struct.unpack_from('<2I',base,U+20);assert (a,z)==(0x17d861c,0x17d867c)
assert struct.unpack_from('<2I',base,a+11*8)==(0x7ffffffe,0)
put(T,base[a:a+12*8]);put(T+12*8,base[a+11*8:a+12*8])
put(V,base[z:z+11*48]);row=bytearray(base[0x896100+26*48:0x896100+27*48]);struct.pack_into('<I',row,0,0x35d)
put(V+11*48,row);put(V+12*48,base[z+11*48:z+12*48]);w(U+20,T);w(U+24,V)
# scanner publishes only after validated catalogue
put(0x89028c,asm(0x89028c,'movw r5,#0xaa58'))
# child reuses standard user settings channel 0x8d, with real parent descriptor
w(C,0x8008d);w(C+16,U)
# property getter: library parent and child only, leak unchanged
put(0x897c40,asm(0x897c40,'movw r5,#0x88bc'))
# check original user parent text ids do not collide with custom aliases
aliases=struct.unpack_from('<28I',base,0x897700)
assert not set(aliases)&set(struct.unpack_from('<'+'I'*(11*12),base,z))
# root old wrapper helper NOT reused; only allow library-specific aliases on exact user descriptor
for i in range(11):
 p=0x898000+i*0x100
 old=list(d.disasm(base[p+0x40:p+0x44],p+0x40))[0];fb=int(old.op_str[1:],16)
 assert old.mnemonic=='bne'
 put(p+0x40,asm(p+0x40,f'bne #{p+0xd0}'))
 assert not any(base[p+0xd0:p+0x100])
 code(p+0xd0,f'movw r5,#0x88bc;movt r5,#0x17d;cmp r4,r5;beq #{p+0x44};b #{fb}',0x30)
# availability and parent return ID dispatch, adapt previously verified two-parent branch paths
cp(0x897e00,0x897e68);put(0x897e34,asm(0x897e34,'movw r3,#0x88bc'))
cp(0x89a500,0x89a588);put(0x89a538,asm(0x89a538,'movw r6,#0x88bc'))
cp(0x89a600,0x89a680);put(0x89a638,asm(0x89a638,'movw r5,#0x88bc'))
# strict cache scope, no root selector context accepted; channel-property pair
put(0x89a80c,asm(0x89a80c,'b #0x89af00'));cp(0x89af00,0x89af30);put(0x89af00,asm(0x89af00,'cmp r0,#0x8d'))
put(0x89a8a8,asm(0x89a8a8,'cmp r5,r0'))
put(0x89a85c,asm(0x89a85c,'b #0x89ae00'))
code(0x89ae00,'''
cmp r6,#0x18;bne leak;movw r5,#0x88bc;movt r5,#0x17d;cmp r4,r5;bne #0x89a8e0;
movw r5,#0x3dc4;movt r5,#0x1b0;ldr r5,[r5,#8];cmp r5,#11;beq #0x89a890;b #0x89a8e0;
leak:movw r5,#0xb92c;movt r5,#0x17d;cmp r4,r5;bne #0x89a8e0;
movw r5,#0x3dc4;movt r5,#0x1b0;ldr r5,[r5,#8];cmp r6,#2;cmpeq r5,#25;beq #0x89a890;b #0x89a8e0
''',0x100)
# invalidation of each private parent alone; never touch original root
cp(0x89a900,0x89a99c)
put(0x89a928,asm(0x89a928,'cmp r1,#0x8d'));put(0x89a92c,asm(0x89a92c,'nop'))
put(0x89a934,asm(0x89a934,'movw ip,#0x88bc'));put(0x89a948,asm(0x89a948,'cmp r5,#11'));put(0x89a950,asm(0x89a950,'mov r0,#0x8d'))
# commit only channel0x8d+library child; leak 0x8f unchanged. Real left guarded notification retained.
put(0x89900c,asm(0x89900c,'b #0x89af40'));cp(0x89af40,0x89afa0);put(0x89af50,asm(0x89af50,'cmp r1,#0x8d'))
assert b[0x89a9a0:0x89a9d0]==base[0x89a9a0:0x89a9d0]
for at,n in [(0x201c47c,4),(0x201c494,4),(0x20333c8,4),(0x203da48,4),(0x870000,0x9000),(0x88e000,0x2000),(0x851000,32768),(0x17edb1c,4*32768),(0x17dbaf4,0x20)]:
 assert b[at:at+n]==base[at:at+n],hex(at)
diff=np.flatnonzero(np.frombuffer(base,np.uint8)!=np.frombuffer(b,np.uint8))
assert all(0x890000<=i<0x89b000 or U+20<=i<U+28 for i in diff)
Path('usermenu/target.bin').write_bytes(b)
print('target',hashlib.sha256(b).hexdigest(),'changed bytes',len(diff))
