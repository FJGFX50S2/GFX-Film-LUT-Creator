"""A12U (2026-12-26): exact local final-stage fixup and binary validation.

Project-authored record parser, LT-switch retirement, and blackmist taper,
adapted from our original fix_lt.py and soften_mist.py. Uses only Python's
standard library and a locally supplied, legally obtained matching earlier pair.
No firmware download, proprietary input, image assets, LUT, stock RAM, loader
source or prebuilt boot files are included. No direct camera/SD I/O.

Copyright: GFX Film LUT Creator / FJGFX50S2.
Personal, non-commercial use under independent software terms in README.md.
Commercial use, paid resale or paid repackaging require written permission.
This is not a GPL grant; third-party code and rights remain separate.
No warranty; see the repository disclaimer.

Scope: only Fujifilm GFX 50S II V2.12, unchanged raw A12U frame.
This is NOT a full bootloader builder from an original DAT.
"""
import argparse
import hashlib
import struct
import zlib
from pathlib import Path

FFINIT_SIZE = 43112
FFBOOT_SIZE = 294912
DELTA_BEGIN = 0xE000
DELTA_SIZE = 237072
RECORD_COUNT = 1318
RAM_END = 0x423C000

# Provenance: exact project artifacts, not binary payloads.
TRIAL = (
    "4b4e7a2781f094303c5dd2850950e5c364e4cd8c298be4aca396c25a9ad4707a",
    "1fed505d498ff8771067fef873293e92921ea35266ab8ee5c4f590ed1a4562f9",
)
FIXED = (
    "d33332b6738b266e958f4f3e25b4177e797fc5bd8ef89bc8c52ed8e0f145b8a7",
    "56e07da753abc98e3c7a2b7a2709c9fccb154226aaa2521a3394aad04a230c42",
)
FINAL = (
    "52e78e98eb6ad602a6fd78a84a40be2bb7901dc7cd43ec1eee79bc1f65027161",
    "fd7f3e9038ef3efb1dc22fc834bc937bc10905073e649211c43370df45faeff0",
)

def need(condition, message):
    if not condition:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def u32(*values):
    return struct.pack("<" + "I"*len(values), *values)

