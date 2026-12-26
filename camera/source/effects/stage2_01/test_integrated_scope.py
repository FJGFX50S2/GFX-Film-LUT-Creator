# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import numpy as np,hashlib,json
r=Path(__file__).parent
a=(r/'stage3-app.bin').read_bytes();b=(r/'stream-candidate-app.bin').read_bytes()
allowed=[(0x892094,0x8920d8),(0x892400,0x89264c),(0x892800,0x89280c),(0x892840,0x8928ac),(0x22fe300,0x22fe304),(0x892900,0x892970),(0x892c00,0x893125)]
x=np.flatnonzero(np.frombuffer(a,dtype='u1')!=np.frombuffer(b,dtype='u1'))
covered=np.zeros(len(x),dtype=bool)
for start,end in allowed:covered|=(x>=start)&(x<end)
assert covered.all(),[hex(int(i)) for i in x[~covered][:30]]
for start,end in [(0x893a00,0x894080),(0x894800,0x894840),(0x891000,0x891bb8),(0x895000,0x895008),(0x1f7f7e4,0x1f7f7e8),(0x2183220,0x2183224),(0x851000,0x859000),(0x894e64,0x894ff4)]:
 assert a[start:end]==b[start:end],hex(start)
report={'base_sha256':hashlib.sha256(a).hexdigest(),'integrated_sha256':hashlib.sha256(b).hexdigest(),'changed_bytes':len(x),'only_capture_regions':True,'native_menu_completion_preserved':True,'color_table_and_blackmist_unchanged':True,'scope':[list(map(hex,v)) for v in allowed]}
(r/'integrated-scope.json').write_text(json.dumps(report,indent=2));print(report)
