"""Actual native ARM regression on the locally supplied legal input; not ISP simulation."""
import argparse
import json
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM
from unicorn.arm_const import *
from apply_lt import apply

C = 0x1a41c8c
I = 0x377ea79
SP = 0x4ff0000
END = 0x4fe0000

def probe(image):
    u = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    u.mem_map(0, 0x5000000)
    u.mem_write(0, image)
    def run(pc, end=END, reg=None):
        u.reg_write(UC_ARM_REG_CPSR, 0x600001d3)
        u.reg_write(UC_ARM_REG_SP, SP)
        u.reg_write(UC_ARM_REG_LR, END)
        for r, x in (reg or {}).items():
            u.reg_write(r, x)
        u.emu_start(pc, end, count=50000)
        if u.reg_read(UC_ARM_REG_PC) != end:
            raise AssertionError('Native ARM fragment did not reach its expected endpoint')
    rows = []
    for n in range(22):
        u.mem_write(C, bytes([1])*64)
        u.mem_write(C+9, bytes([5]))
        u.mem_write(C+0x20, bytes([11]))
        u.mem_write(0x18696b0, bytes(1))
        run(0x213b0ac, reg={UC_ARM_REG_R0:0x6a6, UC_ARM_REG_R1:n})
        q = bytes(u.mem_read(C,64))
        err = u.mem_read(0x18696b0,1)[0]
        u.mem_write(SP-0x28, bytes([255])*4)
        run(0x216b808,0x2167c98,{UC_ARM_REG_R11:SP})
        rev = int.from_bytes(u.mem_read(SP-0x28,4),'little')
        u.mem_write(I,bytes([255]))
        run(0x3f32050,0x3f320e8,{UC_ARM_REG_R4:C})
        mode = u.mem_read(I,1)[0]
        run(0x3f33354,0x3f33360,{UC_ARM_REG_R4:0x377d218})
        profile = u.reg_read(UC_ARM_REG_R0)
        assert profile+5 == I
        R,S,O = 0x4fa0000,0x4fb0000,0x4fc0000
        u.mem_write(R,bytes(0x1000))
        u.mem_write(S,bytes(0x400))
        u.mem_write(O,bytes(0x400))
        run(0x23287d8,0x23287e0,{UC_ARM_REG_R4:R,UC_ARM_REG_R5:profile})
        run(0x22b6fe4,0x22b6fec,{UC_ARM_REG_R5:R,UC_ARM_REG_R4:S})
        assert u.mem_read(S+8,1)[0] == mode
        run(0x21a3cb0,0x21a3cd0,{UC_ARM_REG_R4:O,UC_ARM_REG_R5:S,UC_ARM_REG_R11:SP})
        cfg = tuple(u.mem_read(O+i,1)[0] for i in (0x59,0x5a,0x4b,0x136))
        run(0x2195834,reg={UC_ARM_REG_R0:O})
        rows.append((q,err,rev,mode,profile,u.mem_read(R+0x8e0,1)[0],
                     u.mem_read(S+8,1)[0],cfg,u.reg_read(UC_ARM_REG_R0)))
    return rows

def main():
    if not __debug__:
        raise RuntimeError('Do not disable assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('baseline',type=Path)
    args=p.parse_args()
    baseline=args.baseline.read_bytes()
    candidate=apply(baseline)
    old,new=probe(baseline),probe(candidate)
    assert old[:21] == new[:21]
    conf,err,rev,mode,profile,recc,source,cfg,slot=new[21]
    assert (conf[9],conf[0x20],err,rev,mode,recc,source,cfg,slot)==(1,0,0,21,6,6,6,(1,15,0,0),5)
    print(json.dumps({'unchanged_enums':'0..20','LT':{'film':conf[9],
          'mono':conf[0x20],'error':err,'menu':rev,'profile_mode':mode,
          'selector_slot':slot},'scope':'native ARM fragments, controlled inputs, not actual ISP'},indent=2))

if __name__ == '__main__':
    main()
