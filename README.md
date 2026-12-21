# GFX Film LUT Creator

一款个人独立开发的离线胶片色彩制作与 LUT 封装工具。

## 功能

- 将 Lightroom 普通 XMP 调色预设或创意配置经 16-bit TIFF 网格显影后的结果转换为 16³ / 33³ CUBE。
- 提供 PROVIA 参考效果预览、对比／分割视图与拟合色差指标。预览仅供参考，不代表机内实际出图效果。
- 支持兼容叠加包的自定义胶片名称、图标与光效设置，封装前进行完整性检查与 CRC 校验。
- 本地运行、离线增量升级、运行日志。

## 项目缘起与致谢

**上游项目：[GrauArchive/GFX50SII-800T](https://github.com/GrauArchive/GFX50SII-800T)**

GFX Film LUT Creator 的开发构想源于 GrauArchive/GFX50SII-800T 项目。受该项目为 GFX 50S II 扩展胶片模拟功能的启发，我们希望进一步降低自定义胶片色彩制作与封装的使用门槛，因此独立开发了本工具。

感谢上游作者的研究与贡献。本工具的封装功能基于该项目的 **R23 RC1** 叠加包兼容机制开展研究与开发。本项目并非上游官方发行版本，也与 Fujifilm 官方无关。请同时阅读上游的[来源与许可说明](https://github.com/GrauArchive/GFX50SII-800T/blob/main/NOTICE.md)及[发布说明](https://github.com/GrauArchive/GFX50SII-800T/blob/main/RELEASE.md)。

> [!WARNING]
> **相机适用范围：Fujifilm GFX 50S II，原厂固件 V2.12，基于 R23 RC1 兼容叠加包。本项目生成的相机叠加包不适用于其他机型或固件版本，请勿混用。**

## 使用须知与免责声明

### 一、独立开发声明

本软件为个人独立开发项目，并非 Fujifilm（富士胶片）官方软件，与富士官方不存在隶属、授权、合作或认可关系。相关品牌和产品名称仅用于说明兼容对象。

### 二、适用机型与固件版本

本项目生成的相机叠加包仅针对 **Fujifilm GFX 50S II，原厂固件 V2.12，基于 R23 RC1 兼容叠加包开发。其他机型及固件版本不适用，请勿混用。**

### 三、使用风险

本软件及其生成的文件按现状提供。使用第三方扩展可能造成相机启动异常、黑屏、功能失效、数据丢失或其他损坏，也可能影响官方保修。离线校验通过不代表真机运行安全。

请自行确认机型、固件版本及使用条件，妥善备份原始文件，充分了解风险后谨慎使用。本软件不会自动写入相机或 SD 卡。

### 四、责任声明

使用者应自行判断并承担使用本软件及其生成文件的风险。在适用法律允许的范围内，开发者不对因使用本软件或其生成文件而导致的相机故障、损坏、数据丢失及相关损失承担责任。本声明不排除法律规定不得免除的责任。

## 相机与风格名称

富士、GFX、REALA ACE、CineStill 等名称仅用于描述机型、兼容性或风格。该实验未经相机或胶片厂商认证。800T 光晕的视觉参考包括 Lomography 社区的[夜间路口](https://www.lomography.com/films/871964831-cinestill-800t/photos/29089377?order=selected)与[高松咖啡店](https://www.lomography.com/films/871964831-cinestill-800t/photos/28358159?order=selected)。这些照片未收录在仓库中，冲洗和扫描也会影响它们的观感。

[富士 GFX50S II 固件页面及许可协议](https://www.fujifilm-x.com/global/support/download/firmware/cameras/gfx50s-ii/)第 3 条对逆向、反编译和反汇编等行为设有限制。请在获取、处理或分发相关材料前自行确认权利范围。拥有机身或能够下载 DAT 不代表获得上述许可。本项目不代表厂商授予任何固件、图标、色彩资源或基础包的使用权。

## 使用授权与第三方许可

本项目独立自研部分仅授权个人非商业用途。未经开发者书面许可，不得进行商业使用、收费转售或以二次封装形式收费分发。自研源码暂不公开，法律或适用许可证要求提供的源代码除外。

各上游及第三方组件仍遵循各自适用的许可，上述限制不适用于其原有许可证已授予的权利。本仓库不代表任何第三方授予原厂固件、图标、色彩资源或基础叠加包的分发权利。

## 版本发布

**当前公开测试版：v1.0.14（Windows x64）**

- [下载独立 EXE 安装程序](https://github.com/RENSHENBIN1983/GFX-Film-LUT-Creator/releases/download/v1.0.14/GFX-Film-LUT-Creator-1.0.14-Setup-x64.exe)
- [查看发布说明及 SHA-256 校验值](https://github.com/RENSHENBIN1983/GFX-Film-LUT-Creator/releases/tag/v1.0.14)

程序内置运行环境、参考样片、网格及兼容叠加包模板。首次公开测试版本尚需 Windows 实机验收，请谨慎使用。后续版本通过 [Releases](https://github.com/RENSHENBIN1983/GFX-Film-LUT-Creator/releases) 发布。
