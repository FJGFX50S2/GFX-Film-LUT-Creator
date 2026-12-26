# SPDX-License-Identifier: GPL-2.0-only
"""Build the exact 396-byte BlackMist module locally; not a camera package."""
import argparse
import hashlib
import json
from pathlib import Path
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
HERE=Path(__file__).resolve().parent
def sha(x):
    return hashlib.sha256(x).hexdigest()
def build():
    curve=bytes(json.loads((HERE/'curve.json').read_text()))
    if sha(curve)!='ae3979ee8e1903e19e362bb59a0ad38e728ce2c1663b0bb25b4109f85dae5998':
        raise ValueError('Wrong historical V2 clarity weight')
    def scale(y):
        t=max(0.,min(1.,(y-64)/96))
        return .5+.1*t*t*(3-2*t)
    softened=bytes(round(v*scale(y)) for y,v in enumerate(curve))
    ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
    asm=(HERE/'trampoline.S').read_text().split('*/',1)[1]
    code=bytes(ks.asm(asm,0x894e64)[0])
    body=code+softened
    if len(code)!=140 or len(body)!=396 or sha(body)!='bfca25476caaad18a4dc32f596a9790add3baa8fcdba1251fa7096370333f61c':
        raise ValueError('Compiler or weight drift')
    return body
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,help='Optional new local file, never a camera or SD path')
    args=ap.parse_args();b=build()
    print(f'PASS: {len(b)} bytes; SHA256 {sha(b)}')
    if args.output is not None:
        with args.output.open('xb') as f:f.write(b)
