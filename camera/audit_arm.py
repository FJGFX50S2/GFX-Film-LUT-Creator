# Project-authored controlled ARM audit, adapted to the exact final pair only. See source/README.md.
from pathlib import Path
from unicorn import *
from unicorn import arm_const as a
import struct,zlib,hashlib,json,time
import argparse
from rebuild_a12u import parse_records, validate_pair, FIXED, FINAL, sha as sha256
def profile_for_pair(init,boot):
 digest=validate_pair(init,boot,(FIXED,FINAL))
 if digest==FIXED:
  return {"name":"A12U fixed LT, before blackmist taper", "ram":"7d109ccc6141daf14903681de1e67c0cd4d8d9f2a79a814a03b48f8d6bc11729"}
 return {"name":"A12U stable 2026-12-26", "ram":"2e06259740cfece0bd91fa4456c1e6112cdd1479014e81796fd4846f27c518ff"}
if not __debug__: raise RuntimeError("Do not disable assertions")
parser=argparse.ArgumentParser(description="Read-only same ARM boot verification; no physical camera or SD writes")
parser.add_argument("--pair",type=Path,required=True)
parser.add_argument("--dat",type=Path,required=True)
parser.add_argument("--out",type=Path,required=True)
parser.add_argument("--modes",nargs="+",default=["contiguous","fragmented","fallback","missing","short","corrupt","bad_stock"])
parser.add_argument("--save-restored",action="store_true",help="Save PRIVATE restored RAM for local packing; never distribute this output")
args=parser.parse_args()
root=args.pair
args.out.mkdir(parents=True,exist_ok=False)
stock_dat=args.dat.read_bytes()
assert sha256(stock_dat)=="550b683473d6d6d54b18bd7c8c94aaa022bc6dda99c451ad790e1c211a104c29","Wrong stock firmware"

