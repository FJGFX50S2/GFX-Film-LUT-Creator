# 独立黑柔模块 (GPL-2.0-only)

原始曲线参考：joker08267/gfx100s-digital-crop-af，GPL-2.0-only，固定提交 [39172cc2b6347314db80227abbc56c921c0f908b](https://github.com/joker08267/gfx100s-digital-crop-af/tree/39172cc2b6347314db80227abbc56c921c0f908b)，`src/soft_glow/clarity_softglow.c` 的 CURVE_BLACK_MIST_Q6。项目在独立 GFX50S II ARM 桥接实现上做 V2 曲线与新版 60% taper 调整。对应源码（汇编、历史权重参数、确定性构建器）和 GPLv2 全文 `COPYING` 同目录；**本目录不受项目其他个人非商业限制约束**。256 个数值为原厂 Clarity 硬件链控制权重，不是照片胶片 LUT 或原始标定文件。

```sh
python -m pip install keystone-engine==0.9.2
python camera/source/effects/blackmist/build_body.py
```

这条命令仅验证，不写文件。如需本地模块用 `--output ./new-local-body.bin`，不允许覆盖。实际重编译 140B ARM + 256B 曲线 = 396B，SHA256 `bfca25476caaad18a4dc32f596a9790add3baa8fcdba1251fa7096370333f61c`；已与稳定版FFBOOT相应区间全部396B逐字节核对一致。最终权重的SHA为 `910f8573e09a442a24291116dce37140a022026a2260c79c5c983dedad897fe3`。

仅在 -4 清晰度时进入，保留其余档位的原厂路径，复用原厂硬件，不是 HDF、独立全图扫描或相机底包。此构建器不读取/写入机身、SD卡或原厂RAM；要嵌入，仍须在合法本地 V2.12 恢复图中核对原始 ABI、原调用指令、空闲区域和所有回归。请勿将此模块单独作为相机文件使用。
