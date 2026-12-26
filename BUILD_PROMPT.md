# GFX Film LUT Creator 2.0.18｜完整软件 AI 构建提示词

基线：2026-12-25 用户确认的 2.0.18 软件。本文替代2.0.11旧构建提示词。请交给 Codex 或其他编程代理，按照完整工程规范独立实现，交付可安装、可操作、可测试的软件，而非纯 UI 演示。

> **文档许可：** 本文原创且作者有权授权的文档内容采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)。软件及第三方组件另行授权，详见第12节。

> **2026-12-26 机身补充：** 本构建规格保持 2.0.18 桌面原版及当时两份模板的精确资源校验，不静默替换模板、不伪造新底包哈希。新 A12U 机身稳定基线（LT 快捷固定开启、银盐颗粒、黑柔60%）及实际流程见 [功能与色彩库演进](docs/A12U-2026-12-26.md)。新版底包仍未重新内置进 2.0.18 拟合器，须单独实施、验收后才升级。请先阅读 [最新 A12U 默认底包 AI 构建任务](camera/BUILD_A12U.md)：需由读者自行从富士官网取得 V2.12 `GXUP0005.DAT`，并将合法本地副本提供给 Codex，另准备匹配的合法 R23 依赖；包含新增的[本地 A01/A02 启动构建链](camera/source/startup_bootstrap/README.md)、[原生菜单 A03–A06 重建链](camera/source/menu_bootstrap/README.md)及[实际效果构建源码和验证](camera/source/effects/README.md)、选择性相机源码、最终局部重建工具及清晰的未闭合输入。仅凭公开仓库和官方 DAT 不能保证生成经过真机确认的完整底包。可查阅独立 [GFXLUT v2 格式源码摘录](examples/gfxlut_v2.py) 及 [独立色表添加工具](examples/create_gfxlut.py) 作为第7节参考；无实际EXE、底包、固件、标定或真实LUT文件。

## 0. 任务、范围与复现层级

- 项目名称 GFX Film LUT Creator，内部产品 ID GFXFilmFitter。目标 Windows x64 中文离线桌面软件，仅适配 Fujifilm GFX 50S II 原厂固件 V2.12；不得把其他机型的实现或地址直接套用。
- 唯一模型 xp4_full，最终机器色表固定16³/12-bit；一个 LT 自定义槽（原槽5），24款索引库（3页×8），选择一款才替换该槽，非24个独立硬件槽。底包改为固定的 A12 双文件，首次部署后日常只更新 GFXLUT。
- 复现层级：L1 桌面页面、文件协议、恒等表、管理导入导出与安装签名可从本规格独立实现；L2 数值复现需要第3节同版本合法标定资源；L3 首次安装包可使用第8节合法匹配的 A12U/A12S2 两启动文件，或根据第8A节在隔离环境独立构建并逐级验收。这两文件不是桌面软件编译产物；L4 真机功能必须在模拟器与物理机明确测试。
- 本文提供完整功能、工程、算法、数据协议及独立底包构建流程，不是原版源码，未附固件、专有标定二进制、受版权保护的样片、发行私钥。缺失标定时可运行格式、恒等、UI测试，不得伪造真实拟合；缺底包则禁用原版首次安装包输出；第8A节提供自行独立构建的路线。不同资源、浮点实现会影响数值，不能保证仅凭文字得到字节相同 EXE 或真机 ISP。
- 不自动访问相机、写 SD 或刷写固件，不更改原厂其他持久化设置。无账户、无遥测、无网络训练。尊重原厂及所有第三方许可。
- 现有固定底包内置黑柔、120边框、日期、红色随机漏光，机内控制；不添加暖色、彩虹、原800T光晕、星芒、HDF、FN裁切、对比度滑条或具名SD文件读取等尚未合入的功能。

## 1. 工程结构、依赖与构建顺序

Python 3.12.x（参考3.12.16）+ Tkinter/ttk，核心使用标准库；NSIS Windows x64 完整安装器。算法、I/O、UI、更新器分离，通过纯函数/CLI测试。推荐以下模块：
- studio.py / app.py：主窗口、状态、事件队列；
- grid.py / lut.py：HALD TIFF、CUBE及原生BIN；
- native_output.py / xp4_model.py / xp4_raw.py / xp4_select.py / preview_metrics.py：完整候选色彩模型及数值选择；
- fit_delivery.py / photo_preview.py：校验递送与样片预览；
- color_library.py / library_page.py / archive_import.py：持久目录、批量导入、管理；
- new_framework.py / recipe_zip.py：GFXLUT v2、固定底包、历史包只读兼容；
- output_replace.py / dialog_guard.py / runtime_log.py：原子安全导出、DPI、日志；
- upgrade.py / install.py / setup_full.py / launcher.py / uninstall_cleanup.py / disclaimer.py / branding.py；
- data、assets、templates、HaldBake.lrplugin、third_party、使用说明.md，tests、installer.nsi、签名 manifest。
先核对输入与资源，按第4–8A节实现并完成测试，再接GUI、安装升级、文档。所有测试必须真实运行并记录结果。不得生成实验包后直接宣称相机兼容。

## 2. 桌面 UI 和行为

白色卡片、浅灰底、蓝色选中按钮；按钮选中前后不变宽。初始窗口1056×755、可拉伸、最小760×550。左侧只有首页、色彩拟合、效果预览、自定义色彩库；右上角设置；结果目录选择/打开、进度和耗时显示。较小窗口允许滚动，预览区域保比例缩放。

### 首页
保留品牌介绍、「开始制作」、帮助、免责声明。删除旧功能介绍列表，改为两段实际操作：
1. 首次安装4步：确认 GFX50S II/V2.12、备份卡，新卡先原厂拍一张建立DCIM；在色彩库添加或导入色表，回首页「导出首次安装包」；解压 ZIP，将 FFINIT.BIN、FFBOOT.BIN 和 GFXLUT 文件夹放在 SD 根目录，不混入 FFMOD.CFG；关机插卡，按已验证的该机 SD 启动方式开机，选择色表及 LT 拍摄检查。
2. 日常更新3步：在库管理色表、导出色彩库 ZIP；关机取卡，备份原 GFXLUT，用新 ZIP 的完整 GFXLUT 文件夹（INDEX.BIN 与全部 LUT）替换原目录；保留两启动文件不动，插卡重新开机。
提供首页首次安装包唯一导出入口，以及「前往自定义色彩库」。

### 色彩拟合
输入 Adobe RGB 风格 TIFF/CUBE，清除输入、导出原始网格 TIFF、开始拟合。固定“完整 XP4 · 16³/12-bit · 六轮择优”；显示实时日志与结果自动递送状态。无模型/GPU/输出精度选择、无手动递送。结果 CUBE 与报告保存至结果目录，自动进入预览与待添加区。

### 效果预览
只读当前色表路径，原始 PROVIA 和处理结果并排/分割；拖动分割线、双击复位50%，两侧同尺寸等比例缩放，刷新，不重新拟合。仅当独立报告和当前数据严格匹配时显示 ΔE00；提示“仅供参考，不代表机内实际出图效果”。

### 自定义色彩库
待添加结果：电脑文件名、机内显示名两个输入框，点击添加；未确认不自动入库。列表列为顺序、电脑文件名、机内显示名、SD实际文件，8行滚动至24款。一排7按钮：导入色表、导入色彩库、编辑名称、上移↑、下移↓、删除选中、预览。底部只保留导出色彩库 ZIP、导出所选 BIN。完整首次安装包入口移到首页。删除只删本地库列表，需确认，不删原文件。库的颜色无论导入或拟合均使用同一16³/12-bit数据。

