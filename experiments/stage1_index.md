# Stage 1 验证实验体系（合成物理靶场 + 真实数据对照）

本目录提供与 [01 附文 A13](../docs/01_一个光子的旅行_附.md#experiments) 及 [附件 02–04](../docs/01_一个光子的旅行.md#阅读索引) 一一对应的可运行实验脚本与 Jupyter Notebook。

所有实验默认采用 `src/python/` 中的物理级仿真引擎，**克隆仓库后无需下载大体积 RAW 数据即可离线一键跑通**；如需在真实手机或工业相机上做实机对照，请参阅 [datasets.md](datasets.md)。

## 实验目录

| 实验 | 对应文档 | 核心验证内容 | 运行方式 |
| :--- | :--- | :--- | :--- |
| **Lab 01：A13 全链路验证** | [A13 十个实验](../docs/01_一个光子的旅行_附.md#experiments) | 曝光与相对 SNR 规律、数字增益 vs 真实曝光、小光圈衍射、PWM 频闪条带、IR 污染对比度衰减、Motion MTF 模糊边界 | `python experiments/01_a13_verification.py` 或打开 `.ipynb` |
| **Lab 02：EMVA 1288 PTC 标定** | [附件 02 第 5 节](../docs/01_一个光子的旅行_附_附件02.md#emva1288-ptc) | 演示单帧方差为何被 1.5% PRNU 污染；用同条件双帧差分还原线性 PTC 直线并反演 $K$、$\sigma_r$、FWC 与动态范围 | `python experiments/02_emva1288_ptc_lab.py` 或打开 `.ipynb` |
| **Lab 03：RAW 解码、BLC 与 PWL** | [附件 03](../docs/01_一个光子的旅行_附_附件03.md) | 20-bit→12-bit PWL 压扩与 MIPI RAW10 带 Stride 打包解包；实测过早 Zero-Clipping 造成的暗部均值正偏；DPC 同色邻域修复 | `python experiments/03_raw_unpack_blc_pwl.py` 或打开 `.ipynb` |
| **Lab 04：Bayer 2D 频谱与偏振** | [附件 04](../docs/01_一个光子的旅行_附_附件04.md) | 构造 RGGB 径向辐射靶定位 $L(0,0)$、$C_1(\pm\pi,\pm\pi)$、$C_2(\pm\pi,0)$ 边带；对比 OLPF 高频截断；Quad Binning SNR 增益与 DoFP 偏振求解 | `python experiments/04_bayer_fft_moire_pol.py` 或打开 `.ipynb` |
