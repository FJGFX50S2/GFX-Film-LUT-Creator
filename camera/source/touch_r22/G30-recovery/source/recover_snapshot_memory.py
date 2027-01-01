"""Read only the existing snapshot memory blob; skip other CBOR payloads without materializing them."""
import mmap,struct
def parsehead(m,i):
 b=m[i];typ=b>>5;n=b&31;i+=1
 if n<24:return typ,n,i
 if n in (24,25,26,27):
  sz=1<<(n-24);return typ,int.from_bytes(m[i:i+sz],'big'),i+sz
 raise ValueError((i,typ,n))
def skip(m,i):
 t,n,j=parsehead(m,i)
 if t in (0,1,7):return j
 if t in (2,3):return j+n
 if t in (4,5):
  for _ in range(n*(2 if t==5 else 1)):j=skip(m,j)
  return j
 if t==6:return skip(m,j)
 raise ValueError((t,n))
def fields(m,i):
 t,n,j=parsehead(m,i);assert t==5
 for _ in range(n):
  tt,l,k=parsehead(m,j);assert tt==3
  name=m[k:k+l].decode();value=k+l;j=skip(m,value);yield name,value
def mem(f):
 fh=open(f,'rb');m=mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ);top=dict(fields(m,0));assert 'root' in top and 'blobs' in top
 root=dict(fields(m,top['root']));t,n,j=parsehead(m,root['children']);assert t==4 and n>=1
 board=dict(fields(m,j));t,n,j=parsehead(m,board['children']);assert t==4
 for _ in range(n):
  node=dict(fields(m,j));tt,l,k=parsehead(m,node['kind'])
  if m[k:k+l]==b'board-memory-v1':
   t,n,k=parsehead(m,node['blobs']);assert t==4 and n>=1
   t,index,k=parsehead(m,k);assert t==0;break
  j=skip(m,j)
 else: raise ValueError('board memory node absent')
 t,n,j=parsehead(m,top['blobs']);assert t==4 and index<n
 for _ in range(index):j=skip(m,j)
 b=dict(fields(m,j));t,n,off=parsehead(m,b['data']);assert t==2
 page_n=struct.unpack_from('<Q',m,off+16)[0];assert 32+page_n*4104<=n,(page_n,n)
 pages={struct.unpack_from('<Q',m,off+32+i*4104)[0]:off+40+i*4104 for i in range(page_n)}
 def rd(a,n):
  out=bytearray()
  while n:
   k=min(n,4096-(a&4095));pos=pages.get(a>>12);out+=bytes(k) if pos is None else m[pos+(a&4095):pos+(a&4095)+k];n-=k;a+=k
  return bytes(out)
 return rd
if __name__=='__main__':
 import sys,time
 start=time.monotonic();rd=mem(sys.argv[1]);print('decode',time.monotonic()-start,'context',list(map(hex,struct.unpack('<8I',rd(0x1b03dc4,32)))),'active',rd(0x1b04974,1).hex(),'shadow',rd(0x89caf0,20).hex())