### 设置与界面工程
版本、安装离线增量、底包选择（A12U 默认；A12S2 真机菜单确认回退）、结果目录、唯一 XP4 模型、使用说明、运行日志（复制/打开目录）。第一次启动或者版本/声明哈希变化，用户读到末尾再可勾选、确认进入；拒绝退出。
Tk主线程消费 worker log/done/error 队列（约65ms），耗时拟合和预览在后台线程，忙碌时阻止重复点击。输入变更 generation 加一，旧任务结果丢弃；预览独立 token，忽略旧渲染。选择另一库内预览保留待添加结果，更换新风格源文件才清除待添加。完成拟合保持当前页面，自动递送但不主动改页。
Windows native modal 文件/目录/覆盖对话框前记录线程/窗口 DPI awareness、monitor、dpi、Tk scaling、字体大小、窗口大小和 normal/maximized 状态；返回时同步、idle及约150ms恢复同显示器对话框造成的变化，不强制用户跨屏或后续主动调整恢复旧尺寸。测试弹出选择框中重命名文件再返回，窗口文字与尺寸不缩小。

## 3. 同版本标定资源、真实数据及授权边界

使用用户有权提供的同版本原始资源。以下是实际签名发行的校验值；缺资源应明确，不得用随机系数代替。哈希不是下载授权。替代标定/样片可作为新的实验版本，不等同原版。

| 相对资源名 | 字节数 | SHA-256 |
|---|---:|---|
| data/xp4-raw-calibration.bin |4951051|1648142261009160ba24a564d765f1ce10e4379dade611191ea379a4031e04d1|
| data/xp4-select-system.bin |507427|4882b821fb35fa1009f35c1e75a3c7fccdc1a108f0637cb6e13820ff460ab5b1|
| data/xp4-adobe-curves.bin |227085|30bacbd17a1797d10e010cb4ed7cbb0dd00d9194c4d7f690e364c4602d3f5adb|
| data/gfx-output-model.bin |228378|2d83948ff08b68b8921aa510527da37d4d97418308fad3d87432cf10a2b5e9b9|
| data/xp4-highlight-rays.bin |5760|084f0844e550584a7df9fb33433747202d643f8996c67e4ebfb4a77cbb5d2f9b|
| HaldBake.lrplugin/AdobeRGB1998.icc |560|4853e212ce864464e5a39e9180fd3b6d23636d2caae79c89e7aa9e31704ab385|
| HaldBake.lrplugin/identity.tif |1573606|a87ce8423f3ca581e01883dc4fcac453435ec0cdfc7a4ed047a9c45f600b2981|
| assets/provia-reference.rgbz |1490295|38af605b8efb846f41d0b0ac9dc8492e8e48378f2ed95a034489272dede2aedf|
| assets/provia-reference.json |862|f66aad52ad7325e99c52d8d7d9ade8b3b463a98beebcabc7b15004606102059c|
| templates/A12U-full.zip |151492|31a85c6d03d0584afebf312059d0be2edebf2235c6e98e13b2e31b288a19dfd0|
| templates/A12S2-full.zip |150646|2f409bdb947d410eb22a2e2f006934b2b1bb09c90060290498a5c273194790e2|

预览图原版有第三方版权（Imaging Resource，相机PROVIA样片，私有测试）；公开或独立实现可用使用者自己拍摄的 PROVIA sRGB JPEG，等比例处理为1000×750 RGB8、zlib压缩，JSON记录宽高、来源/许可、解压 RGB SHA-256。样片不参与拟合。合法 ICC 缺失则拒绝目标TIFF；可重新创建符合 Adobe RGB(1998) 的网格与合法等效 ICC，字节哈希可能不同。不能公开原厂 DAT、原厂提取资源、未经许可的底包、标定二进制、私有样片或签名密钥。

## 4. 输入与机器色表协议

4.1 **HALD TIFF**：64³=262144 RGB点按512×512排列。零基 j=r+64*g+4096*b（R最快）；x=j%512、y=floor(j/512)，每通道 UInt16 round(channel*65535/63)。生成经典TIFF 42、top-left、RGB、16-bit unsigned三通道、chunky、无Alpha、Adobe RGB(1998) ICC。读取II/MM，无压缩或ZIP/Deflate（1/8/32946），水平predictor 2允许，检查strip长度、IFD边界及位深。拒绝BigTIFF、tiled、LZW、方向/布局不符、ICC缺失、改变尺寸。ICC须RGB/XYZ与AdobeRGB描述，参考原色矩阵rXYZ/gXYZ/bXYZ差≤32个s15Fixed16码值，TRC=563/256±.004（纯幂curve/para）。普通图片即使512×512也不是网格。用 LR/ACR 把全局风格作用于原网格，原尺寸Adobe RGB 16-bit TIFF；拒绝空间滤镜/局部蒙版/颗粒/锐化/裁切/暗角等不能由3D LUT表达的操作。
可附 Lightroom SDK6.0 的 HaldBake.lrplugin：只在专用临时 catalog 复制/导入网格、枚举预设文件夹、选择单预设或neutral、LrExportSession导出原尺寸无压缩AdobeRGB16-bit TIFF、禁用resize、output sharpening、水印；记录预设及输出路径，不改原照片。

4.2 **普通风格CUBE**：UTF-8/BOM，纯3D，LUT_3D_SIZE只能16/33，节点数n³，R最快，每节点3个有限0..1数值。DOMAIN_MIN/MAX若声明必须0 0 0/1 1 1，拒绝重复头、1D/混合、NaN/Inf、未知指令、超界/截断。开始前确认输入输出均为 Adobe RGB(1998)编码RGB，非不明Log/sRGB。直接采样原始16³或33³，不做33→16二次降采样。

4.3 **已拟合CUBE**：TITLE "GFX XP4 RAW CALIBRATED 16"，LUT_3D_SIZE 16，DOMAIN_MIN 0 0 0，DOMAIN_MAX 1 1 1，注释见第11节。每行9位小数，原生值k/4095，R最快、G次、B最慢。标题辨识格式，不证明数据真实来源。已拟合CUBE只转BIN，不重复拟合，普通CUBE拒绝直接进入原生库。

4.4 **原生BIN**：4096节点×8B=32768 B。节点格式 struct "<4H"，依次R,G,B,0，小端，前三均0..4095，第四半字必须0。索引8*(r+16*g+256*b)，量化 round(clip(v,0,1)*4095)（ties-to-even）。精确长度与所有节点逐项验证。禁止把标准外部CUBE、RGB888重命名伪造原生文件。

## 5. XP4 全链路候选模型及资源布局

候选模型顺序：RAF Bayer解码/去马赛克→白平衡与增益→候选线性RGB→PROVIA基准创意矩阵与曲线→YCbCr亮度/色度处理→RGB→16³ LUT→YCbCr→公共输出Gamma/矩阵→JPG。**此顺序参考公开模型与离线校准，不等于已完整逆向真机ISP。** 软件每次拟合不重新做RAW解码，而使用已标定35,937点。TIFF/CUBE只定义相对风格，不作为RAW输入或重复叠加PROVIA。

计算使用binary64。已核对矩阵行乘列向量：
- C = [[1024,0,1436],[1024,-352,-731],[1024,1815,0]]/1024；
- B = [[306,601,117],[-173,-339,512],[512,-429,-83]]/1024；
- J = [[1,0,1.402],[1,-.344136,-.714136],[1,1.772,0]]；CB=C×B，JB=J×B。
xp4-adobe-curves.bin zlib解压为32768个little-endian Float64，a1,a2各16384。gfx-output-model.bin zlib解压32777个Float64，c1,c2各16384及9个Mout矩阵值。正向曲线：p=clip(x)*16383,u=min(floor(p),16382)，线性插值；逆函数单调二分找首个≥x节点并反插值（端点夹取，平台分母0选左端）。Adobe候选 post(z)=a2(a1(clip(CB*z)))；目标逆用 a2(a1) 的组合采样曲线反插。sRGB共享 output(r)=c2(Mout*c1(r))，实际 Mout=(1432/1024,-408/1024,0;0,1,0;0,-44/1024,1068/1024)；从已开发sRGB逆推则 inv(c2)、解三角矩阵，再inv(c1)。不同工作域不能彼此偷换，未经验证不要称Gamma/原色转换等同真机。

