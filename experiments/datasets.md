# Stage 1 真实 RAW / 工业相机实验数据采集与开源数据集索引

为了保持 Git 仓库轻量，`.gitignore` 已屏蔽 `*.raw`、`*.dng`、`*.bin`、`*.npy` 及 `experiments/data/` 下的本地采集文件。以下整理适合实机复现 Stage 1 实验的开源数据集与自采规范。

## 1. 推荐开源真实 RAW / DNG 数据集

| 数据集 | 主要格式 | 适用 Stage 1 验证项 | 获取入口 |
| :--- | :--- | :--- | :--- |
| **MIT-Adobe FiveK** | DNG / 厂商私有 RAW | DNG 标签解析（`BlackLevel`、`WhiteLevel`、`ColorMatrix1/2`）、CFA 分布观察 | [data.csail.mit.edu/graphics/fivek](https://data.csail.mit.edu/graphics/fivek/) |
| **SIDD（Smartphone Image Denoising Dataset）** | 手机 DNG / RAW + NLF 噪声真值 | 手机端不同 ISO 下的暗部黑电平、NLF 噪声拟合与 BLC 统计验证 | [abdokamel.github.io/sidd](https://abdokamel.github.io/sidd/) |
| **SID（See-in-the-Dark）** | Sony `.ARW` / Fuji `.RAF`（含 X-Trans） | 长短曝光信噪比对照、X-Trans 非周期 CFA 结构、暗电流与热像素分布 | [github.com/cchen156/Learning-to-See-in-the-Dark](https://github.com/cchen156/Learning-to-See-in-the-Dark) |
| **RAISE** | 相机未压缩 `.NEF` | 真实镜头渐晕、色差与自然纹理下的摩尔纹/斜边 SFR 观察 | [mmlab.disi.unibo.it/raise](http://mmlab.disi.unibo.it/raise/) |
| **Adobe DNG Sample / Spec** | 标准 `.dng` | DNG `LinearizationTable`、PWL 与 `GainMap` 标签校验 | [Adobe DNG Developer](https://helpx.adobe.com/camera-raw/digital-negative.html) |

## 2. 工业与手机自采实验配置清单

进行 [附文 A13](../docs/01_一个光子的旅行_附.md#experiments) 与 EMVA 1288 测量时，必须关闭一切隐式处理并固定边界条件：

### 工业相机（Basler / Hikrobot / FLIR 等）
- **PixelFormat**：优先选择未压缩 `Mono12` / `BayerRG12`（12-bit 线性或 `BayerRG12p` Packed），**避免使用 `RGB8` / `YUV422`**；
- **关闭前端处理**：关闭 `ExposureAuto`、`GainAuto`、`BalanceWhiteAuto`、`Gamma`（设为 `1.0`）、`LUT`、`DefectPixelCorrection`（仅在验证坏点/热像素时关闭）与 `Sharpening`；
- **黑电平与暗场**：分别采集与亮场**完全同曝光时间、同增益、同温度**的盖镜头盖暗场帧；
- **建议验证工具**：`pypylon` / MVS SDK / `GenICam` + [tools/stage1_tools.md](../tools/stage1_tools.md)。

### 手机 / 消费相机
- **Android**：使用 OpenCamera（Camera2 API 开启 DNG）或原厂 Pro 模式（保存未融合单帧 RAW，注意区分部分手机“多帧合成 ProRAW/SuperRAW”）；
- **单反/微单**：使用最高 bit 无损未压缩 RAW，关闭机内长曝光降噪（LENR）、高 ISO 降噪与镜头失真/暗角机内校正；
- **读取核对**：用 `exiftool -G -s file.dng` 核查 `BlackLevel`、`WhiteLevel`、`NoiseProfile` 与 `ActiveArea`。