f=(root/'FFINIT.BIN').read_bytes();payload=(root/'FFBOOT.BIN').read_bytes()
expected=payload
profile=profile_for_pair(f,payload)
records=parse_records(payload)
print("Profile",profile["name"],len(records),flush=True)
cfg=struct.unpack_from('<9I',f,0x4780)
base,size,crc,workspace,mount,open_,fast_read,close,data=cfg
assert (size,crc)==(len(payload),zlib.crc32(payload))
rom=0xfff025e4;HC=0xfffc4000;stat=0xfff133cc
def run(mode):
 u=Uc(UC_ARCH_ARM,UC_MODE_ARM);u.ctl_set_cpu_model(a.UC_CPU_ARM_CORTEX_A9)
 u.mem_map(0,0x7000000);u.mem_map(0xfff00000,0x40000);u.mem_map(HC,0x1000)
 u.mem_write(0xfff10000,f);u.reg_write(a.UC_ARM_REG_SP,0xfff2d000)
 def reg(n):return u.reg_read(getattr(a,'UC_ARM_REG_'+n))
 def ret(v):u.reg_write(a.UC_ARM_REG_R0,v);u.reg_write(a.UC_ARM_REG_PC,reg('LR'))
 def poke(at,v):u.mem_write(at,struct.pack('<I',v))
 def word(at):return struct.unpack('<I',u.mem_read(at,4))[0]
 # Mock only ROM mount/open/read/close and block controller. Actual ARM filesystem/extent parser,
 # DMA setup, running CRC, packed-header copy/zero and vector restoration execute unchanged.
 fat_sector=24;heap=2048;cluster_shift=7;spc=1<<cluster_shift
 clusters=(len(payload)+512*spc-1)//(512*spc)
 chain=[2+i if mode!='fragmented' else 2+2*i for i in range(clusters)]
 cmap={c:i for i,c in enumerate(chain)}
 fat=bytearray(16*512)
 for i,c in enumerate(chain):struct.pack_into('<I',fat,c*4,chain[i+1] if i+1<clusters else 0xffffffff)
 vbr=bytearray(512);vbr[3:11]=b'EXFAT   ';vbr[0x6c]=9;vbr[0x6d]=cluster_shift
 struct.pack_into('<III',vbr,0x50,fat_sector,16,heap);struct.pack_into('<I',vbr,0x5c,4096);vbr[0x1fe:]=b'\x55\xaa'
 def sector(lba):
  if lba==0:return bytes(vbr)
  if fat_sector<=lba<fat_sector+len(fat)//512:return bytes(fat[(lba-fat_sector)*512:(lba-fat_sector+1)*512])
  if lba>=heap:
   c=2+(lba-heap)//spc;idx=cmap.get(c)
   if idx is not None:
    pos=idx*spc*512+((lba-heap)%spc)*512
    b=payload[pos:pos+512].ljust(512,b'\0')
    if mode=='corrupt' and pos==0x20000:b=bytes([b[0]^1])+b[1:]
    return b
  raise AssertionError('unexpected LBA '+str(lba))
 trace=[];commands=[];rom_calls=[];pos=0;irq=0
 def hook(uc,addr,size,user):
  nonlocal pos
  if addr==mount:trace.append('mount');ret(0)
  elif addr==open_:
   trace.append('open')
   if mode=='missing':ret(1);return
   poke(reg('R0')+0x10,len(payload)-(512 if mode=='short' else 0));poke(reg('R0')+0x14,0);ret(0)
  elif addr==rom:
   dst=reg('R1');n=reg('R2');rom_calls.append((pos,n))
   b=payload[pos:pos+n]
   if mode=='corrupt' and pos<=0x20000<pos+n:
    b=bytearray(b);b[0x20000-pos]^=1;b=bytes(b)
   u.mem_write(dst,b);poke(reg('R3'),len(b));pos+=len(b)
   # A deliberately unaligned controller sector exercises the stock ROM continuation.
   poke(HC+8,0 if mode=='fallback' else heap+7)
   ret(0)
  elif addr==close:trace.append('close');ret(0)
  elif addr==0xfff14000:trace.append('error:'+hex(reg('R0')));u.emu_stop()
 for addr in (mount,open_,rom,close,0xfff14000):u.hook_add(UC_HOOK_CODE,hook,begin=addr,end=addr)
 def wr(uc,access,addr,size,value,ud):
  nonlocal irq
  if addr==HC+0x30:irq &= ~value
  elif addr==HC+0xc and size==4:
   lba=word(HC+8);blocks=word(HC+4)>>16;dest=word(HC)
   assert blocks>0 and blocks<=1024
   assert dest+blocks*512<0x7000000
   commands.append((lba,blocks,dest,value))
   u.mem_write(dest,b''.join(sector(lba+i) for i in range(blocks)));irq=2
 def rd(uc,access,addr,size,value,ud):
  if addr==HC+0x30:poke(addr,irq)
 u.hook_add(UC_HOOK_MEM_WRITE,wr,begin=HC,end=HC+0xff)
 u.hook_add(UC_HOOK_MEM_READ,rd,begin=HC,end=HC+0xff)
 t=time.monotonic();u.emu_start(0xfff13358,0x5000000,count=800000000)
 pc=reg('PC');res={'case':mode,'trace':trace,'pc':hex(pc),'seconds':round(time.monotonic()-t,3),'ROM_reads':rom_calls,'controller_commands':len(commands),'controller_sectors':sum(x[1] for x in commands),'status_words':[word(stat+i) for i in range(0,32,4)]}
 if pc==0x5000000:
  actual=bytes(u.mem_read(0x5000000,len(expected)));res['byte_exact']=actual==expected;res['sha256']=hashlib.sha256(actual).hexdigest();assert actual==expected
  # Continue on the actual same ARM machine from SD read, not a host-injected payload.
  stock_flash=stock_dat.translate(bytes(range(255,-1,-1)))[0x274:]
  freads=[];end=0x47f0000
  def internal_read(uc,ad,sz,ud):
   dst,src,n,flag=[reg(x) for x in ('R0','R1','R2','R3')]
   assert src>=0xf0000000 and src+n<=0xf0000000+len(stock_flash) and 0<n<=0x20000 and flag==0
   data=stock_flash[src-0xf0000000:src-0xf0000000+n]
   if mode=='bad_stock' and not freads:data=bytes([data[0]^1])+data[1:]
   u.mem_write(dst,data);freads.append((dst,src,n));ret(0)
  def rejected(uc,ad,sz,ud):trace.append('inner_error:'+hex(ad));uc.emu_stop()
  u.hook_add(UC_HOOK_CODE,internal_read,begin=0x7430,end=0x7430)
  for a2 in (0x5000144,0x5000900,0x5000904):u.hook_add(UC_HOOK_CODE,rejected,begin=a2,end=a2)
  t1=time.monotonic();u.emu_start(0x5000000,0x100,count=100000000);assert reg('PC')==0x100
  first_s=time.monotonic()-t1
  # The camera-specific hardware bringup from 0x100 to the observed 0x598 hook is not
  # executed by this model. Resume original hook with a controlled valid boot stack.
  u.reg_write(a.UC_ARM_REG_CPSR,0x13);u.reg_write(a.UC_ARM_REG_SP,0x47ff000);u.reg_write(a.UC_ARM_REG_LR,end)
  pre=[]
  def capture(uc,ad,sz,ud):pre.append(bytes(u.mem_read(0,0x423c000)))
  u.hook_add(UC_HOOK_CODE,capture,begin=0x5000704,end=0x5000704)
  t2=time.monotonic();u.emu_start(0x1f000,end,count=1800000000)
  if mode=='bad_stock':
   assert trace[-1]=='inner_error:0x5000900' and not pre,(trace,len(pre))
   res.update(stock_corruption_rejected_before_delta=True)
   print(res,flush=True);return res
  assert reg('PC')==end and len(pre)==1,trace
  normalized=bytearray(pre[0])
  normalized[0x598:0x59c]=struct.pack('<I',0xe30b3394)
  normalized[0x1f000:0x1f008]=bytes(8)
  base_hash=sha256(normalized)
  assert base_hash=='693ec9576a2f5dd7579699d32606d3b9e309c09e9cae553d07329df2afa5042d',base_hash
  for addr,chunk in records:normalized[addr:addr+len(chunk)]=chunk

  restored=bytes(u.mem_read(0,0x423c000));assert sha256(restored)==profile['ram'] and restored==normalized
  res.update(full_RAM_byte_exact=True,full_RAM_sha256=hashlib.sha256(restored).hexdigest(),first_stage_seconds=first_s,internal_load_seconds=time.monotonic()-t2,internal_reads=len(freads),internal_bytes=sum(r[2] for r in freads),scope='actual same ARM SD+raw stage, controlled controller/ROM read; hardware bringup 0x100 to hook explicitly not modeled')
  res.update(stock_return_sha256=base_hash,independent_python_overlay_matches_ARM=True)
  if mode=='contiguous':
   (args.out/'preoverlay.bin').write_bytes(pre[0])
   if args.save_restored: (args.out/'restored.bin').write_bytes(restored)

 else:
  assert mode in ('corrupt','short','missing') and any(x.startswith('error:') for x in trace),res
 print(res,flush=True);return res

res=[run(m) for m in args.modes]
(args.out/'arm-results.json').write_text(json.dumps(res,indent=2))

