# GFX 50S II 2026-12-26 A12U 默认底包｜AI 构建任务

> 供 Codex 等编程工具恢复、独立实现和验证。只适用于 FUJIFILM GFX 50S II 原厂 V2.12。原创文档按 CC BY-NC-SA 4.0；源码及第三方各自授权，见 [README](../README.md) 和 [source/README.md](source/README.md)。

## 相机端前置条件：核对权限并自行准备原厂 DAT

**本项目不提供原厂 DAT。** 只有确认本次研究以及向第三方提供文件具备合法权利依据时，才请机主自行进入[富士官网 GFX 50S II 固件页面](https://www.fujifilm-x.com/global/support/download/firmware/cameras/gfx50s-ii/)，按适用许可获取指定原厂 V2.12 `GXUP0005.DAT`，阅读下载条款并保存本地后，把允许提供的路径或合法本地文件及授权操作范围交给 Codex；另提供合法匹配的旧 R23 RC1 构建资料。不能让 Codex 从本仓库下载不存在的 OEM 文件，也不能用其他机型/固件替换。完整哈希见第1节；权限或哈希未核对则停止相机端任务。

**原厂权利和 AI 执行前置条件（2026-12-26 核对）**：本项目研究资料仅用于适用法律及相关条款允许的技术学习和验证。富士官方 [GFX50S II 固件许可协议](https://www.fujifilm-x.com/global/support/download/firmware/cameras/gfx50s-ii/) 第1条保留固件版权等专有权利，第3条对自行或委托第三方逆向、反编译、反汇编设有限制。合法下载不等于获准开展上述操作；机主的交付指示、拥有相机、可访问文件或公开哈希也不构成该权限。只有确认具备适用许可、权利人授权或依法可适用的其他权利依据时，才把合法的本地文件及所允许的操作范围交给 Codex；否则停止涉及原厂或受限第三方输入的工作，可继续无原厂数据的桌面工具、独立格式与合成测试。禁止设法绕过许可、访问控制或版本／完整性检查，不从非授权来源寻找、复制或重新分发受限代码、固件和素材。不得上传 DAT、原厂提取资源、混合 BIN、私有 LUT、标定或密钥到公开仓库；不得自动写 SD 卡、相机持久存储或刷机。具体法律适用需根据所在地、实际行为与权利依据判断，本项目不作法律合规保证。

本项目不获 FUJIFILM 官方授权或背书，机型与风格名称仅作兼容性说明。完整[免责声明与安全使用](../README.md#免责声明与安全使用)同样适用于本任务。

## 2026-12-29：新增本地生成与封装入口

已新增 [本地生成、封装及逐阶段缺项检查](LOCAL_BUILD.md)、`build_local.py`、`check_stage_inputs.py`。使用合法 V2.12 DAT 和精确历史前置配对，实际运行前置 ARM 恢复、目标生成、1318 条记录封装及新配对 ARM 复验，产出与最终稳定版逐字节一致。**仍不是只凭原厂 DAT 的全链构建**；缺失历史阶段资源必须按清单核对，不提供受限文件或私有 BIN。详见[验证摘要](local-build-verification.json)。

## 0. 交付目标、已验证范围与不能承诺的部分

需要在隔离的本地工程中实现相机端 SD 双启动、独立 GFXLUT v2 色彩库及以下默认功能；只有通过静态校验、受控 ARM、原生模拟、机主独立真机确认，才能把构建物称为该机型的可用候选。

最新稳定基线为原 A12U 未压缩差分 + LT 默认开启 + 银盐颗粒 + 旧黑柔的约60%增益 + 120边框、日期、红色随机漏光。HDF、启动解压/FNV优化均未采用；不得把 100S 或其他机型地址套用到 50S II。所有新增拍后软件特效默认关闭，黑柔仅由清晰度 -4 触发；-2 恢复原厂。LT 入口本身固定开启，不等同于启动时强制选中 LT 进行拍摄。

本仓库不提供 EXE、可直接上机的混合 BIN、原厂 DAT、原厂/应用完整 RAM、个人 LUT、私有标定、旧特效二进制或签名密钥。公开了历史自研构建源码摘录和实际验收过的最终局部重建工具；**仅凭公开仓库加原厂 DAT 尚不能保证完整恢复当前字节一致的底包。** 下述输入缺口必须补齐，或独立实现后重新验收。不要凭空生成缺失的原厂数据、绕过版本/哈希检查或把未验收的新构建直接上机。没有全部本地合法输入时明确报 NO-GO。

## 1. 本地输入和出处核查

1. 在完成最前面的权限检查后，用户按富士官网下载条款自行取得原厂 V2.12 `GXUP0005.DAT`，50,197,040 B，SHA256 `550b683473d6d6d54b18bd7c8c94aaa022bc6dda99c451ad790e1c211a104c29`，来源为[富士官网](https://www.fujifilm-x.com/global/support/download/firmware/cameras/gfx50s-ii/)。
2. 仅在具备适用许可及所需组件的合法使用/分析权限时，取得或自行重建匹配旧 R23 RC1；来源 [GrauArchive/GFX50SII-800T](https://github.com/GrauArchive/GFX50SII-800T)；参考历史原版ZIP 274078 B，SHA256 `cc7dc8d13b5ce8aa595e994d3461afb90dbc6b92d3e5eacf9790ce2cdc463392`，其 FFINIT SHA256 `065879ba0e6a04d76d4c41367d4e00f9a772808361ca4c5d17905ffbea602000`。旧 R23 只作本地构建输入，不作为新底包，也不把旧 FFMOD.CFG 放入新部署目录。
3. R23 的 SD 加载器历史参考是 [FujiMod 固定提交](https://github.com/justjake/fujimod/tree/ceeedba2bed2489fcaef7bc3927ed3ede88869a0) 和 [GFX100S 固定提交](https://github.com/xlxsui/gfx100s-firmware/tree/a9fa3772e30668c536f64504c5a808e003097703) 的结构；不移植 100S 机身地址。可按[上游 NOTICE](https://github.com/GrauArchive/GFX50SII-800T/blob/main/NOTICE.md)核实许可、对应源码、署名及再分发权利。
4. 建议 Python 3.10+、NumPy、Keystone、Capstone、PyELFTools、Unicorn 2.1.4、GNU ARM assembler/linker（或核实兼容的同码工具）、合法模拟器，以及相关模块输入。历史 R23 解析需要 LZ4，新 A12U 差分本身不压缩。不要使用 `python -O`。所有输入必须在隔离本地目录，工具只操作本地副本。

旧 R23 及当前双文件包含原厂初始化代码、参数表和继承加载器；不能视为全项目独立创作。原厂页面的许可限制逆向、反编译、反汇编，获得固件文件不等同于获得重新分发权；[上游 NOTICE](https://github.com/GrauArchive/GFX50SII-800T/blob/main/NOTICE.md)未提有厂商再分发授权证明。本次不上传组成后的双文件或继承代码。项目自研片段不替代任何依法应提供的完整对应源码。

## 2. 原厂恢复、未压缩差分及封装

已补充 [A01/A02 历史启动构建链](source/startup_bootstrap/README.md)：使用机主合法本地 DAT、精确历史 R23 原始包、固定上游 loader/packing 与 FujiMod catalog，实际重新运行全部六个 A01 输出与 A02 双文件，SHA-256 均与历史输出一致。A02 工作 RAM SHA256 `d0dd50c36262bda1da5dba5fe10f61191d8fb2b95e77bb1dc696fc890f9d34bd`，直接作为 A03–A06 公开构建链的校验输入。历史 A01/A02 文件不是当前最终 A12U（其底包后来切换到 A11 未压缩差分）；不得直接将旧阶段部署上机。DAT 本身不能产生历史 R23 额外依赖。

详见原 [BUILD_PROMPT.md 第8A节](../BUILD_PROMPT.md#8a-底包独立构建流程给-codex-的第二阶段工程任务)；这里把可公开的真实源码入口与最新校验值对齐。

1. 核对官方 DAT，逐字节解码 XOR 0xff，再从 0x274 开始作为受控模拟的原厂存储。在合法旧 R23 的低地址stage中，原厂内部读取/校验/解码先恢复原厂所需数据；不能只在宿主上伪造已覆盖的目标镜像。受控 ARM 在同一实例运行真实 SD 入口、读取原厂内容、恢复差分，核对正常化 base 为 69,451,776 B，SHA256 `693ec9576a2f5dd7579699d32606d3b9e309c09e9cae553d07329df2afa5042d`。不得公开原厂镜像。
2. 独立实现下述菜单、色表、特效模块；每阶段记录写入区域、目标原厂值、并发/生命周期、缓存清理和回退机制。所有写入均应由确定的白名单覆盖。原始低 0x20000 目标与原厂基线一致。
3. [source/a11/build_records.py](source/a11/build_records.py) 是 A11 真实差分序列化参考（当时目标名 restored-ra.bin，不是最终目标）。按已验证旧覆盖区域和新变化区间合并、排序、不重叠；记录为 little endian 的 U32 地址、U32 长度、数据、补0至4B对齐；唯一(0,0)结束。最后的 sparse input 若从零建立可能与历史并入记录的布局不同，不保证字节一致。同一合法 base 重新应用全部记录，必须逐字节等于本次目标。
4. [source/a11/raw_stage.S](source/a11/raw_stage.S)、[link.ld](source/a11/link.ld) 是自研入口/gate。按实际记录生成 conf.inc（最新参考 `PAYLOAD_START=0x0500e000`，`PAYLOAD_LEN=237072`，`TARGET_END=0x0423c000`）。使用 ARM 工具编译，在隔离工作目录验证 ELF 区间入口及目标码：
   
   ```sh
   arm-none-eabi-as -mcpu=cortex-a9 -o raw_stage.o raw_stage.S
   arm-none-eabi-ld -T link.ld -o raw_stage.elf raw_stage.o
   ```

5. [source/a11/build_boot.py](source/a11/build_boot.py) 参考封装：本地合法 R23 header + 自研入口/gate + R23低地址 0xd000 字节经验证的 stage + raw delta；header 0xc00 五个 U32 为 0x05001000、0xd000、0x0500e000、raw_len、raw_len；gate 0x7d4 字面量匹配同一长度，尾部补0到4096 B倍数。FFINIT只更新 0x4784 的 FFBOOT 长度与0x4788处 CRC32，其余字节保留匹配原加载器。注意 CRC/FNV不是数字签名/安全授权。
6. 输出 FFINIT.BIN 和 FFBOOT.BIN；不生成 FFMOD.CFG 或任何真实色表。先核对目标最终 RAM SHA、配对长度/CRC、记录不越界等门控，再验收应用菜单和实际拍摄。历史相机内部读取/物理初始化不是全由模拟器建模。

## 3. 模块开发顺序与真实源码／缺口

以 [source/README.md](source/README.md) 的实际源码路径为准。新增的[效果依赖实际源码](source/effects/README.md) 包括独立边框日期、历史几何守卫及 A12S2 路由、单独 GPL 黑柔构建器和早期独立漏光原型。黑柔396B模块已重新编译并验证与稳定版对应范围逐字节相同；宿主边框日期21组、独立历史漏光240组通过护栏检查，不等于完整相机验证。下表为历史实施顺序。源码中的相对文件名按原阶段保留，执行前把**合法**本地输入放到独立工作目录中；不要将历史脚本放在同一个目录同时运行。输入缺失必须独立实现并重新测试，而不是用随机或空白数据绕过断言。

| 阶段 | 独立模块与真实源码 | 数据边界及校验 |
|---|---|---|
| A03–A06 原生菜单 | [source/menu_bootstrap/build_menu_a06.py](source/menu_bootstrap/build_menu_a06.py) | 提供原生ID、漏光父子菜单、返回焦点和缓存历史构建链；使用合法本地 A02 RAM 运行，实际四个阶段 SHA-256 全部与历史一致。A03 不再依赖旧特效镜像，菜单描述符由源码自建。先按 [startup_bootstrap](source/startup_bootstrap/README.md) 用合法 DAT/R23 与固定上游资料重建 A02；本次路径已实际桌面重跑。 |
| A07 独立色彩库 | `source/a07/build_a07_core.py`、`build_a07_sd.py`、`boot_scan_build_alt_stage.py`；保留编号文件路径与原厂事务流程 | 需要合法原厂、R23、按上列已验证链重建 A06 RAM，以及用户自己合法取得的资源映射/图标/文本元数据，旧测试 seed LUT 不分发；原历史 seed SHA256 d942ebcda1bf352bf2bd339069ccad3a9674d47ba0e941dfc358738c65841ffd。使用自己生成的 identity seed 会改变目标，属于独立候选，不再声称匹配旧最终 hash。 |
| A08 边框 | `source/a08/build_a08.py` | 已补充项目原始边框/日期 C、字体掩模、链接布局及早期 Stage2 构建源码，见 `source/effects/border/` 和 `stage2_*`。旧 no-effects 和阶段镜像仍由合法本地重建；支持已验收 L4:3 JPEG、横竖自适应、黑色120风格，不修改RAW。 |
| A09 日期、黑柔、红色漏光 | `source/a09/build_date_bm.py`、`build_a09.py` | 历史 A08 目标 RAM SHA 20d870855b6fc621c5d66ef8beb6c1b0294661a719646df3ab97b736fed3e7f1；已补充项目原始日期/边框和旧管线守卫源码、GPL-2.0-only 黑柔模块独立构建器（396B已精确复核）。现行红色漏光在上游 Xp3 EROS 成果上适配，第三方衍生引擎、响应表/ELF受其他机型原项目授权限制，不分发、不要求 Codex 下载或重建受限实现；已补充独立历史 GFX 漏光原型和替代方向，需重新完成稳定效果验证。日期使用拍摄日期和正确方向；黑柔仅清晰度-4；漏光只有红色、柔边及受保护区域。 |
| A11 固定未压缩启动 | `source/a11/` | 使用合法 R23 头部/原厂恢复链，独立差分 gate；禁止将压缩启动实验混入。|
| A12 菜单/缓存 | `source/a12/menu_root.py` | 历史菜单位置参考；补充 `source/effects/a12*` 的回退、弹窗焦点、A12S2真实调用路径源脚本。漏光缓存区域和实际JPEG写出仍须验收。 |
| A12U 用户设置 | `source/a12u/user_settings.py`、`pack.py` | 接续独立恢复的 A12S2 与旧一级菜单 helper；旧 A12S2 RAM SHA 22063ad8239d72a9461398ae9cd7cdd5777544d133f72091d68145770f6fda43，目标 A12U RAM SHA 3034be74c04a579a6fa2676c041a30e1de7032e8ab27b237d33119927c4828a5。 |
| IQ 快捷与 FN | `source/shortcuts/build_iq.py`、`fix_fn.py`、`build_exit.py`，各 `pack_*.py` | IQ 先生成历史带开关版本；再按实际 FN 描述符 0x150ED04、原厂事件路径修正 FN，区分普通胶片模拟，确认与取消、父菜单退出不互相污染。历史 IQ RAM b01f2726be9d5145f3091bce1c00c21436ae9aef3cfb928d78eb1bb8f9fb8cf0；FN 修复 RAM 5fd554181bd33c0efa9d1f5bedd5ee62186fd6a10171fe13a4a70f2e6c95ef1c；FN 退出 RAM e3d725ce695ecb965546e657d556237e5459565400897f86ca895785224e195f。 |
| 银盐颗粒 | `source/grain/build_grain_menu.py`、`link_native_grain.py`、`pack_trial.py` | 借鉴 Xp3 EROS 银盐颗粒效果研究并适配50S II，复用原厂颗粒参数管线，菜单关/细柔/电影/粗粒/重度，独立状态，默认关。公开的 fit-parameters.json 仅为本项目对相关研究进行本机适配、重新拟合所得四档终端参数（small、large、knots、coefficients），不含原厂表、原始样片或目标/实测校准数据。按 link_native_grain.py 期望的本地 ../grain-reuse/native-fit-results.json 路径复制后运行；底包参数128B与公开参数编组实测完全一致。Q7空间系数使用源码明确写出的历史小/大参数；独立新算法需要重新验证。 |
| 最终 LT 固定开启、黑柔60% | [rebuild_a12u.py](rebuild_a12u.py) | 移除旧 LT 开关、保护普通菜单与状态、将既有黑柔响应从中调50%平滑增至最高亮区60%。基于指定前一配对实际逐字节重建成功，见第4节。|

面向新实现时，[BUILD_PROMPT 第8A节](../BUILD_PROMPT.md#8a-底包独立构建流程给-codex-的第二阶段工程任务) 给出历史资源布局和受控写入/回退要求；本次源码中另外提供了项目实际注入逻辑。**没有合法 A02、历史效果资源、A12S2阶段输入等资源时，这条从DAT和R23到整套历史A12U的链尚不闭合。** 如果你要的是功能等效的新底包，可从公开规格独立生成 identity seed、独立实现光学曲线及参数、编译自己的资源和模块，再重复静态/ARM/原生/真机四级验收；不能以历史目标哈希替代真实新构建结果。这个独立方案尚未验证到直接上机。

## 4. 实际已验证的精确局部构建器

合法具备对应历史 **A12U 银盐颗粒 + LT 默认开试机版** 或 **A12U 银盐颗粒 + LT 固定开启版（旧黑柔）** 时，可以用公开的自研最终阶段程序精确构建最新稳定双文件，无需任何私有 LUT 文件作为新增输入。已有底包内部旧 seed 原样保留。本步骤从合法本地输入读取文件，不自动下载、碰相机或 SD。

| 配对 | FFINIT SHA256（43112 B） | FFBOOT SHA256（294912 B） |
|---|---|---|
| 默认开试机，移除开关前 | 4b4e7a2781f094303c5dd2850950e5c364e4cd8c298be4aca396c25a9ad4707a | 1fed505d498ff8771067fef873293e92921ea35266ab8ee5c4f590ed1a4562f9 |
| 固定开启、未降低黑柔前 | d33332b6738b266e958f4f3e25b4177e797fc5bd8ef89bc8c52ed8e0f145b8a7 | 56e07da753abc98e3c7a2b7a2709c9fccb154226aaa2521a3394aad04a230c42 |
| 最终稳定版 | 52e78e98eb6ad602a6fd78a84a40be2bb7901dc7cd43ec1eee79bc1f65027161 | fd7f3e9038ef3efb1dc22fc834bc937bc10905073e649211c43370df45faeff0 |

```sh
python camera/rebuild_a12u.py rebuild --input ./lawful-prior-pair --output ./a12u-final-local
python camera/rebuild_a12u.py verify --input ./a12u-final-local
```

以真实本地归档前一配对分别执行两个路径，产出均与最终归档逐字节一致；先移除开关所得中间配对同样与历史配对逐字节一致。拒绝错误配对、截断及被修改输入。最终原始差分 237072 B、1318记录；FFBOOT CRC32 02100145；应用 RAM 69,451,776 B SHA256 `2e06259740cfece0bd91fa4456c1e6112cdd1479014e81796fd4846f27c518ff`。这不证明新读者仅下载官方 DAT 就能获得上述合法前一配对。

如具备合法原厂 DAT 与已核对的最终配对，可独立复核原实际受控 ARM：

```sh
python -m pip install unicorn==2.1.4
python camera/audit_arm.py --pair ./a12u-final-local --dat ./GXUP0005.DAT --out ./private-verify
```

该审计仅在受控仿真中执行，输出中 preoverlay.bin 为原厂恢复内存，仅本地保留，不得分享。此前真实运行连续、碎片、回退路径恢复完整 RAM 一致；缺失、短读、损坏以及原厂数据异常拒绝，见 [既有结果摘要](verification-summary.json)。该公开脚本整理时没有重新运行 ARM 全套，只重跑了标准库精确局部重建；模拟器 ROM/SD接口及 0x100 至 hook 的实体硬件初始化没有完全建模。

## 5. 如何添加自己的 LUT（完全独立于底包）

- 桌面软件可按 [BUILD_PROMPT.md](../BUILD_PROMPT.md) 2.0.18 构建规格实现拟合、管理、导入导出，原校准资源仍需依法自备。普通Adobe RGB TIFF/CUBE必须按完整 XP4 模型拟合成机器色表；禁止简单改名成BIN。
- 已有自己合法的、精确原生色表（16³、12-bit、RGB0，小端、每表32KiB）时，不需要跑桌面软件，可用公开的独立索引工具：
  
  ```sh
  python examples/create_gfxlut.py --entry "MyLook1" ./my-first-native.bin --entry "MyLook2" ./my-second-native.bin --output ./GFXLUT
  ```
  
  输出 INDEX.BIN 与 LUT01.BIN、LUT02.BIN，顺序和机内短名、CRC逐项校验。机内显示名为1–10个可打印ASCII（无首尾空格、去重）、最多24款，不改变底包。
- 无合法配方时，仅可本地生成合成 identity 用于格式演示（不是真实胶片风格）：
  
  ```sh
  python examples/create_gfxlut.py --identity-demo --output ./GFXLUT
  ```
  
  这一局部演示已重跑黄金向量哈希，与已公开规格一致；它不是替换底包内私有 seed 并据此宣布真机兼容的方案。

首次部署仅在独立确认底包实际适用于该机后，备份并在备用卡手动部署已验收双文件及完整 GFXLUT 目录，日常只换完整色表目录；不把原始固件升级文件或旧 FFMOD.CFG 混入，不自动写卡、不执行固件刷写。内存启动设计也不保证故障时无损恢复或保修不受影响。IQ/Fn 胶片列表移动到 LT 项右键进入自定义库；仅在明确确认时提交，取消/左退保持原有表。缺失或坏索引须保留当前有效状态或隐藏库。

## 6. 最终验收

遵循 [BUILD_PROMPT 第10节](../BUILD_PROMPT.md#10-实现与验收清单) 的分级验证。静态、受控 ARM、原生应用模拟和真的物理机分别标记 PASS、FAIL、NOT RUN。机身与原厂 V2.12 不符立刻停止。校验和正确、能进入菜单、一次拍照成功都不等于所有真实拍摄安全。必须核对：
- 双文件 SHA/长度/CRC、完整RAM恢复、写入区间与所有异常拒绝；
- 真实24项排序、索引、错误CRC/坏表、取消/确认、IQ/Fn LT及其退出，非LT原厂不改、缓存处理，而非Python假菜单；
- 普通JPEG、支持画幅及质量、RAW+JPEG/纯RAW、特效组合、实际JPEG保存与RAF逐字节不变；银盐档位和黑柔对比，判断出现写卡异常时停止；
- 机主自备合法备用卡，备份照片、分级真机验收，记录启动与拍摄耗时；不自动写真实相机、SD或NVRAM，不发布未验收底包。

目前仅记录机主 2026-12-26 14:50 确认无 HDF、原 A12U 框架回归可用，并非此公开仓库从零构建的真机测试。合法必需输入未完全获得或任一级检查未通过时，不生成可上机候选。