### 5.1 标定二进制格式
xp4-raw-calibration.bin zlib解压11426074B，小端无对齐，依次：
- magic GFXRAW21 (8B)，UInt32 n=35937、nref=252；
- coords UInt16[n*3]，refs Int16[252*4]，raw Float64[n*3]，C1中性AdobeRGB UInt16[n*3]，真机PROVIA AdobeRGB UInt16[n*3]，weights Float64[n]；
- 二阶差分UInt16三元组，共3*14*16*16组；
- 两套系统（外部留出、全量量产），各 UInt16[n*8]节点索引、Float64[n*8]三线性权重，UInt32 k，CSR UInt32[4097] rowptr、UInt16[k]col、Float64[k]val、Float64[n*3] u。必须使用匹配预计算正规矩阵，不重造未知约束系数后宣称等同。外部 group 坐标 coords[3*i]==3 留出；量产组使用资源的全部35937点；严格检查拆包长度、索引/CSR边界及分区。
xp4-select-system.bin zlib解压1024796B：magic GFXSEL20，UInt32 nt=22443,nv=5611,k；UInt16[nt]内训IDs、UInt16[nv]内验证IDs，UInt32[4097]rowptr、UInt16[k]col、Float64[k]矩阵值；两ID集合不交且并入外部留出系统训练组，复用其采样权重。xp4-highlight-rays.bin未压缩Float64[720]，240条RGB起点。分区22,443内训、5,611内部验证、7,883外留；生产量产全35,937。合法重新标定时必须同机同曝光白平衡、配对RAW线性参考/C1中性/PROVIA真机输出，重新生成资源和分区并注明不是原始标定结果。

### 5.2 目标映射
p_i=C1_i/65535、base_i=PROVIA_i/65535，styled_i=S(p_i)，S为64³风格TIFF或16³/33³目标CUBE的三线性插值（R最快）。target_i=clip(base_i+styled_i−p_i)。goal_i=inv(combined Adobe curves,target_i)。保持参考PROVIA，只迁移目标风格相对C1中性的偏移。预测为最多8个原生LUT邻点加权。恒等TIFF逐点识别、恒等CUBE原节点误差≤1e-8，直接输出量化恒等表，rounds=0、holdout=null，避免把模型误差拟合到恒等LUT中。

### 5.3 初始联合拟合第0轮
K=4096，每通道独立，v=z=恒等节点，t=1。资源给定稀疏矩阵 H。RHS_j=.005*identity_j+Σ_i(sample_weight_ij*calibration_weight_i*goal_i)，严格按原资源权重约定不额外平方；L=max_j Σ_k abs(H_jk)。500步FISTA边界更新：v_new=clip(z−(H*z−RHS)/L)、t_new=(1+sqrt(1+4*t²))/2、z_new=v_new+(t−1)/t_new*(v_new−v)，更新 v,z,t；100/300/500进度。完成后量化为round(clip(v)*4095)/4095。

### 5.4 六轮择优，固定8组合
候选 (tail,scale) 顺序为 (0,1),(0,.5),(0,.25),(2,1),(2,.5),(2,.25),(5,.5),(5,.25)。每组从同一量化初始表跑6轮，每轮评分量化副本，连续 Adam 变量用于下一轮。总48候选及第0轮。
- CIEDE2000 标准指标。RGB先gamma=563/256解码，应用 D50矩阵 [[.6097412109375,.2052764892578125,.1491851806640625],[.3111114501953125,.62567138671875,.0632171630859375],[.01947021484375,.0608673095703125,.74456787109375]]，白点各行和；f(v)=v^(1/3) if v>(6/29)^3 else v/(3*(6/29)^2)+4/29，Lab=(116fy−16,500(fx−fy),200(fy−fz))。用同一 CIEDE2000 实现评估目标和预测。
- 基础训练权重1+.6*(max(raw)<.14)+.4*(min(raw)>.6)，归一均值1。阴影分区max(raw)<.25，高光min(raw)>.6；对tail>0的组合，分别算两区当前误差 P85（下界1e-6），区内权重乘1+tail*min(2,max(0,dE/P85−.75))再归一。
- 每训练点 RGB 预测、通过 post() 得到目标域，以 eps=.00035 做各通道中心有限差分（越界clip），损失sqrt(dE²+.15²)；梯度乘样本归一权重/训练数量，按三线性权重反传到各节点。
- Anchor梯度 .015*(v−start)；三轴二阶差分相对初始差值 t=.2*(当前二阶差分−初始二阶差分)，三节点梯度加(t,−2t,t)。Adam β1=.9,β2=.999，epsilon=1e-8、偏差修正，第it步步长.00015*scale/(1+.025*(it−1))；每节点限制在[0,1]与初始±.008交集。
- 每轮量化评分、保留候选记录。禁止强制第6轮、禁止用外部留出数据择优。

### 5.5 分区、连续性、择优和生产回退
均值/P95/最大值（排序线性分位）；内验证阴影/高光P95不得超过第0轮+.005；全部均值不增加。曲率= sqrt(Σ三个通道全部二阶差分²/(3*差分组数))*4095，相对初始≤1.005倍。
5条曝光轨迹各2049点，−5→+1.5EV，输入p*2^(EV/(563/256))逐通道clip；起点 yellow_shadow (.68,.56,.27)、neutral (.55,.55,.55)、highlight (.93,.88,.76)、saturated_red (.9,.13,.08)、saturated_blue (.12,.22,.9)。三线性输出后以4095码差评估 slope change；max、P99相对第0轮允许+.05、+.02；裁切分数不得增加；亮度(.2973769,.6273491,.0752741)加权，相邻亮度下降超过1/4095的反转次数不得增加。
内验证5,611点选择平均ΔE00严格低于最佳(1e-12)且所有保护通过者，无改善回退初始。冻结组合及轮次后用28,054点重拟合，评估7,883外部留出点初始与候选，**不使用外部得分决定参数**。最终量产全35,937点按冻结策略重拟合并检查量化产物：同轨迹/曲率；独立240个高光射线各1025点，曝光−.5→+.8EV，min(input)>=.4连续段才计数，相邻亮度下降>1码计反转，不能比量产初始更差。失败则回退量产初始并记录原因；初始也有反转则明确警告，不能声称完全无反转。
输出源名_XP4_RAW_16.cube 与同名.fit.json（不在拟合页强制写BIN）；report字段 points,model,source_type,source_sha256,cube_sha256,lut_sha256,holdout,holdout_before,holdout_detail,selected_inner,rounds,candidate_records,production_fallback,highlight_guard,initial_highlight,scope,camera_test=false。各候选记录组合/轮次/分区/连续性/拒绝原因。holdout为冻结候选留出相对目标误差，并非全量最终表独立误差或真实ISP JPG误差。

## 6. 自动递送、预览与导出保护
拟合worker生成不可变 FitDelivery：cube_path,report_path,cube_sha256,report_sha256,source_sha256,table_sha256,table bytes。重新读同名CUBE/.fit.json，核对源输入hash、CUBE hash、native title、16³、RGB0合法及报告LUT SHA，worker完成和GUI接收双检，读取前后数据一致。失败/过期任务拒绝递送，不偷偷重拟合。自动更新预览、待添加信息；名称从stem去掉_XP4_RAW_16，超长建议留空手工填写；确认添加后清空。由库内预览不覆盖待添加。
预览使用已开发PROVIA sRGB基础样片：displayRGB→inverse shared sRGB output→ref=inv(JB)*x→Adobe逆曲线inv(a1,inv(a2,ref))→clip(C*inv(C)*z)→原生16³三线性插值→clip(JB*output(CB*z))→round(255*v)。保持连续双精度，不经8bit Adobe中间值；可缓存65536个RGB像素。并排/分割显示同一缩放和几何。无匹配报告（CUBE与LUT SHA一致、holdout.count=7883、mean/P95/max有限非负）不显示色差。替代样片并非真机ISP出图。
保存：检查正常目标文件身份（大小/hash）；同名询问覆盖，拒绝保留原件，不覆写链接或目录。目标变更拒绝覆盖。写同目录临时文件，fsync及回读格式/hash，备份旧目标，atomic os.replace。CUBE与报告组提交，失败成组回滚，异常时保留可恢复备份并明确提示。拟合期间/保存前重复核对输入hash；不使用已变化的路径生成旧结果。

