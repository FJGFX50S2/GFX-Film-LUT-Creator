"""GFX Film LUT Creator — GFXLUT v2 index format excerpt.

Extracted from the project’s self-authored new_framework.py (version 2.0.18).
The functions and their behavior are retained; imports are reduced to the
Python standard library. This module contains no camera or SD-card I/O.

Copyright: GFX Film LUT Creator / FJGFX50S2.
Personal, non-commercial use under the independent software terms in README.md.
Commercial use, paid resale or paid repackaging require written permission.
This excerpt is not a GPL grant or permission to distribute third-party works.
No warranty; see the repository disclaimer. The project documentation has
its own separate CC BY-NC-SA 4.0 license.

Index decoding does not check corresponding LUT files: a caller must verify
each actual table, its size, CRC, and all expected filenames before deployment.
"""
import struct
import zlib

TABLE_SIZE=32768

def need(ok,message):
    if not ok:raise ValueError(message)

def validate_name(name):
    need(isinstance(name,str) and 1<=len(name)<=10 and name==name.strip() and all(0x20<=ord(c)<=0x7e for c in name),'机内显示名必须为1—10个ASCII字符，首尾不能有空格，不自动截断')
    return name

def validate_table(b):
    need(isinstance(b,bytes) and len(b)==TABLE_SIZE,'原生色表必须正好32768字节')
    need(all(max(r,g,b)<=4095 and a==0 for r,g,b,a in struct.iter_unpack('<4H',b)),'必须为12-bit小端RGB0，每节点第四半字为零')
    return b

def build_index(entries):
    entries=tuple(entries);need(1<=len(entries)<=24,'色彩库必须有1—24项')
    names=set();body=bytearray()
    for name,b in entries:
        validate_name(name);validate_table(b)
        need(name.casefold() not in names,'机内显示名称重复：'+name)
        names.add(name.casefold())
        body+=name.encode('utf-16le').ljust(22,b'\0')+struct.pack('<HII',0,zlib.crc32(b),len(b))
    return struct.pack('<II8sIIII',len(entries),2,b'GFXLUT2\0',zlib.crc32(body),32,32+len(body),0)+body

def decode_index(data):
    need(len(data)>=32,'索引头截断')
    count,ver,magic,crc,recsz,total,flags=struct.unpack_from('<II8sIIII',data)
    need(1<=count<=24 and ver==2 and magic==b'GFXLUT2\0' and recsz==32 and total==len(data)==32+32*count and flags==0 and crc==zlib.crc32(data[32:]),'GFXLUT v2索引头或CRC异常')
    rows=[];names=set()
    for i in range(count):
        off=32+i*32;raw=data[off:off+22]
        words=struct.unpack('<11H',raw)
        need(0 in words,'名称缺少终止符')
        stop=words.index(0)
        need(not any(words[stop:]),'名称填充异常')
        name=validate_name(raw[:2*stop].decode('utf-16le'))
        need(name.casefold() not in names,'名称重复：'+name);names.add(name.casefold())
        reserved,c,n=struct.unpack_from('<HII',data,off+22)
        need(reserved==0 and n==TABLE_SIZE,'色表规格异常')
        rows.append((name,c,n))
    return rows
