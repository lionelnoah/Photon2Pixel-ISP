# Stage 1 Python 仿真、标定与可视化模块

本目录面向 `01`–`04` 阶段提供轻量级物理仿真、EMVA 1288 PTC 标定、RAW 二进制编解码与 Bayer 频域可视化工具，仅依赖 Python 3.10+ 与 `numpy`（单元测试使用 `pytest`）。

## 模块结构

| 包名 | 对应文档 | 核心功能 |
| :--- | :--- | :--- |
| `stage1_physics` | `01_一个光子的旅行` & `_附` | Planck 黑体谱、$V(\lambda)$ 照度、CIE 1931 CMFs、硅吸收深度与 QE、Fresnel/Brewster/Stokes、景深 DoF、系统 MTF 级联、CRA Shading 与光子预算 |
| `stage1_sensor` | `附件 02：CMOS Image Sensor` | 物理级传感器正向仿真（Shot/Read/Dark/PRNU/DSNU/FWC/Rolling Flicker）与 EMVA 1288 双帧差分 PTC 拟合器 |
| `stage1_raw` | `附件 03：RAW Image` | MIPI CSI-2 `RAW10`/`RAW12` 带 Stride 打包解包、CFA 裁剪翻转相位计算、分通道 BLC、PWL 反压扩线性化与同色 DPC |
| `stage1_cfa` | `附件 04：Bayer CFA` | Bayer/Quad/X-Trans 采样掩膜、2D FFT 频谱与摩尔纹测试、Quad Binning 与 DoFP 四向偏振 Stokes/DoLP/AoP 解算 |
| `generate_assets.py` | 全 Stage 1 | 基于上述模型一键生成 `assets/stage1/*.svg` 定量曲线图与原理示意图 |

## 运行单元测试

```bash
python -m pytest src/python/tests/test_stage1.py -v
```
