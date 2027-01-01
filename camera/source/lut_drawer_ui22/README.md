# GFX 50S II V2.12 实时 LUT 抽屉（UI22 源码研究版）

以已验收 R22 菜单触摸为基线。UI20 异步选择已由机主真机验证，UI22 在 UI20 链路上仅改入口轮廓与触摸区域。截至 2027-01-01，本次 UI22 已通过真实模拟器及独立 ARM 检查，尚待机主完成该版本外观和触摸的实机验收。原厂胶片模拟与自定义库尚未合并，后续研究，不属于本次交付。

## 模块说明

- `source/gesture_ui03.s`、`diagnostic.s`、`raw_origin.s`：约束可交互取景模式、识别入口与抽屉命中区域，拒绝非目标、重复或过期接触；
- `vg_drawer.s`、`glass_card.s`、`nav_ok.s`：通过原有 VGLIB 图层在 LCD 底部绘制三卡横向抽屉，当前项高亮，左右翻组与 X；保留原厂 AREA/DR 与原取景；
- `queue_selection.s`、`selection_poll.s`、`pending_context.s`、`receive_cancel.s`、`raw_cancel_selection.s`、`cancel_selection.s`、`photo_ready.s`：一次只保留最近有效请求；使用已有周期事件而非在触摸处理里等待，检查拍摄/写卡状态与上下文；切换页面等取消过期选择；
- `switch.s`、`stage_file.s`、`apply_native.s`、`swap.s`、`check3.s`、`publish.s`：读取独立 GFXLUT 文件，范围/长度/CRC 检验，原生 XP4 路径切换，检查三个数据副本一致后发布名称与索引；失败保留原色表、执行回滚；
- `build_badge.py` 为局部入口绘制代码生成器。UI22 实验使用合法本地原厂模拟渲染参考，生成的 `small_edge.s` 包含采样的图标轮廓，故不公开。若没有相应权利不得提取或使用原厂资源；可自行设计独立手形，按相同尺寸实现并重新验证，不能宣称与原版 UI22 字节一致。
- `build_ui10.py` 为实际阶段整合脚本，`test_async_selection_arm.py`、`test_vg_arm.py`、`test_stock_photo_free_ui19_arm.py` 为实际本地验证脚本。这些脚本依赖本地匹配 R22 目标 RAM、已核验快照和行映射。公开源码不包含这些原厂数据，也没有用于生产的二文件封装或自动写卡程序。

## 基线校验与测试边界

R22 目标 RAM：`01515a9105ea2b0b3c9a1b20773884fd49cecffaa466d701358e67cf6da3cd9b`。历史 UI22 目标 RAM：`8ec59cab37d76218e9d196a7c31aa31dd9fa0b842524f99713176389a269b9bb`。哈希只用于本地对照，不是下载地址。

历史 UI22 模拟结果：27 组异步场景、47 次全库切换、8 组导航、10 个闭合边界及同次接触防误关，16 组拍摄/写卡标志组合和 28 个无关标志；真实模拟器简洁及复杂取景显示，入口→翻组→两个色表→关闭；封装回读 7 组通过，冷启动原厂菜单像素一致。真实 ISP 成像与真机耗时须由机身单独确认；已验证的是 UI20 的切换链路，不把 UI22 模拟结果作为全机身安全认证。

[中文使用说明与兼容性限制](../../../docs/TOUCH-AND-LUT-DRAWER.md)。遵守仓库 README 原厂权利与使用边界，其他机型及版本禁止混用。源码不能独立产生可直接上机的启动文件。
