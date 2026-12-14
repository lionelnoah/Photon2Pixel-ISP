# Photon2Pixel-ISP（中文总览）

> **From Photon to Pixel** — 从光子出发，系统学习并工程实现完整相机成像链路与 ISP 管线。

```text
Photon → Optics → CMOS Sensor → RAW → ISP → Computational Photography → AI ISP → RGB Image
```

## 第一阶段（Stage 1 · Foundations）已完备内容导航

第一阶段覆盖工业精密测量（EMVA 1288、Global Shutter 触发同步、线阵/偏振、远心与标定）与消费级/手机相机链路（MIPI RAW/DNG、DCG/DOL-HDR、Quad Bayer、CRA/LSC）双重视角：

### 0. 在线交互式体验（推荐 · 无需本地配置）
- **交互式在线路线图**：[https://lionelnoah.github.io/Photon2Pixel-ISP/](https://lionelnoah.github.io/Photon2Pixel-ISP/)
- **交互式双栏教材阅读器**（支持 KaTeX 公式、Mermaid 图表、24 个正文原位微交互实验与大图缩放）：[reader.html](https://lionelnoah.github.io/Photon2Pixel-ISP/reader.html)
- **浏览器端 Stage 1 虚拟实验室**（8 个概念驱动虚拟实验室 `Lab 00–Lab 07`：几何光路与远心、光源光谱与 Luther-Ives、辐射与 MTF、CRA/硅深/红外、4T/PTC、噪声/采样/CNR、RAW/BLC/PWL、Bayer 2D FFT 与偏振）：[labs.html](https://lionelnoah.github.io/Photon2Pixel-ISP/labs.html)

### 1. 文档体系（`docs/`）
- **01 Photon & Imaging Physics**
  - 主文：[一个光子的旅行](docs/01_一个光子的旅行.md)
  - 概念、推导与验证实验附文：[一个光子的旅行：附文（A0–A14）](docs/01_一个光子的旅行_附.md)（含 CIE 1931/Luther–Ives、景深/远心/色差、CRA Shading、Fresnel 偏振与 OLPF）
  - 专题扩展：[附件 01 · 全波谱成像机理、黑体辐射、近红外与室温热成像](docs/01_一个光子的旅行_附_附件01.md)
- **02 CMOS Image Sensor**：[附件 02 · CMOS 架构、快门时序、DCG/PDAF 与 EMVA 1288 PTC 标定](docs/01_一个光子的旅行_附_附件02.md)
- **03 RAW Image**：[附件 03 · MIPI/PFNC/DNG 解码、OB 黑电平校正、PWL 线性化与 DPC](docs/01_一个光子的旅行_附_附件03.md)
- **04 Bayer CFA**：[附件 04 · RGGB 陷阱、2D 傅里叶频谱混叠推导与 Quad/RYYB/DoFP 偏振阵列](docs/01_一个光子的旅行_附_附件04.md)

### 2. 代码、实验、图表与工具（`src/`、`experiments/`、`assets/`、`tools/`、`references/`）
- **Python 物理仿真与标定套件**：[`src/python/`](src/python/README.md)（`stage1_physics`、`stage1_sensor`、`stage1_raw`、`stage1_cfa`）
- **C++17 底层 RAW 算子库（CMake）**：[`src/cpp/`](src/cpp/README.md)（MIPI RAW10/12 解包、BLC、PWL 反压扩、DPC、PTC 双帧统计）
- **定量图表资产**：[`assets/stage1/`](assets/stage1/)（由 `src/python/generate_assets.py` 程序化导出 33 张中英双语教学矢量 SVG）
- **可复现实验与数据集指南**：[`experiments/stage1_index.md`](experiments/stage1_index.md) · [`experiments/datasets.md`](experiments/datasets.md)
- **工具速查与文献索引**：[`tools/stage1_tools.md`](tools/stage1_tools.md) · [`references/stage1_references.md`](references/stage1_references.md)

## 快速验证 Stage 1 环境

```bash
# 1. 运行 Python 物理与标定单元测试（仅需 numpy + pytest）
python -m pytest src/python/tests/test_stage1.py -v

# 2. 重新导出 Stage 1 定量 SVG 图表（需 opencv-python-headless）
python src/python/generate_assets.py

# 3. 运行 Stage 1 四个交互/命令行实验
python experiments/01_a13_verification.py
python experiments/02_emva1288_ptc_lab.py
python experiments/03_raw_unpack_blc_pwl.py
python experiments/04_bayer_fft_moire_pol.py

# 4. 构建并运行 C++17 RAW 核心库与单元测试
cmake -S src/cpp -B src/cpp/build
cmake --build src/cpp/build --config Release
ctest --test-dir src/cpp/build -C Release --output-on-failure
```

返回英文与路线图主入口：[README.md](README.md) · [在线交互式路线图](https://lionelnoah.github.io/Photon2Pixel-ISP/)