def branch(address, target):
    off = target - address - 8
    need(off % 4 == 0 and -(1 << 25) <= off < (1 << 25), "invalid ARM branch")
    return u32(0xEA000000 | ((off//4) & 0xFFFFFF))

def parse_records(boot):
    need(len(boot) == FFBOOT_SIZE, "wrong FFBOOT length")
    need(struct.unpack_from("<5I", boot, 0xC00)
         == (0x05001000, 0xD000, 0x0500E000, DELTA_SIZE, DELTA_SIZE),
         "wrong raw delta header")
    need(struct.unpack_from("<I",boot,0x7D4)[0] == DELTA_SIZE, "wrong gate length")
    start, end = DELTA_BEGIN, DELTA_BEGIN + DELTA_SIZE
    pos, previous, rows = start, 0, []
    while pos+8 <= end:
        address, size = struct.unpack_from("<II", boot, pos)
        pos += 8
        if size == 0:
            need(address == 0 and pos == end, "invalid end marker")
            need(len(rows) == RECORD_COUNT, "unexpected record count")
            need(not any(boot[end:]), "nonzero final padding")
            return rows
        padded = (size+3)&~3
        need(address >= 0x20000 and address >= previous
             and address + size <= RAM_END, "invalid or overlapping RAM record")
        need(pos + padded <= end, "truncated record")
        need(not any(boot[pos+size:pos+padded]), "nonzero record padding")
        rows.append((address, bytearray(boot[pos:pos+size])))
        previous = address + size
        pos += padded
    raise ValueError("missing end marker")

def validate_pair(init, boot, allowed=(FINAL,)):
    need(len(init) == FFINIT_SIZE and len(boot) == FFBOOT_SIZE, "wrong pair lengths")
    digest = (sha(init), sha(boot))
    need(digest in allowed, "pair does not match an exact accepted input/output SHA256")
    need(struct.unpack_from("<II",init,0x4784)
         == (len(boot), zlib.crc32(boot)), "FFINIT length/CRC binding mismatch")
    parse_records(boot)
    return digest

def byte_at(rows, address):
    for start, data in rows:
        if start <= address < start+len(data):
            return data, address-start
    return None

def read(rows, address, size):
    out = bytearray()
    for i in range(size):
        hit = byte_at(rows,address+i)
        # Some known private table spans omit zero values in sparse records.
        out.append(hit[0][hit[1]] if hit is not None else 0)
    return bytes(out)

def write(rows, address, expected, value):
    need(len(expected) == len(value) and read(rows,address,len(expected)) == expected,
         f"unexpected prior bytes at {address:#x}")
    for i,(old,new) in enumerate(zip(expected,value)):
        if old != new:
            hit = byte_at(rows,address+i)
            need(hit is not None and hit[0][hit[1]] == old,
                 f"changed byte not present in original sparse record {address+i:#x}")
            hit[0][hit[1]] = new

def pack_pair(init, boot, rows):
    delta = b"".join(u32(a,len(d))+d+bytes((-len(d))%4) for a,d in rows)+bytes(8)
    need(len(delta) == DELTA_SIZE, "raw record layout changed")
    out_boot = boot[:DELTA_BEGIN] + delta + boot[DELTA_BEGIN+DELTA_SIZE:]
    out_init = bytearray(init)
    struct.pack_into("<I",out_init,0x4788,zlib.crc32(out_boot))
    need(len(out_boot)==len(boot) and out_init[:0x4788]==init[:0x4788]
         and out_init[0x478C:]==init[0x478C:], "startup bytes unexpectedly changed")
    return bytes(out_init), bytes(out_boot)

def fixed_from_trial(init, boot):
    validate_pair(init,boot,(TRIAL,))
    rows = parse_records(boot)
    # Retire temporary LT switch row, move silver grain up, retain a sentinel.
    write(rows,0x89AA60,u32(0x7005,0x899500,0x7007,0x89B000,0x7FFFFFFE,0),
          u32(0x7007,0x89B000,0x7FFFFFFE,0,0,0))
    oldrow = u32(0x35F,0x6EE,0x6EE,*([0]*9))
    silver = u32(0x35F,0x6EF,0x6EF,*([0]*9))
    sentinel = u32(*([0xFFFFFFFF]*12))
    write(rows,0x89AD40,oldrow+silver+sentinel,silver+sentinel+bytes(48))
    # Original fix_lt.py used Keystone for these ARM instructions.
    # Here they are generated as instruction words or branch offsets.
    write(rows,0x89BBBC,u32(0xE355000D),u32(0xE355000C))
    write(rows,0x89BC28,u32(0xE355000D),u32(0xE355000C))
    write(rows,0x899C3C,u32(0xE355000C),branch(0x899C3C,0x89A8E0))
    write(rows,0x899CA8,u32(0xE355000C),branch(0x899CA8,0x89A990))
    # Prevent stale old switch commit from overriding always-on LT.
    write(rows,0x8996B0,u32(0xE5840000),u32(0xE320F000))
    need(read(rows,0x8993F0,4)==u32(1),"LT cold-init flag not enabled")
    output = pack_pair(init,boot,rows)
    validate_pair(*output,(FIXED,))
    return output

def taper(y):
    # Exact project-authored blackmist curve adjustment in soften_mist.py:
    # lower/mid tones = 50% original gain, maximum luma = 60%.
    t=max(0.,min(1.,(y-64)/96))
    return .5+.1*t*t*(3-2*t)

def final_from_fixed(init, boot):
    validate_pair(init,boot,(FIXED,))
    rows = parse_records(boot)
    address = 0x894EF0
    old = read(rows,address,256)
    need(sha(old)=="ae3979ee8e1903e19e362bb59a0ad38e728ce2c1663b0bb25b4109f85dae5998",
         "wrong earlier blackmist curve")
    need(all(byte_at(rows,address+i) is not None for i in range(256)), "missing curve bytes")
    new=bytes(round(v*taper(i)) for i,v in enumerate(old))
    need(new[0]==0 and max(new)==115 and all(x<=y for x,y in zip(new,new[1:]))
         and all(n<=o for o,n in zip(old,new)), "invalid new blackmist curve")
    write(rows,address,old,new)
    output = pack_pair(init,boot,rows)
    validate_pair(*output)
    return output

def rebuild(init, boot):
    digest = validate_pair(init,boot,(TRIAL,FIXED))
    if digest == TRIAL:
        init, boot = fixed_from_trial(init,boot)
    return final_from_fixed(init,boot)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation",choices=("rebuild","verify"))
    parser.add_argument("--input",type=Path,required=True,help="local directory with FFINIT.BIN / FFBOOT.BIN")
    parser.add_argument("--output",type=Path,help="a new local output directory, NOT the camera or SD card")
    args = parser.parse_args()
    init=(args.input/"FFINIT.BIN").read_bytes()
    boot=(args.input/"FFBOOT.BIN").read_bytes()
    if args.operation=="verify":
        if args.output is not None: parser.error("verify does not write output")
        validate_pair(init,boot)
        print("PASS: exact final pair, binding CRC and 1318 raw records")
    else:
        if args.output is None: parser.error("rebuild requires --output with a new local directory")
        result=rebuild(init,boot)
        # All checks precede any output. Never overwrite a prior directory.
        args.output.mkdir(parents=False,exist_ok=False)
        (args.output/"FFINIT.BIN").write_bytes(result[0])
        (args.output/"FFBOOT.BIN").write_bytes(result[1])
        validate_pair((args.output/"FFINIT.BIN").read_bytes(),
                      (args.output/"FFBOOT.BIN").read_bytes())
        print("PASS: built exact final pair in new local directory; no LUT or SD I/O")
    print("Expected final FFINIT SHA256:", FINAL[0])
    print("Expected final FFBOOT SHA256:", FINAL[1])

if __name__=="__main__":
    main()