## 7. 色彩库、GFXLUT v2、ZIP/RAR 导入

### 命名与本地记录
%LOCALAPPDATA%/GFXFilmFitter/color-library.json，UTF8 JSON version=1，entries每项slot（1开始）、sd_file、file_name、display_name、sha256、data（原生表Base64）。表唯一保存、排序决定编号；读取验证原生表与hash，损坏原库不自动覆盖。原子持久化、过期实例变更拒绝。电脑stem 1–60字符，匹配[A-Za-z0-9][A-Za-z0-9_. -]{0,59}，.BIN后缀，不能尾随空格或点，拒绝Windows CON/PRN/AUX/NUL/COM1..9/LPT1..9等保留名称。机内显示1–10可打印ASCII (0x20..0x7e)，无首尾空格。两个名称分别casefold去重。超长不截断、重复不自动替换。满24款或任何导入条目异常，整批不入库并明确指出来源/原因。
真实SD只读编号路径 GFXLUT/LUT01.BIN…LUT24.BIN；长电脑名与机内短名单独对应，不允许直接把SD编号重命名成长名。机内LT图标固定。

### INDEX.BIN
小端头 struct "<II8sIIII" 固定32B：
| offset | 型别 | 内容 |
|---:|---|---|
|0|U32|N (1..24)|
|4|U32|2|
|8|8 bytes|GFXLUT2+NUL|
|16|U32|全部记录IEEE CRC32（zlib.crc32）|
|20|U32|32|
|24|U32|32+32*N|
|28|U32|0|
每条32B，0..21为display_name UTF-16LE，至多10字符+NUL，余全部0；22为U16 reserved=0；24为U32该BIN CRC32；28为U32 size=32768。编号与条目严格一一对应。最大索引800B，1条64B。验证整个头/CRC、记录零填充/名称/规格、全部表、名称唯一，对应实际编号，禁止未知、缺失或多余索引/BIN。
独立色彩库ZIP从根目录写 GFXLUT/INDEX.BIN、GFXLUT/LUT01.BIN…LUTNN.BIN，以及根目录 GFXLUT-Mapping.json、GFXLUT-Mapping.txt。JSON version=1 entries字段 slot,sd_file,file_name,display_name,sha256；TXT UTF8 BOM，TAB分隔编号SD文件、电脑文件名、机内显示名。映射须与索引及二进制逐一校验；机内只读GFXLUT，不需要根目录映射。采用 ZIP_STORED，读回逐字节核对。结构化库ZIP限2MiB、最多29项、无多余未知条目。

### 导入实现
导入色表可多选原生 BIN、已经拟合的16³ CUBE、ZIP/RAR；已存在 GFXLUT 文件夹或结构化 ZIP（含合理根目录前缀）按完整索引/名称映射优先识别；旧三文件独立包仅只读提取表（见第8节）。「导入色彩库」可选择ZIP或文件夹/父目录，保留追加/替换/取消；已有配方不自动重复添加。
一般归档压缩/解包总量各≤64MiB，单条≤16MiB，至多256项，路径≤512；拒绝绝对路径、冒号、..、控制字符、大小写重复、符号/硬链接、加密、分卷和嵌套RAR。仅允许一层内嵌ZIP。安全临时目录中使用固定输入名，不物化不可信归档路径；忽略无关 .md/.fit.json 等，拒绝把FFINIT/FFBOOT/INDEX当作色表。不能接受普通未拟合CUBE，需先去色彩拟合。错误显示具体压缩包和成员来源，整批只在全部验证通过后提交。
RAR通过未经修改的官方7-Zip 26.06 Windows x64组件，附LGPL/BSD/unRAR许可及对应源码。7z.exe hash dc0493429fe28136fcb177a0e77c9875cbb3b0bff5f2f8eeba4df302e98cef76；7z.dll hash 500db9eb17f3c21b729ba41dd02ecfe1823da05028c7e4ba129084cc74cc364e。子进程列表 7z l -slt -ba -sccUTF-8 -p- -- archive；解析字段、边界、加密/链接/分卷检查后按字面名 7z x -so -y -bd -bb0 -spd -p- -- archive literal，从stdout读取，校验长度/CRC/退出码，读取前后源hash一致。禁止shell拼接、超时及不受限展开，不提供RAR创建。

## 8. 两启动文件固定框架、首次安装、日常更新

A12U/A12S2均由FFINIT.BIN 43112B、FFBOOT.BIN 290816B构成，底包必须是合法提供的对应模板ZIP，不能配错版本：
| 版本 | FFINIT SHA256 | FFBOOT SHA256 | FFBOOT CRC32 |
|---|---|---|---|
|A12U|846ca6379cd04a30d36c287f38e2cda51d7fbe221a8d18c870684ce2cad7d892|ef9a990883d9016e60b305df929bd9cfff7e7c1f2607023e648aaf452eb3d28d|e49b4cc3|
|A12S2|2a6d7d919a4be4f4dda379e691d185463c45ddac6759d689536246cf628da677|100aec970e1e74e855c3dd3c3af7d71860e2ca26da2744052e547b6a4ba3b38c|d4bd64d7|

模板只含匹配双文件，验证ZIP CRC、精确尺寸、双hash；FFINIT offset0x4784 的"<II"必须等于FFBOOT长度及CRC32；FFBOOT offset0xc0c两长度相同且offset0x7d4一致，A12U增量232372B、A12S2 231296B。offset0xe000的未压缩增量按("<II"地址,长度)+数据+4B对齐记录读取，长度非零、单调无重叠、地址范围≤0x423c000、唯一(0,0)结束即末尾、其余填0；A12U 1246记录，A12S2 1218记录。只读取并验证现有字节，不再为每款LUT构建或压缩底包，不修改地址；有错误拒绝首次安装包。早期压缩启动曾真机失败，所以固定已验证未压缩框架。A12U菜单为模拟候选、A12S2真实菜单确认回退。
- 首页首次安装包：把对应FFINIT、FFBOOT原字节与当前完整有效库（1–24款）放入一个 ZIP_STORED。通过底包、表和INDEX CRC、映射及回读后才打开保存对话框。保存前核对源catalog及模板hash、有效底包仍为同一项，避免弹窗期间变化。空库或校验失败不给出保存入口。
- 日常库ZIP：第7节格式，无任何启动文件；机身两文件不改。
- 所选BIN：使用电脑名保存原生32768B并磁盘读回，所有输出遵循覆盖确认和原子保存。软件不写实际SD。
- 旧R23仅用于授权读取历史包：原始R23 ZIP 274078B/hash cc7dc8d13b5ce8aa595e994d3461afb90dbc6b92d3e5eacf9790ce2cdc463392、真实色彩窗口118784B/hash 3645a04b3f853f324732ffb9779ee1c95b01f6e5f68c6a07968ecbedaad552c1及旧结构manifest。不齐则禁用。验证恰有FFINIT(43112)、FFBOOT(230400)、FFMOD(258)、原始不变区域及配套CRC。LZ4容器按匹配参考双解码比对，验证边界及原始窗口后仅提取旧槽5完整32KiB LUT，不执行或继承旧代码、不将其作新底包。可恢复所有一致的配方文字作为建议，不继承旧图标/特效。禁止混用三文件旧框架与A12。

