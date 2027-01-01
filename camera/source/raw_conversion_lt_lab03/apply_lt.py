"""GFX Film LUT Creator / FJGFX50S2: local LT-only playback adaptation.
Original project code; see repository README usage and third-party rights.
Only the exact legally supplied GFX50S II V2.12 LAB07-v2 RAM input is accepted.
No firmware/DAT download, boot packing, SD or camera writes.
"""
import argparse
import hashlib
import struct
from pathlib import Path
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM

BASE_SHA = 'e5760abef365ef336f40b1d8fcd37ee981a7492eea4bcd4febe98ea645b34703'
TARGET_SHA = 'd5f001ef715f2e6c4672a0b0339d1a4a7c5746f5c5e404f664acceafcb66c78f'
STUBS = {
    # Preserve caller's flags/registers; only the precise playback LT property
    # uses neutral index zero for the native, 19-row enum conversion.
    0x213b0c4: 'bl #0x88ec6c',
    0x88ec6c: 'push {r2,r3,ip,lr}; mrs ip,apsr; movw r3,#0x6a6; cmp r0,r3; cmpeq r1,#21; moveq r1,#0; msr APSR_nzcvq,ip; pop {r2,r3,ip,lr}; b #0x1023574',
    # Preserve the original default behavior for anything except LT21.
    0x213b48c: 'b #0x88ed00',
    0x88ed00: 'cmp r5,#21; movw r3,#0x1c8c; movt r3,#0x1a4; mov r2,#0; strb r2,[r3,#0x20]; moveq r2,#1; strb r2,[r3,#9]; b #0x213b4a0',
    # Reverse-map internal film1 only; the native monochrome cases precede it.
    0x216b86c: 'b #0x88ed80',
    0x88ed80: 'ldrsb r3,[r3,#9]; cmp r3,#1; moveq r3,#21; streq r3,[fp,#-0x28]; beq #0x2167c98; cmp r3,#0; b #0x216b874',
    # Native conversion profile mode6 is the existing custom XP4-slot route.
    0x88ee00: 'ldrsb r2,[r4,#9]; cmp r2,#1; moveq r2,#6; movne r2,#0; movw r3,#0xe218; movt r3,#0x377; ldr pc,[pc,#-4]',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def apply(base):
    if sha(base) != BASE_SHA:
        raise ValueError('Wrong or unavailable exact authorized local LAB07-v2 baseline')
    ks = Ks(KS_ARCH_ARM, KS_MODE_ARM)
    patches = {a: bytes(ks.asm(s, a)[0]) for a, s in STUBS.items()}
    patches[0x88ee1c] = struct.pack('<I', 0x3f320e4)
    patches[0x3f320dc] = struct.pack('<II', 0xe51ff004, 0x88ee00)
    target = bytearray(base)
    spans = []
    for a, v in sorted(patches.items()):
        end = a + len(v)
        if end > len(base) or (spans and spans[-1][1] > a):
            raise ValueError('Invalid or overlapping patch span')
        if 0x88ec00 <= a <= 0x88ef00 and any(base[a:end]):
            raise ValueError('Non-empty local code area')
        target[a:end] = v
        spans.append((a, end))
    if sha(target) != TARGET_SHA:
        raise ValueError('Unexpected assembled target; check source or assembler version')
    return bytes(target)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline', type=Path, help='Legally supplied private RAM image, not a DAT')
    p.add_argument('output', type=Path, help='New private host-side RAM file; not camera/SD')
    args = p.parse_args()
    if args.baseline.resolve() == args.output.resolve():
        p.error('Output must not overwrite the input')
    target = apply(args.baseline.read_bytes())
    with args.output.open('xb') as dst:
        dst.write(target)
    print('Local RAM candidate SHA256:', sha(target))

if __name__ == '__main__':
    main()
