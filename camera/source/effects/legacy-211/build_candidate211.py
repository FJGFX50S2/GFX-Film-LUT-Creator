# GFX Film LUT Creator: project-authored research source; personal noncommercial use. No firmware or photo assets. Historical stage, not a deployable camera build.
from pathlib import Path
import sys,json,struct,zlib
sys.path[:0]=['flash-r23/src/fitter','flash-r23/deps'];import core,lz4codec
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_ARM
from unicorn.arm_const import UC_ARM_REG_PC
from patch211 import candidate
S=Path('flash-r23/stock-app.bin').read_bytes();r=Path('leak-all211');env={};exec(Path('date210/Profiles/compact_profiles.py').read_text(),env)
profiles=env['PROFILES'];out=r/'candidate-profiles';out.mkdir(exist_ok=True)
rows=[]
for key,p in profiles.items():
 A=core._read_archive((Path('release-input/check-install/versions/2.0.10/templates')/p['name']).read_bytes(),expected_hash=p['sha'],profile=p)
 old=bytearray(S)
 for a,n,pos in A.records:old[a:a+n]=A.delta[pos:pos+n]
 N=candidate(old);diff=[i for i in (0x893fe0,0x88d8e8) if N[i:i+4]!=old[i:i+4]]
 assert len(diff)==2
 # ensure two patched instructions already covered by existing records, preserve records verbatim.
 raw=bytearray(A.delta)
 for a in diff:
  ra,n,pos=next(row for row in A.records if row[0]<=a and a+4<=row[0]+row[1]);raw[pos+a-ra:pos+a-ra+4]=N[a:a+4]
 payload=lz4codec.fixed_size(bytes(raw),core.PAYLOAD_LEN)
 assert lz4codec.decode(payload,len(raw))==lz4codec.independent_decode(payload,len(raw))==raw
 nb=bytearray(A.files[1]);nb[core.PAYLOAD_OFFSET:core.PAYLOAD_OFFSET+len(payload)]=payload
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.mem_map(0,0x4240000);u.mem_write(0,S);u.mem_map(0x5000000,0x40000);u.mem_write(0x5000000,bytes(nb));u.mem_map(0x6400000,0x50000)
 u.emu_start(0x5000704,0x5000898,count=9000000)
 assert u.reg_read(UC_ARM_REG_PC)==0x5000898 and bytes(u.mem_read(0,len(S)))==N
 ni=bytearray(A.files[0]);struct.pack_into('<II',ni,core.CHECK_OFFSET,len(nb),zlib.crc32(nb))
 z=core._zip((bytes(ni),bytes(nb),A.files[2]));(out/p['name']).write_bytes(z)
 newp=dict(p,sha=core.sha(z),delta_sha=core.sha(raw),app_sha=core.sha(N),crc=f'{zlib.crc32(nb):08X}',loader='PASS')
 core._read_archive(z,expected_hash=newp['sha'],profile=newp);profiles[key]=newp
 rows.append(dict(template=p['name'],delta_bytes=len(raw),remaining=304988-len(raw),loader='PASS',exactly_two_words=True));print(rows[-1],flush=True)
(out/'compact_profiles.py').write_text('PROFILES='+repr(profiles)+'\nWINDOW_SHA='+repr(env['WINDOW_SHA'])+'\n')
(r/'candidate-build-results.json').write_text(json.dumps(rows,indent=2))