### 相机端兼容功能契约（由固定底包实现）
自定义色彩库 A12U 位于用户设置2/2；A12S2 屏幕设置4/4。正常浏览与显式提交区分：上下浏览不提交，OK/按压摇杆确认后返回父菜单选中行并显示当前真实名称；左退/BACK取消不更改已应用表，分类栏上下循环、右键重新进入；读取失败不覆盖有效表、不破坏原厂状态。无索引时不伪造条目。
黑柔清晰度−4，其他清晰度档位不改；边框/日期独立开关，父菜单状态关/边框开/日期开/双开；L4:3 JPG或RAW+JPG的JPEG主图，纯RAW无效，日期右下正向、横竖版适配。随机漏光仅红色5种光学形态，关/开，14种JPEG画幅单JPG或RAW+JPG，纯RAW无效；有边框时漏光限制框内，保护边框/日期。无特效时不额外绘制JPEG，保持RAF不改及原厂闪光、菜单和其他功能。随机漏光是拍后软件处理，不宣称零延迟，用户曾反馈约3–4秒。不要宣称全部特效或模式已经实机通过。不得将其他机型功能写入此产品。
A11新框架真机启动、拔卡恢复曾通过；A12S2真机菜单确认/取消修补通过；A12U菜单移位与SD读表是模拟验证。软件2.0.18底包字节与拟合模型未随UI升级变化。

## 8A. 底包独立构建流程（给 Codex 的第二阶段工程任务）

此节新增的是从合法原厂参考、已有公开启动框架研究及独立模块实现生成两文件的具体过程，不分发源代码、原厂镜像、ARM 二进制、原作私有光学响应表或底包。桌面任务和底包任务必须隔离：桌面程序使用已验收配对文件；独立构建新的底包必须先在模拟器证明正确，再由机主真机验收。不同独立实现的地址分配、机器码或私有标定表可能不同，不能伪造第8节原版 SHA；若独立构建成功并有明确合法授权，生成自己的版本化验证清单和匹配签名发布，而不是静默取消原版校验。

### 8A.1 输入、工具及基础镜像

1. 目标仅为原厂 GFX50S II V2.12；用户依法获取对应 GXUP0005.DAT。历史研究基准：50,197,040 byte，SHA256 550b683473d6d6d54b18bd7c8c94aaa022bc6dda99c451ad790e1c211a104c29。解码异或0xFF后从 file offset 0x274 起作为受控模拟的原厂存储区，映射参考 flash aperture 0xf0000000。不能根据别的相机的 firmware DAT 或仅仅相同文件名生成该底包。
2. 可参考已公开的启动框架研究：GFX100S compact packing/loader（https://github.com/xlxsui/gfx100s-firmware/tree/a9fa3772e30668c536f64504c5a808e003097703）；FujiMod SD-loader 固定上游（https://github.com/justjake/fujimod/tree/ceeedba2bed2489fcaef7bc3927ed3ede88869a0）；GFX50SII-800T 的 R23 RC1（同第3、8节已知原始参考哈希）。100S只用于了解结构；DDR初始化、ROM API和地址必须使用50S II V2.12实际验证过的资源。遵守上游GPL及其他第三方许可。
3. 使用 Python3、ARM assembler/linker（例如 arm-none-eabi 或 Clang ARM + lld）、Keystone 汇编器、Capstone 反汇编器、Unicorn ARM 2.x、PyELFTools、NumPy（差分分析）、LZ4解码（仅用于解析历史R23，不用于新SD差分）、合法 GFX50S II 原生应用模拟器。锁定工具版本、原厂和参考输入hash，编译结果记录链接 map、段地址/长度/机器码hash及分支核对；不把原厂数据、固件资源、私有引擎或专用测试素材公开。
4. 第一个实验（A01）只做完整 RAM 镜像启动；沿用50S II DDR初始化及原有加载协议，RA仅为启动基线，先剥离 LT、FC外置、漏光、日期、边框等效果，隔离故障。历史完整 RAM 恢复区 0x0–0x0423c000（69,451,776B）；临时 SD 载荷区0x05000000。曾在物理机验证该方案可以启动、拔卡后恢复原厂。不要把35MiB全镜像误当最终小体积底包。
5. 第二阶段 A02 验证 Fast 读卡：只更换 FFINIT，早先完整 FFBOOT 原字节不动。验证DDR代码/寄存器表和原50S II R23一致，Fast读卡可连续extent、碎片FAT链、原厂ROM读回退，真实用户反馈启动缩短约1/3。独立项目必须先验证再启用。曾尝试整体压缩A10，实机没有进入系统；最终结构明确不使用这种整体压缩。

### 8A.2 A11：先读取原厂内部存储并恢复原厂应用，再叠加 SD 差分

最终两个文件的小体积原理不是把完整应用压成几百KiB，而是恢复合法匹配机身内部原厂数据并应用独立差分。原厂数据内部原来的压缩仍需解码，不等于 SD 载荷压缩。

- FFINIT 使用已验证的 R23 Fast 入口：50S II 原厂DDR/ROM初始化保留，已经可读取卡的Fast例程保留。实际参考长度43112B。FFINIT 内 offset0x4780 为9个little-endian U32配置，依次：SD临时加载区0x05000000、FFBOOT长度、CRC32、工作区0x04240000、ROM mount 0xfff023d0、open 0xfff02480、Fast read 0xfff12bd8、close 0xfff027d8、data 0xfff14fa4。每版仅改长度与CRC，其他区域对照经过真机验证的起始版本。0x4784为长度、0x4788为CRC。不要修改DDR、调用ABI、内存映射或机内Flash设置来强行放行。
- FFBOOT 使用合法原R23作为机制参考，独立还原原厂引导所需的0xd000=53,248B低地址引导区。历史 R23 中该低区原用LZ4储存（FFBOOT offset0x1000起压缩长度0x725a），以已知解码长度验证后提取到内存研究；新结构将低区以未压缩原始形式布局在offset0x1000–0xe000。保留原读取链、九段原厂内部读取、九段FNV校验、四段清零、四段原厂Method4恢复、原有缓存及CPU状态清理；模拟接口0x7430只有一次原厂内部读取ABI：dst,src,size,flag，src限制在flash映射、单次最多0x20000且flag=0。真实硬件只安静读取，不写Flash。原始R23恢复后的RAM历史对照SHA为bf1c80a0698d992d88fd650aa41ad493d7a87bd522a24e9d11a7d830a19df49d。
- 取得未经自定义叠加的 stock-internal-before-overlay 实验快照；先通过原引导真实执行到原始叠加入口0x05000704，归一化低地址原厂返回时恢复的0x598及0x1f000临时区，得到 stock-return 完整基线。基线应为69,451,776字节，SHA256 693ec9576a2f5dd7579699d32606d3b9e309c09e9cae553d07329df2afa5042d；若不等则暂停，比较边界、实际反汇编及真实恢复过程，不能假造这份快照。独立目标的低0x20000和该原厂返回基线逐字节相等，所有自定义记录必须从0x20000开始。ROM内部FNV失败必须在任何差分应用前拒绝。
- 自定义FFBOOT raw entry从0x05000000进入，先严格读取header确认stage address为0x05001000、长度0xd000，再有界复制到0x0；后续原链路返回0x100。0x100至原厂硬件接点0x598不能宣称全部模拟；原研究在真实ARM模拟中受控进入已知0x1f000 hook、CPSR=0x13，SP=0x47ff000，回程检查0x47f0000。要明确区分原厂真实硬件初始化和模拟接口，不得跳过独立校验冒充全冷启动。
- 差分解析器独立链接在header偏移0x704–0x838（上限），用预设PAYLOAD_START=0x0500e000、目标镜像END=0x0423c000、精确PAYLOAD_LEN作为常量；两趟解析：第一遍只验证，不写RAM。每条地址/长度、加法不溢出、范围、记录严格有序且不重叠、数据及四字节对齐位置不过界、唯一(0,0)终止且恰到末尾。验证通过才进已核对的原记录应用与恢复链0x05000838。错误进入现有拒绝路径，不接力原应用（历史入口拒绝点0x05000144、差分拒绝点0x05000900等按真实反汇编核对）。不要凭空替换异机型启动指令，也不要关闭原厂FNV、CRC或地址保护。
- Fast读取需测试exFAT连续、碎片链、ROM读自动回退；所有情况下都匹配FFINIT中声明的真实长度、外层CRC并回读完整载荷。短读、缺失、CRC污染应在跳转前拒绝。不能为“更快”省掉完整性验证。
- A11参考 FFBOOT 286720B (280KiB)、FFINIT 43112B、未压缩差分229024B、1213记录；SD读取相对旧A09全镜像减少99.23%，仍须内部读18,548,352B（147个≤128KiB调用）及FNV/Method4，不能把SD字节下降比例当启动时间下降比例。A11后来用户实机确认启动及拔卡恢复；新独立构建需重新验收。

