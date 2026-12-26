from pathlib import Path
import sys,struct,json,zlib,hashlib,zipfile,io
r=Path(__file__).resolve().parents[1]
up=r/'new-frame-upstream'
sys.path.insert(0,str(up/'src'))
from gfx_sd.loader import SdLoader
init=(r/'delivered/FFINIT.BIN').read_bytes();boot=(r/'delivered/FFBOOT.BIN').read_bytes()
stage=json.loads((r/'new-frame-lab/stage-ra.json').read_text())
cfg=json.loads((r/'new-frame-lab/config-50s2.json').read_text())
new=SdLoader(up,cfg).fast(bytearray(init),stage)
z=r/'Source/templates/R23-original.zip'
assert hashlib.sha256(z.read_bytes()).hexdigest()=='cc7dc8d13b5ce8aa595e994d3461afb90dbc6b92d3e5eacf9790ce2cdc463392'
with zipfile.ZipFile(z) as arc: old=arc.read('FFINIT.BIN')
assert len(new)==len(init)==len(old)
assert init[:0x1aa0]==new[:0x1aa0]==old[:0x1aa0]
assert init[0x4fa4:0xa844]==new[0x4fa4:0xa844]==old[0x4fa4:0xa844]
assert new[0x4780:0x4798]==init[0x4780:0x4798]
assert struct.unpack_from('<2I',new,0x4784)==(len(boot),zlib.crc32(boot))
layout=json.loads((up/'third_party/fujimod/sd-boot-v1-xp4-sd-card-fast-read.generated.json').read_text())
n=layout['size'];config=0x2000+layout['symbols']['sd_card_fast_read_config']
diff=[i for i in range(0x2000,0x2000+n) if new[i]!=old[i]]
ranges=[]
for i in diff:
 if ranges and ranges[-1][1]==i:ranges[-1][1]+=1
 else:ranges.append([i,i+1])
print('Fast compared with working R23: total code bytes',n,'diff bytes',len(diff),'ranges',[(hex(a),hex(b)) for a,b in ranges])
print('new config',[hex(x) for x in struct.unpack_from('<9I',new,config)])
print('old fast config',[hex(x) for x in struct.unpack_from('<9I',old,config)])
print('modified relative A01',[(hex(i),new[i:i+4].hex(),init[i:i+4].hex()) for i in range(0x4000,len(init)-3,4) if new[i:i+4]!=init[i:i+4]])
out=r/'fast-a02'
(out/'FFINIT.BIN').write_bytes(new);(out/'FFBOOT.BIN').write_bytes(boot);(out/'old-r23-init.bin').write_bytes(old)
(out/'build.json').write_text(json.dumps({'base':'A01真机通过','init_sha':hashlib.sha256(new).hexdigest(),'boot_sha':hashlib.sha256(boot).hexdigest(),'fast_r23_diff_ranges':ranges,'fast_program_size':n,'fast_config':list(struct.unpack_from('<9I',new,config))},indent=2))
