# A12U 本地生成、封装及逐阶段缺项检查

2026-12-29 · 只适用 GFX 50S II 官方 V2.12。先阅读 [BUILD_A12U.md](BUILD_A12U.md) 和 [项目权限、风险与使用授权](../README.md)。本次发布的是自研源码与验证摘要，不是固件下载，不包含原厂 DAT、R23 二进制、完整 RAM、旧底包、实际色表、第三方受限引擎或签名。请从富士官方渠道自行依法取得 GXUP0005.DAT；合法取得文件不自动等于获准进行逆向或重新分发。请确认适用的权利与许可。

## 路线 A：已有合法历史前置配对，精确完成最后一段生成和封装

新入口 `build_local.py` 将真实受控 ARM 恢复、曲线生成、1318 条原记录序列化及长度/CRC/最终 SHA 核验串联，不再依赖相对目录硬编码。Python 3.11+（本次 Python 3.12），安装 Unicorn 2.1.4：

```sh
python -m pip install unicorn==2.1.4
python camera/build_local.py check --dat ./GXUP0005.DAT --prior-pair ./lawful-prior-pair
python camera/build_local.py build --authorized --dat ./GXUP0005.DAT --prior-pair ./lawful-prior-pair --output ./a12u-local-result
```

`--authorized` 仅记录使用者已自行确认权限，并不是许可授权或保护绕过。先确认输入哈希再生成；输出必须是一个新的、本地工作目录，绝不能选择实际 SD 卡。可追加 `--full-audit` 跑七个受控 ARM 路径；默认跑前置及新封装各一次连续读取 ARM 验证。输入目录中应只有使用者自己合法持有的匹配历史 FFINIT.BIN 和 FFBOOT.BIN；可接受既有 LT 默认开试机版或 LT 固定开启版（旧黑柔）。若没有该配对，命令明确停止，不能用官网下载的 DAT、其他机型或随机空文件替代。

`build_local.py` 先用已公开的最终局部源码保留此前阶段的精确代码，再由 `audit_arm.py` 恢复 69,451,776 B RAM；新目标由本项目的黑柔曲线算法生成，按既有记录边界重编排差分，更新 CRC；对新配对再做实际 ARM 恢复并核验完整目标哈希。源码不含原厂字节。临时 RAM 只局部保留，不进入公开仓库；最后输出两文件及校验报告、ARM 日志。

本次以本地合法历史固定开启配对实跑，新生成两文件与12月26日既有稳定归档逐字节一致。完整 [验证摘要](local-build-verification.json)。这不是从 DAT 单独重建 A12U，也不是新真机验收；未在真实相机或 SD 测试。

## 路线 B：只有 DAT，先逐阶段定位缺少什么

```sh
python camera/build_local.py check --dat ./GXUP0005.DAT --r23 ./lawful-R23-RC1.zip
python camera/check_stage_inputs.py --stage A07-core --work ./your-A07-work
```

从 [A01/A02 启动链](source/startup_bootstrap/README.md) 和 [A03～A06 菜单链](source/menu_bootstrap/README.md) 开始；它们已有匹配合法输入下的精确历史复验。仅有 DAT 还不够，还需要匹配的、合法取得的 R23 与固定上游依赖。到 A07 时按实际脚本工作目录检查，不要把所有阶段文件堆在同一个目录。

`check_stage_inputs.py` 默认不生成任何文件、不会连接网络、不会写 SD。可选择 `A07-core`、`A07-sd`、`A08`、`A09-date-bm`、`A09-effects`、`A12-root`、`A12S2`、`A12U-user`。具体路径、已知长度、历史 SHA 见 `stage_inputs.json`。其中：

- `PASS`：已匹配对应历史 SHA；`PASS_PREFIX_ONLY`：仅匹配脚本实际使用的前缀。
- `PRESENT_NOT_VERIFIED`：仅证明本地文件存在，没有确认内容，不代表可用。原阶段脚本仍有自己的检查。
- `MISSING`、`FAIL_LENGTH`、`FAIL_SHA256`、`FAIL_PREFIX`：停止当前阶段，不编造、跳过或擅自换输入。
- A07 的本地资源表、图标及历史 seed；A08、A09 的旧本地阶段，尤其与第三方成果相关的实际红漏光引擎及响应数据；A12S2、A12U 本地历史助手及中间 RAM 等，均不是公开仓库自动生成的全部材料。必要的来源、许可及完整的从零恢复工程必须独立确认；缺失时 NO-GO。新的自研替代实现须重新分级验证，不能冒充旧 A12U 哈希。

公开仅包含新写构建入口、校验器、路径/哈希清单、受控 ARM 验证扩展及结果。现行第三方衍生资源、素材和私有完整镜像不随源码发布。未对历史 A07～A12U 从 DAT 零起点的完整链做本次独立验收，不能声称已闭合。保持原厂许可检查、原有版本校验和真实机身安全边界，不在构建脚本中自动写实际设备。
