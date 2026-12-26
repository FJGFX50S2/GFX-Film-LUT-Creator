# A03–A06 原生菜单构建链

本目录是 50S II V2.12 的历史菜单构建源码，不含任何原厂 RAM 镜像或相机二进制文件。它以自行重建的 A02 RAM 为输入，依次生成 A03 原生 ID、A04 漏光父子菜单、A05 返回焦点、A06 缓存验证。与归档中的四个阶段 SHA-256 全部相同。A03 已消除对旧特效镜像的读取，改为自建菜单描述符。

依赖：Python 3、keystone-engine、capstone。命令：

```sh
python -m pip install keystone-engine capstone
python build_menu_a06.py --a02-ram /path/to/local/A02-ram.bin --out /path/to/local/A06-ram.bin
```

脚本逐阶段检查 SHA-256，输入必须是本地合法重建的 A02（69451776 bytes）；校验失败即停止。输出是工作用 RAM，不是可直接放入 SD 卡的启动文件。此测试是桌面逐字节复现，不代表原厂 DAT 至 A12U 全链或真机验证。只有在明确具备本次研究及委托 AI 处理权限时，才自行从富士官网按条款取得 GFX 50S II V2.12 GXUP0005.DAT，把允许提供的本地副本及权限范围交给 Codex；权限不确定即停止。详见[原厂权利及 AI 执行前置条件](../../BUILD_A12U.md)，严禁用其他机型/版本替换。此仓库不分发该 DAT、原厂镜像、实际 LUT 或 EXE。
