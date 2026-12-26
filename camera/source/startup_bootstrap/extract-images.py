from pathlib import Path
import hashlib,sys,struct,zipfile
sys.path.insert(0,str(Path('sim/mac-emulator').resolve()))
import images
stock=Path('stock/GXUP0005.DAT')
root=Path('original-plan').resolve();root.mkdir(exist_ok=True)
images.prepare(stock,None,Path('sim/fujimod'),root)
ram=bytearray(0x423c000)
import json
for x in json.loads((root/'plan.json').read_bytes())['images']:
 a=x['address'];b=(root/x['file']).read_bytes();ram[a:a+len(b)]=b
# handoff is operational state, retained in app mirror only for this test.
Path('stock-app.bin').write_bytes(ram)
z=Path('Source/templates/R23-original.zip')
assert hashlib.sha256(z.read_bytes()).hexdigest()=='cc7dc8d13b5ce8aa595e994d3461afb90dbc6b92d3e5eacf9790ce2cdc463392'
print("original R23 zip",hashlib.sha256(z.read_bytes()).hexdigest())
with zipfile.ZipFile(z) as arc:
 boot=arc.read('FFBOOT.BIN')
first,n,delta,size,length=struct.unpack_from('<5I',boot,0xc00)
print(hex(first),hex(n),hex(delta),hex(size),length)
raw=images.lz4(boot[0x825c:0x825c+size],length)
rows=[];p=0
while raw[p:]!=bytes(8):
 a,n=struct.unpack_from('<II',raw,p);p+=8;d=raw[p:p+n];rows.append((a,n,p));ram[a:a+n]=d;p=(p+n+3)&~3
Path('r23-delta.bin').write_bytes(raw)
Path('r23-rows.json').write_text(json.dumps(rows))
Path('r23-app.bin').write_bytes(ram)
print(len(rows),len(ram),hashlib.sha256(ram).hexdigest())