### 8A.3 目标RAM分阶段独立构建（由合法参考及独立模块实现，不附源码）

必须先有稳定的原厂镜像，再在独立工程逐一加模块，生成目标完整 RAM 与地址白名单，逐项保存编译记录、原指令、替换指令语义、ARM/THUMB位、调用ABI、返回点、读写区、cache规则和链路覆盖。在任何阶段检查原厂区哈希、段边界、内存生命周期、安全栈、原函数返回、边界哨兵。以下给出本机V2.12历史核对锚点；不是通用安全地址表，空字节并不证明实际运行无占用，必须重新比对原厂及当前已占用的RAM、交叉引用、模拟运行访问轨迹和实机。

| 阶段 | 模块与独立实现要求 |
|---|---|
| RA / LT | 在RA的独立色表及矩阵/曲线链上保留原厂其他项。LT使用work ID6、wire22、ctx15、slot5；32KiB表位于0x851000；RA/原厂其余四表地址0x17edb1c、0x17f5b1c、0x17fdb1c、0x1805b1c逐字节不动。LT复用PROVIA前后处理；只在严格ctx匹配时选择槽5，否则完整恢复原调用。独立选择、bank、copy、pointer helper历史位于0x86f000附近；入口参考0x2195834、0x2195940、0x11d4268、0x11d429c；核对工作ID/序列化/反序列化（0x21a2aac、0x232ab9c、0x232bf60）。保留原厂胶片列表顺序，LT固定简码图标、名称由选择项更新，不能将800T光晕当作LT处理。 |
| 卡载色表 | 使用原生SD文件接口；历史 scanner 0x890000、mount回调0x256058c、commit 0x88f000、index 名称区0x897000 (24×32B)、活动索引0x8975c0；暂存表与实际bank分离（原实验边界0x827000/0x82f024哨兵）。严格按第7节解析 A:/GFXLUT/INDEX.BIN。只扫描固定目录，不遍历整张卡。完整校验索引，读取所选对应编号BIN至暂存，核对长度、CRC、12-bit RGB0，成功才进入受控提交：原子替换槽5、名称、活动索引，完成缓存清理/屏障及回退；默认载入有效第一款，不加载整个24×32KiB到活动颜色通路。缺索引隐藏自定义库或保持默认无修改，绝不写入SD。 |
| 菜单层 | 独立描述符与私有状态、原厂菜单函数/字库、3页每页8项，选择焦点和提交索引分开；鼠标式浏览/左退不替换表。A12S2实际物理路径：左退调用0x20333c8（处理器0x2032f38），确认0x203da48（处理器0x203a9f4），只在库子描述符0x896800将左退事件25转换成原厂BACK事件22，原确认不改。不要把模拟器0x201beac/0x2021e74按键路径当真实机器。A12U将原用户设置描述符0x17d88bc的11行原项完整复制，私有主表0x89aa00、附表0x89ab00（原表入口0x17d861c/0x17d867c），新增第12行通过有效index才发布；channel0x8d、回退缓存严格检查父描述符、行11与子项上下文，根描述符0x17dbaf4不改。屏幕设置/漏光描述符0x17db92c的行25不受影响。旧屏幕设置库入口移除；原厂分类栏行为必须回归。 |
| 边框/日期 | A08边框→A09日期。仅L4:3主JPEG，横竖计算画框与正向日期；RAW+JPEG仅处理JPEG。开关RAM中独立保存，默认关、父子状态同步，未开时完全走原厂。预编码缓冲区操作确认 YCbCr422 排列、stride、时机和缓存地址。参考目标尺寸8256×6192：横向边距短轴2.4%/长轴6%，竖幅按方向交换并偶数对齐，日期右下正向，按原版120黑边风格。不要改尺寸、创建全图第二缓冲、修改RAW/内嵌预览/缩略图。 |
| 黑柔 | 保留已验证清晰度−4的原有响应与调用，不改其他档位。历史driver hook 0x22aa344、helper 0x894e64约396B；编译自己的响应模型/合法获得数据，在165组旧版配对测试中证实行为一致才标称等效。若缺原响应表，只标注近似，不虚构1:1效果。 |
| 随机漏光 | 仅开/关、默认关、红色5种，取消三边围合。低成本Q格式渐变、光能响应插值/查表、柔软边缘；用虚拟拍摄种子生成随机形态，保留约83%命中率和相同种子确定性。14画幅JPEG/RAW+JPEG，纯RAW灰/不生效；边框开时只允许内框区域漏光，漏光先绘制，再日期/边框。历史A09/A12比较的原生位置0x870000–0x879000（旧FC已释放区域）、桥接0x871000、0x871020、0x871040、光学代码0x871060起，预编码入口0x892094、组合守卫0x892648，14几何守卫0x893f60，UI检查0x893704。缓存计划独立复用同一随机种子，按三横带限制可能写入的矩形，X方向满足像素对齐，斜向保守扩大；只清理相关cache line，读写及barrier的顺序须由模拟及实机核对。禁止直接复制受非商业/特定许可限制的私有光学引擎、响应数组及二进制；独立实现只能称功能等效，光感逐像素一致需合法取得同一模型与数据。 |

特别注意：A12中 FC 是色彩库中的款式，而不是另外复活旧FC硬件槽；硬件表共享安排、旧FC区域、效果缓存使用不能重叠。静态白名单应对每个阶段输出区间开始、结束、用途、代码/数据/暂存属性、原厂比较值、只读和写入阶段、对应测试。不能写入未经验证的区域，不含调试专用图标、诊断数字、强制菜单模式、无镜头试验开关、替换按键测试表。缺任一安全证据则NO-GO，不生成可上机候选。

### 8A.4 差分序列化和两启动文件封装算法

取第8A.2节已核对 stock-return 完整镜像 B，以及按8A.3逐阶段完成并验收的目标镜像 T。两者均69,451,776字节且低0x20000完全一致。扫描所有不相同字节，按升序将间隔≤8个相同字节的相邻差分合并成一段（差分索引距离≤9）；合并后的范围只能是已允许的差分与安全间隙。每段输出8B小端头(U32 absolute_address,U32 length)及目标字节、补0对齐4B，最后加两个U32零。完整解析后将所有记录应用到B的副本，逐字节断言等于T；计算目标RAM和raw记录SHA256以及CRC32。若基于已验证A12S2续改A12U，可按历史packer先取旧覆盖范围并合并新修改范围（相邻间隔≤8）；仍须验证从原厂B完全恢复T，而非只对旧版本执行差分假装通过。

