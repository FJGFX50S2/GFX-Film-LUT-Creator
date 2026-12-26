# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import json,re,struct
r=Path(__file__).resolve().parent
expect={'off':(8256,6192),'L32':(8256,5504),'L169':(8256,4640),'L11':(6192,6192),'L65':(8256,3048),'L54':(7744,6192),'L76':(7232,6192),'S43':(4000,3000),'S32':(4000,2664),'S169':(4000,2248),'S11':(2992,2992),'S65':(4000,1480),'S54':(3744,3000),'S76':(3504,3000)}
rows=[]
for key,(W,H) in expect.items():
 p=r/('exact-'+key);t=p/'trace.json'
 if not t.exists() or not t.stat().st_size:continue
 s=(p/'stderr.log').read_text()
 logs=re.findall(r'LAB JPEG src=([0-9a-f]+) fmt=(\d+) size=(\d+)x(\d+) pitch_px=(\d+)',s)
 if not logs:continue
 d=json.load(open(t)); ws={w['pc']:w for w in d['watch_pcs']}
 if 0x22fe300 not in ws or 0x88ef40 not in ws:continue
 head=list(struct.unpack('<8I',bytes(ws[0x22fe300]['argument_bus_memory'][2])))
 q=ws[0x88ef40]['arguments'];a=int(logs[-1][0],16);pitch=int(logs[-1][4])*2
 assert (int(logs[-1][2]),int(logs[-1][3]))==(W,H),(key,logs[-1],W,H)
 assert (q[2],q[3])==(W*2,H),q
 assert head[2]==a and head[-1]==pitch==q[1] and head[-2]==pitch*H,(key,head,logs[-1])
 # The full original multi-format buffer region must contain the active JPEG rows and all
 # cache lines actually touched; never compute end as active_pointer+pitch*height.
 first=a&~63;last=(a+(H-1)*pitch+W*2+63)&~63
 limit=0x20000000+16576*6192
 assert 0x20000000<=first<last<=limit,(key,hex(first),hex(last),hex(limit))
 row=dict(mode=key,dimensions=[W,H],descriptor=head,actual_jpeg_src=a,pitch_bytes=pitch,allocation_bytes=head[6],first_cache_line=first,last_cache_line_exclusive=last,within_full_source_buffer=True,decoder_failure=d['state'].get('failure'),native_stubs=d['discovery_callee_stubs'])
 if 0x88ef80 in ws:
  w=ws[0x88ef80];row['descriptor_tail']=list(struct.unpack('<8I',bytes(w['argument_bus_memory'][1])));row['shot_8c0']=w['argument_bus_memory'][2];row['shot_e70']=w['argument_bus_memory'][3]
 if 0x88efc0 in ws:row['shot_900_41c0_3330']=ws[0x88efc0]['argument_bus_memory'][1:]
 rows.append(row)
 print(key,'active',hex(a),'pitch',pitch,'end',hex(last),'PASS')
(r/'geometry-review.json').write_text(json.dumps(rows,indent=2));print(len(rows),'of',len(expect))
