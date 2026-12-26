"""Create a local GFXLUT directory from caller-provided native 16³/12-bit BINs.

Copyright GFX Film LUT Creator / FJGFX50S2. Same personal non-commercial
terms and disclaimer as gfxlut_v2.py. No boot or firmware files are generated.
Never direct output to an SD card; review the generated local files first.
"""
import argparse
import struct
import zlib
from pathlib import Path
from gfxlut_v2 import build_index, decode_index, validate_table


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entry", action="append", nargs=2, metavar=("DISPLAY_NAME","NATIVE_BIN"),
                        help="one or more pairs, in desired menu order")
    parser.add_argument("--identity-demo", action="store_true",
                        help="optional locally generated synthetic identity table, not a film simulation")
    parser.add_argument("--output", type=Path, required=True, help="new local directory named GFXLUT")
    args=parser.parse_args()
    if args.output.name != "GFXLUT": parser.error("output directory must be named GFXLUT")
    if args.identity_demo and args.entry: parser.error("choose demo or caller-provided entries")
    if args.identity_demo:
        data=b"".join(struct.pack("<4H",round(r*4095/15),round(g*4095/15),round(b*4095/15),0)
                      for b in range(16) for g in range(16) for r in range(16))
        entries=[("IDENTITY",data)]
    else:
        if not args.entry: parser.error("provide at least one --entry")
        entries=[]
        if not 1 <= len(args.entry) <= 24: parser.error("provide 1–24 entries")
        for name,filename in args.entry:
            p=Path(filename)
            if p.suffix.lower()!=".bin" or p.stat().st_size!=32768:
                raise ValueError(f"not an exact 32KiB native BIN: {p}")
            entries.append((name,validate_table(p.read_bytes())))
    index=build_index(entries)
    rows=decode_index(index)
    # Fully validate before creating any output, and never overwrite prior output.
    for (name,data),(expected,crc,length) in zip(entries,rows):
        if (name,zlib.crc32(data),len(data))!=(expected,crc,length):
            raise ValueError("index/table mismatch")
    args.output.mkdir(parents=False,exist_ok=False)
    (args.output/"INDEX.BIN").write_bytes(index)
    for i,(_,data) in enumerate(entries,1):
        (args.output/f"LUT{i:02}.BIN").write_bytes(data)
    decoded=decode_index((args.output/"INDEX.BIN").read_bytes())
    expected_files={"INDEX.BIN",*(f"LUT{i:02}.BIN" for i in range(1,len(entries)+1))}
    if set(p.name for p in args.output.iterdir())!=expected_files:
        raise ValueError("unexpected output files")
    for i,(name,crc,length) in enumerate(decoded,1):
        data=validate_table((args.output/f"LUT{i:02}.BIN").read_bytes())
        if (zlib.crc32(data),len(data))!=(crc,length) or entries[i-1]!=(name,data):
            raise ValueError("read-back mismatch")
    print(f"PASS: {len(entries)} verified local entries; no boot files, no card I/O")

if __name__=="__main__":
    main()
