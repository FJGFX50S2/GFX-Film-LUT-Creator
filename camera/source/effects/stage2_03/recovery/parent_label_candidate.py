# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import hashlib,json,struct
r=Path(__file__).parent;a=(r/'integrated-app.bin').read_bytes()
assert hashlib.sha256(a).hexdigest()=='7d33c239e8f12c4bacbb06b74f462e6fed0fe8563fecac071eea407ed9471503'
b=bytearray(a)
for state,old,new in [(0,'关','关'),(1,'边框','边框开'),(2,'日期','日期开'),(3,'双开','双开')]:
 p=0x894840+16*state
 assert b[p:p+16]==(old+'\0').encode('utf-16le').ljust(16,b'\0')
 b[p:p+16]=(new+'\0').encode('utf-16le').ljust(16,b'\0')
d=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
assert set(d)=={0x894855,0x894865}
(r/'parent-label-app.bin').write_bytes(b)
(r/'parent-label-static.json').write_text(json.dumps({'base_sha256':hashlib.sha256(a).hexdigest(),'candidate_sha256':hashlib.sha256(b).hexdigest(),'only_changed_bytes':[hex(x) for x in d],'capacity_each_bytes':16,'label_bytes':8,'menu_and_capture_code_unchanged':True},indent=2))
print('Only two changed UTF16 bytes:',[hex(x) for x in d])
