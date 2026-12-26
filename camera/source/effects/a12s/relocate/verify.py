# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import struct,json,zlib,hashlib
src=Path('A07src/verify_a07_sd.py').read_text().split('cases=[]')[0].replace("A07-sd.bin","relocate/target.bin").replace("Path('lt-input/","Path('A07src/lt-input/")
exec(src)
initial={f'A:\\GFXLUT\\{p.name}':p.read_bytes() for p in Path('A11/GFXLUT').glob('*.BIN')}
root=0x17db92c;oldparent=0x17dbaf4;child=0x896800;leak=0x89a300;L=0x896000;CTX=0x1b03dc4
r=[]
for kind,files in [('valid',initial),('missing',{k:v for k,v in initial.items() if 'INDEX' not in k}),('badcrc',{**initial,'A:\\GFXLUT\\INDEX.BIN':initial['A:\\GFXLUT\\INDEX.BIN'][:-1]+bytes([initial['A:\\GFXLUT\\INDEX.BIN'][-1]^1])})]:
 m=Machine(files);m.boot();expect=kind=='valid'
 assert m.u(0x88e400)==(2 if expect else 3)
 assert m.rd(L+26*8,8)==struct.pack('<II',0x7001,child) if expect else m.rd(L+26*8,8)==struct.pack('<II',0x7ffffffe,0)
 assert m.u(0x17dbaf4+20)==struct.unpack_from("<I",BASE,0x17dbaf4+20)[0]
 assert m.u(child+16)==root
 if expect:
  for i in range(24):
   assert m.run(0x88f000,i)==1
   m.a.mem_write(CTX,struct.pack('<I',root));m.a.mem_write(CTX+8,struct.pack('<I',26))
   assert m.run(0x897c00,0x7002)==i
   assert m.state()[0]==initial[f'A:\\GFXLUT\\LUT{i+1:02}.BIN']
   assert m.u(0x827000)==0xa55a3cc3 and m.u(0x82f024)==0xa55a3cc3
  for a in (0x17edb1c,0x17f5b1c,0x17fdb1c,0x1805b1c):assert m.rd(a,32768)==BASE[a:a+32768]
 r.append(dict(case=kind,screen_library_visible=expect,root_library_hidden=True))
print(r);Path('relocate/arm-scan.json').write_text(json.dumps(r,indent=2))