包布局（相对FFBOOT起点）：
- header 0x0000–0x0fff，raw entry偏移0x000–0x100、验证gate 0x704–0x838，保留原厂内部读取与恢复路径。编译后的ELF section须与链接map一致，段不得越界。
- header 0xc00 含5个U32：0x05001000（低地址stage的载入地址）、0xd000、0x0500e000（raw records地址）、raw_length、raw_length（未压缩）；gate内部0x7d4历史实现对应同一raw_length。
- 0x1000–0xdfff：经验证0xd000字节原低地址引导stage；0xe000起：未压缩raw差分。以0补齐至4096倍数。FFINIT仅将offset0x4784/0x4788写入最终FFBOOT文件总长与IEEE CRC32，保持其余字节不变。二者用同一manifest绑定版本、原厂hash、模块hash、内存map、记录数与目标恢复SHA256。输出只含FFINIT.BIN/FFBOOT.BIN；不输出FFMOD.CFG；色彩库由第7节单独生成，首次安装才合并复制。
- 验证参考：A11原厂base SHA 693ec9576a2f5dd7579699d32606d3b9e309c09e9cae553d07329df2afa5042d、A11 target SHA a1dd5a78edf0937bb45d8a4a432205d9462cd2aec735274a5241c67fb7abeef7；A12S2目标RAM SHA 22063ad8239d72a9461398ae9cd7cdd5777544d133f72091d68145770f6fda43；A12U目标RAM SHA 3034be74c04a579a6fa2676c041a30e1de7032e8ab27b237d33119927c4828a5，A12U 相较 A12S2 954个RAM字节差异（菜单相关，四特效/RAW工作链不改）。二者raw长度/CRC见第8节。此处给的是已验证原版本的对照，不允许当作新构建的伪造结果。

### 8A.5 启动框架独立验收与交付
一、静态：全部源输入合法匹配，ARM与THUMB入口、链接段、寄存器保存、原厂指令路径、预期地址范围、边界哨兵、全镜像逐字节重建。恶意/截断差分、地址溢出、重叠、缺终止、终止后有数据必须在任何写入前拒绝。原厂内部FNV故意注入错误同样拒绝。
二、实际ARM（Unicorn Cortex-A9 参考）：从FFINIT的ROM/SD控制器受控接口读取真正FFBOOT数据，之后在**同一ARM实例**进入raw stage、原厂内部读取/Method4恢复和差分；最终取得全69,451,776B内存并核对目标SHA，不允许宿主直接注入目标RAM替代测试。历史模拟读取基线来自合法DAT，SD控制器模拟512B扇区、连续/碎片/ROM fallback、missing/short/corrupt异常6种。0x100到原厂0x598硬件初始化未被这个模型完整覆盖，必须把该缺口写入验收报告。
三、原生应用模拟器：从上述ARM恢复所得镜像启动原生应用而不是单独绘制假菜单。按第10节验证真实SD载入24款、随机切换、翻页、上下浏览/左退/明确确认/分类栏切换、选色实际bank、JPEG编码、RAW+JPG、全部特效、14画幅和不支持守卫。坏表拒绝、其他原厂色表及状态逐字节对比，核对缓存和地址计划。
四、独立实机：用户实际机型和固件确认，合法备用SD、原厂初始化、备份照片、冷启动只测试菜单和退出，再测试单张、保存、RAW+JPG、特效组合、拔卡恢复；比较两启动方案同一张卡的启动时间和单张漏光耗时，不能用模拟器的CPU时间替代真机秒数。异常立即停止，读写停止后关机移除测试卡回原厂，不通过固件升级重试。无真机时明确只到模拟NO-GO，不能对公众交付未验收上机包。
五、通过后提供独立的底包清单（两文件SHA/长度/配对CRC、原厂hash、稀疏记录数、恢复RAM hash、资源/模块来源许可、构建器版本、模拟和真机范围）和明确的独立版本。桌面程序在确认新底包完成单独验证、权利方授权并签名清单匹配后，可接入自己的已验证版本；不能把任意ZIP设成兼容底包。旧原版与新独立实现分开命名，原版2.0.18默认只接受第8节两份原样配对底包。

## 9. Windows 安装、离线签名、升级

固定CPython Windows x64 3.12.16参考 python-build-standalone 20261211 stripped install-only（原运行时包 SHA256 7e10570ab4d0c7b21560f86ddf8b2214f4192a9ec4428c57b8250adab68755cd），含Tcl/Tk及依赖DLL、版权许可；不要求系统Python。参考NSIS3.08 Unicode用户级安装器，LZMA仅PC安装压缩，不改变相机底包。布局：
- %LOCALAPPDATA%/GFXFilmFitter/launcher.py,current.json（{"version":"2.0.18"}）, trusted-release.json, runtime-3.12.16/, versions/2.0.18/, settings.json, color-library.json, logs/gfx-fitter.log, Uninstall.exe。
- 版本树可以使用 Python3.12 CHECKED_HASH pyc（相对 dfile，避免机器路径）。所有应用文件包含完整签名 manifest，runtime 独立 SHA 清单，原版2.0.18发布树68项。独立实现自行生成 RSA≥3072发行密钥，私钥加密离线保存，不进入源码/安装器/公有仓库；原产品2.0.12及后续同签名发行链，不能用自建签名冒充原版增量。
- release.json UTF8原始字节包含 product=GFXFilmFitter,base_version,version,files（完整目标相对路径到SHA-256映射），采用RSA PKCS#1v1.5 SHA-256签名 release.sig。增量ZIP恰含 release.json、release.sig、payload/<每个新旧hash不同的文件>。验证公钥、签名、当前版本完整树、基础版本恰好匹配、SemVer目标更高、目标版本不存在，文件路径无重复/逃逸/链接/非相对，单文件≤24MiB、总展开≤80MiB，ZIP CRC和每文件hash、目标清单恰好匹配。stage同盘验证完成再原子改名且更新current.json。旧版本、库/设置/输出/日志完整保留，更新失败不切换。重启已校验新版本入口，失败保留旧窗明确提示。拒绝不同签名、降级/错链/篡改；内部发行签名不是Microsoft Authenticode。
- NSIS HKCU Software/Microsoft/Windows/CurrentVersion/Uninstall/GFXFilmFitter登记 DisplayName/Version/Publisher/InstallLocation/DisplayIcon/UninstallString/QuietUninstallString，标准应用程序列表可卸载，桌面和开始菜单快捷方式通过pythonw launcher启动。升级更新DisplayVersion。卸载只删除经校验程序和已知运行时文件、自身注册/快捷方式，保留用户库、设置、日志、照片、结果和未知文件；关闭应用后执行，不递归清理未知文件。首次安装签名核对，信任根不配则拒绝，更不能覆盖用户原签名。

## 10. 实现与验收清单

必须逐级实际测试并附环境、版本、可重跑命令、输入输出哈希、失败及未测项：
1. 源码编译与资源完整性。固定依赖版本、许可、校验文件清单。任何缺失/损坏资源明确失败。
2. TIFF输入位深/ICC/大小/方向/strip、CUBE域和数值规格、非法节点、BIN范围/长度/保留位、恒等快速路径、原生标题识别；日景夜景/极暗/高光/饱和目标。实际非恒等目标全8组合×6轮，验证独立分区、报告、保护/量产回退；恒等通过不能代称非恒等六轮通过。
3. 自动递送源文件变化、报告篡改、generation失效，核对待添加、预览及报告，只拟合一次。拖拽分割、缩放、错误恢复、无匹配报告不显示误差。
4. 库0/1/7/8/9/16/17/24/25项、重名/超长/非法保留名、追加替换、排序、删除取消、持久化和并发；普通ZIP/RAR4/RAR5、原生CUBE+BIN混合、一层嵌套、恶意路径、压缩炸弹、分卷、重复名，原库整批不变。
5. 验证INDEX头/记录/CRC/编号映射、日常ZIP没有启动文件；首次安装1/8/24款、A12U/A12S2完整包与模板两文件逐字节比对；坏底包、无库、CRC错拒绝保存；覆盖确认取消、弹窗期间数据变化拒绝、磁盘读回。全量24项色表使用真实数据及乱序测试。
6. Windows GUI 真实安装版：首页两段和唯一首次入口；左导航、七按钮同排、两个日常导出按钮、缩放、native dialog中改名回退、DPI100/125/150%、跨屏/最大化、关闭；mock仅为回调测试。实际干净Windows安装、卸载登记、快捷方式、签名更新、旧目录/用户数据保留及正常卸载。
7. 如具备合法专用GFX50S II模拟器：实际执行 ARM 加载/SD读取/CRC、24款随机切换、翻页父子状态、确认与取消、分类栏上下，原厂其他表/闪光与缓存无冲突；坏索引/短读/错误CRC不提交。四特效关闭/组合、横竖、所有支持画幅及JPEG质量、纯RAW/RAW+JPEG、实际JPEG写出，核对缓存/内存界限和RAF逐字节不变；不能用Python手工绘制图代替相机链路。
8. 用户在备用卡和真实50S II V2.12实测：原厂初始化、新包启动、配方选择/取消、拍摄回放、漏光耗时、RAW配对、无卡错误、关机拔卡恢复。出现异常停止、回归原厂；不自动修改或刷写用户相机。
9. 交付可安装独立EXE、可选签名增量、构建源码（如获准）、完整说明、依赖与许可、manifest、SHA及验收报告。说明模拟与真机区别。未经作者/权利方授权不向公开仓库上传受限文件。

