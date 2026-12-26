# A01/A02 历史启动构建源码（本地输入）
仅限 GFX 50S II V2.12。以下是从合法本地原厂 DAT 和历史 R23 输入重建 A01/A02 的构建路径。桌面重新运行历史脚本后，与历史 A01 的全部六个输出和 A02 两文件 SHA-256 完全一致。未公开任何原厂文件、R23 ZIP、LUT、固件镜像或第三方编译产物。

## 需使用者自行取得的本地输入

以下只在确认具备适用法律、原厂与第三方许可要求的研究、分析及委托 AI 处理权限后执行。请先阅读[原厂权利及 AI 执行前置条件](../../BUILD_A12U.md)，权限不确定即停止相机端构建。
- 富士官网：<https://www.fujifilm-x.com/global/support/download/firmware/cameras/gfx50s-ii/>，V2.12 **GXUP0005.DAT**，50,197,040 bytes。阅读官网下载条款，确认有权处理及提供该文件后，将允许的本地文件及操作范围提供给 Codex，复制到本地项目 `stock/GXUP0005.DAT`。
- 合法取得或自行重建的历史 R23 原始 ZIP，放置 `Source/templates/R23-original.zip`，SHA-256 `cc7dc8d13b5ce8aa595e994d3461afb90dbc6b92d3e5eacf9790ce2cdc463392`。这是精确历史复现的额外依赖，并非官方 DAT 本身能提供；缺失时不得声称此路径已复现。
- 按 UPSTREAM.txt 的固定版本取得上游 `new-frame-upstream` 的 Python packing/loader 与相应本地构建资源（不能直接套用 GFX100S 的硬件地址）；以及固定 FujiMod 模拟器目录 `sim/fujimod`，其中 GFX50SII V2.12 的启动 catalog 必须满足 `sim/mac-emulator/pin.json` 中 SHA-256。上游代码/资源分开取得，遵守各自许可。
- Python 3、lz4。

## 构建（只写本地工作目录，不操作相机和 SD 卡）
```sh
python extract-images.py
python new-frame-lab/build_50s2.py
mkdir -p delivered
cp new-frame-lab/ra-init-lab.bin delivered/FFINIT.BIN
cp new-frame-lab/ra-packed.bin delivered/FFBOOT.BIN
python fast-a02/build_fast.py
```

核对：
- A01 RA RAM / A02 解包 RAM: d0dd50c36262bda1da5dba5fe10f61191d8fb2b95e77bb1dc696fc890f9d34bd
- A02 FFINIT.BIN: c25f9fa14e6b5fb9d12a216740fdac7dcb0824c8ec1108063817a36119502827
- A02 FFBOOT.BIN: 37790847233a6bf6b9c9bbac4b44b6203911e28ade69cc36aa6df1365d2cd2e1

A01 的 `new-frame-lab/ra-expected.bin` 即后续 A03–A06 需要的 A02 RAM 原始输入。该流程不是最终 A12U 全链复现；HDF 和实验性启动加速不属于当前稳定底包，不能混入。
