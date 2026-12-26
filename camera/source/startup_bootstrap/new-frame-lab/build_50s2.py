from pathlib import Path
import hashlib,json,struct,zipfile,sys,zlib
r=Path(__file__).resolve().parents[1];lab=Path(__file__).parent
sys.path.insert(0,str(r/'new-frame-upstream/src'))
from gfx_sd.loader import SdLoader
from gfx_sd.packing import PackedImage
import lz4.block
root=r/'new-frame-upstream';cfg=json.loads((lab/'config-50s2.json').read_text())
dat=(r/'stock/GXUP0005.DAT').read_bytes();assert hashlib.sha256(dat).hexdigest()=='550b683473d6d6d54b18bd7c8c94aaa022bc6dda99c451ad790e1c211a104c29'
raw=dat.translate(bytes(range(255,-1,-1)))
z=r/'Source/templates/R23-original.zip';assert hashlib.sha256(z.read_bytes()).hexdigest()=='cc7dc8d13b5ce8aa595e994d3461afb90dbc6b92d3e5eacf9790ce2cdc463392'
with zipfile.ZipFile(z) as arc: oldinit=arc.read('FFINIT.BIN');oldboot=arc.read('FFBOOT.BIN')
oldlow=lz4.block.decompress(oldboot[0x1000:0x1000+0x725a],uncompressed_size=0xd000)
stock=bytearray((r/'stock-app.bin').read_bytes())
stock[:0x40000]=raw[0x20274:0x60274]
for dst,src,n in [(0xe20400,0x160274,0x24c00),(0xf20400,0x1e0274,0x24c00)]: stock[dst:dst+n]=raw[src:src+n]
delta=[i for i in range(0,len(oldlow),4) if oldlow[i:i+4]!=stock[i:i+4]]
assert delta==[0x598,0x610,0x658,0x10a0]
# Exclude R23's patch applicator branch; retain only the three preloaded-mode comparisons.
for a in delta[1:]:stock[a:a+4]=oldlow[a:a+4]
struct.pack_into('<I',stock,0xe20008,1)
r23=(r/'r23-app.bin').read_bytes()
ra=bytearray(stock)
# Previous independently verified RA-only core; no FC, LT, 800T, effects.
for at,n in [(0x1805b1c,32768),(0x1f24040,0xfc0)]+[(x,4) for x in (0x218fdf0,0x2191164,0x2191594,0x2196bc0,0x219713c,0x21a2a54,0x232ab8c,0x2310038)]:ra[at:at+n]=r23[at:at+n]
for at,where in [(0x2195834,0x1f24244),(0x232bf60,0x1f24fd8)]:struct.pack_into('<I',ra,at,0xea000000|(((where-at-8)//4)&0xffffff))
# Use the known RA-only availability and list probes; intentionally leave the icon/title unmapped for boot-only experiment.
for at,ref in [(0x1429648,0x859000),(0x1429750,0x859114),(0x142984c,0x859228),(0x1429948,0x85933c)]:
 at+=60;ref+=60
 assert struct.unpack_from('<I',stock,at)[0]==4 and stock[at+4:at+12]==bytes(8)
 assert struct.unpack_from('<I',r23,ref)[0]==2
 ra[at:at+12]=r23[ref:ref+12]
for at in (0x14e25e8,0x14e27e8):ra[at:at+12]=r23[at:at+12]
for row in json.loads((r/'ra-list.json').read_text()):
 at=int(row['site'],16);src=int(row['source'],16);dst=int(row['target'],16)
 rows=[]
 for i in range(32):
  x,y=struct.unpack_from('<II',stock,src+i*8);rows.append((x,y))
  if x==0x7ffffffe:break
 assert rows[-1][0]==0x7ffffffe
 rows.insert(10,(row['entry'],0));blob=b''.join(struct.pack('<II',*x) for x in rows)
 assert not any(stock[dst:dst+len(blob)])
 ra[dst:dst+len(blob)]=blob;struct.pack_into('<I',ra,at,dst)
out=[]
for name,img in [('stock',stock),('ra',ra)]:
 init=SdLoader(root,cfg).build(raw,img)
 # DDR code and relocated register table exact against the known-working 50S II R23 FFINIT.
 assert init[:0x1aa0]==oldinit[:0x1aa0]
 assert init[0x4fa4:0xa844]==oldinit[0x4fa4:0xa844]
 struct.pack_into("<I",init,0x478c,0x5000000) # R23 already uses this exact real-camera temporary payload region
 init,packed,stage=PackedImage(root).pack(init,img)
 assert struct.unpack_from('<I',init,0x478c)[0]==0x5000000
 files=[]
 for fn,data in [(f'{name}-expected.bin',img),(f'{name}-packed.bin',packed),(f'{name}-init-lab.bin',init)]:
  (lab/fn).write_bytes(data);files.append(dict(name=fn,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
 (lab/f'stage-{name}.json').write_text(json.dumps(stage,indent=2))
 out.append(dict(profile=name,files=files,stage=stage,ddr_code_and_data_exact_r23=True))
(lab/'build-results.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