## 11. 黄金向量：无需私有标定即可精确再现

签名2.0.18实测恒等32KiB输出 SHA256 fc1e1229ee62678ef931ab6bdb838647fed5ae1d61cfb453370a61e50765c122，CRC32 c1651d1e。单款 IDENTITY 索引64B的 SHA256 bc22290b465bf95ff1922011e8149a9f9f5301270ee37b81b64c630413fd2578。下面的独立测试必须通过：

    import struct, hashlib, zlib
    table = b''.join(struct.pack("<4H",round(r*4095/15),round(g*4095/15),round(b*4095/15),0)
                     for b in range(16) for g in range(16) for r in range(16))
    assert len(table)==32768
    assert hashlib.sha256(table).hexdigest()=="fc1e1229ee62678ef931ab6bdb838647fed5ae1d61cfb453370a61e50765c122"
    assert zlib.crc32(table)==0xc1651d1e
    record = "IDENTITY".encode("utf-16le").ljust(22,bytes(1)) + struct.pack("<HII",0,zlib.crc32(table),len(table))
    idx = struct.pack("<II8sIIII",1,2,b"GFXLUT2"+bytes(1),zlib.crc32(record),32,64,0)+record
    assert len(idx)==64
    assert hashlib.sha256(idx).hexdigest()=="bc22290b465bf95ff1922011e8149a9f9f5301270ee37b81b64c630413fd2578"

精确同版恒等CUBE SHA256 52d64b2d4520358d9fde50277f561fe089766a2fa48167491953494079b9d9a9；LF换行、每值9位小数，头为：
    TITLE "GFX XP4 RAW CALIBRATED 16"
    # GFX XP4 candidate intermediate domain; no real ISP proof
    LUT_3D_SIZE 16
    DOMAIN_MIN 0 0 0
    DOMAIN_MAX 1 1 1

对数值等价但不同注释/换行的CUBE，不要求文本哈希相同，原生BIN和索引必须相同。不同生成时间ZIP容器元数据不保证一致，验证逐项hash/CRC。

## 12. 公开研究来源与使用声明

已有研究资料（按实际可用许可与提交记录核对；不是直接移植其他机型二进制）：
- https://github.com/GrauArchive/GFX50SII-800T —— 早期R23及胶片模拟扩展参考；现版本不输出旧框架。
- https://github.com/openfugaku/openfugaku-tools —— 公开XP4显影模型研究。
- https://github.com/Yiliiiiiiii/fujifilm-xt3-r6-firmware —— 约束色表拟合参考。
- https://github.com/joker08267/gfx100s-digital-crop-af —— 相机清晰度/黑柔研究参考。
- https://github.com/xlxsui/gfx100s-firmware —— 双启动框架参考，不移植100S地址。
- https://github.com/xp3-eros-lab/Xp3-EROS —— 光学漏光研究参考，不照搬相机二进制。
- https://github.com/ip7z/7zip/releases/tag/26.06 —— 官方解包组件，源码 https://github.com/ip7z/7zip/releases/download/26.06/7z2606-src.tar.xz，官方x64安装器SHA256 9b697f65ecc2d9b0152f5ee96d72dde522a7827690349d9307935dacf40f42ec；License.txt、LGPL-2.1、BSD/unRAR条款与源代码保留。
- https://www.fujifilm-x.com/global/support/download/firmware/cameras/gfx50s-ii/ —— 富士原厂固件和许可，取得固件/相机不代表已获得逆向/修改/分发授权。

### 免责声明

本项目是个人独立研究项目，与 FUJIFILM（富士胶片）公司无关，并非官方软件或固件，也未获得官方授权或认可。相关品牌和产品名称仅用于说明兼容对象。

本软件及其生成的扩展文件按现状提供，不附带任何明示或暗示的担保。使用第三方扩展可能出现兼容性、稳定性、启动异常、黑屏、功能失效、数据丢失、相机损坏或保修失效等风险。离线校验或模拟验收通过不代表真机运行安全。请先确认机型为 **Fujifilm GFX 50S II、原厂固件 V2.12**，并备份 SD 卡及照片。本软件不会自动写入相机或 SD 卡。

下载、安装或使用本软件及其生成的扩展文件，即表示使用者已知悉相关风险，并自行判断、承担使用风险。在适用法律允许的范围内，作者不对由此造成的任何直接或间接损失承担责任。本声明不排除法律规定不得免除的责任。

### 使用授权

#### 一、构建文档：CC BY-NC-SA 4.0

本仓库的 [BUILD_PROMPT.md](https://github.com/FJGFX50S2/GFX-Film-LUT-Creator/blob/main/BUILD_PROMPT.md) 中由 GFX Film LUT Creator 项目原创、且作者有权授权的文档内容，采用 [知识共享署名-非商业性使用-相同方式共享 4.0 国际许可协议（CC BY-NC-SA 4.0）](https://creativecommons.org/licenses/by-nc-sa/4.0/)。

允许在遵守该协议的前提下复制、传播、翻译和改编文档；须适当署名、保留原始文档链接和许可声明、注明修改，且不得用于商业目的。公开分享改编文档时须按相同许可发布。建议署名：GFX Film LUT Creator / FJGFX50S2。

此许可仅覆盖上述原创文档内容，不自动授权软件源码、可执行程序、相机固件、原厂资源、第三方作品或独立实现的软件，也不限制法律另行允许的使用。

#### 二、独立自研软件

本项目独立自研软件仅授权个人非商业用途。未经开发者书面许可，不得进行商业使用、收费转售或以二次封装形式收费分发。除 [独立色彩库格式源码摘录](examples/gfxlut_v2.py)、[相机历史源码和局部重建工具](camera/BUILD_A12U.md) 等明确列出的公开部分外，其他自研源码暂不公开，法律或适用许可证要求提供的源代码除外。公开摘录遵循该软件使用授权，保留其内附声明；该摘录不是整个软件的开源许可。

#### 三、上游及第三方组件

所有上游项目及第三方组件仍遵循各自实际适用的许可证。若采用 GPL 许可的代码并分发受其约束的软件或二进制文件，须依对应 GPL 版本履行保留版权及许可声明、提供对应源码等义务；LGPL、BSD、unRAR 等组件亦须分别遵守各自条款。上述非商业限制不适用于第三方许可证已经授予的权利，也不能替代或减损相应许可义务。

本仓库的文档许可不是整个软件的 GPL 授权，不代表任何第三方授予原厂固件、图标、色彩资源或基础叠加包的分发权利。

本文不包含未经授权的EXE、相机固件、原厂提取资源、私有源码、不受许可的样片或私钥，也不提供新的第三方分发权限。独立复现本文软件功能时须依法取得必要资源；不得输出伪造的真机认证。
