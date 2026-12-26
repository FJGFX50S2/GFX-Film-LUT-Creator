# Project-authored independent synthetic test; personal noncommercial use.
"""Run the old project-owned kernels on a synthetic host buffer, not camera hardware."""
import ctypes as C
from pathlib import Path
import subprocess
import tempfile
import numpy as np
ROOT=Path(__file__).resolve().parent
U=C.c_uint
P=C.POINTER(U)
def main():
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        for src,name in [(ROOT/'border/stream_draw.c','border'),(ROOT/'independent-leak/source/leak.c','leak')]:
            subprocess.run(['gcc','-O2','-shared','-fPIC',str(src),'-o',str(d/(name+'.so'))],check=True)
        border=C.CDLL(str(d/'border.so')).stream
        border.argtypes=[P,U,C.c_char_p,U];border.restype=U
        base=np.full((6192,4144),0x80804040,dtype='u4');base[:,4128:]=0x5aa5a55a
        arr=np.full((6194,4144),0x5aa5a55a,dtype='u4')
        for ori in range(5):
            for flags in range(4):
                arr[1:-1]=base
                n=border(arr[1:].ctypes.data_as(P),flags,b'2024:02:29 23:59:59',ori)
                assert np.all(arr[:1]==0x5aa5a55a) and np.all(arr[-1:]==0x5aa5a55a) and np.all(arr[:,4128:]==0x5aa5a55a)
                assert bool(n)==bool(flags) and np.any(arr[1:-1]!=base)==bool(flags)
        arr[1:-1]=base
        assert border(arr[1:].ctypes.data_as(P),2,b'2023:02:29 00:00:00',0)==0 and np.array_equal(arr[1:-1],base)
        print('PASS: border/date host synthetic guards, 21 cases')
        leak=C.CDLL(str(d/'leak.so')).leak_for_photo
        leak.argtypes=[P]+[U]*8;leak.restype=U
        count=active=0
        for w,h in [(320,200),(512,512),(1024,768),(2048,864)]:
            stride=w//2+8
            a=np.full((h+2,stride),0x80804040,dtype='u4');a[:,w//2:]=0x5aa5a55a;a[0]=a[-1]=0x5aa5a55a
            for seed in range(1,31):
                for mode in (0,2):
                    t=a.copy();n=leak(t[1:].ctypes.data_as(P),w,h,stride,mode,1,seed,0,0)
                    assert np.all(t[0]==0x5aa5a55a) and np.all(t[-1]==0x5aa5a55a) and np.all(t[:,w//2:]==0x5aa5a55a)
                    if mode==0:assert n==0 and np.array_equal(t,a)
                    else:active+=bool(n)
                    count+=1
        print(f'PASS: independent historic leak host synthetic guards, {count} cases; active {active}')
if __name__=='__main__':
    main()
