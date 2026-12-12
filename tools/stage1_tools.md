# Stage 1 常用工程工具链速查（RAW 检查、元数据、采集调试）

面向第一阶段（`01`–`04`）实机采图、二进制解包校验、噪声与光学验证的高频开源与工程工具清单。

## 1. 元数据与二进制格式检验

### ExifTool（DNG / EXIF / TIFF 标签排查首选）
查看 DNG 中真实的黑电平、白电平、裁剪区域、CFA 阵列与标定矩阵：
```bash
exiftool -G -s -ImageWidth -ImageHeight -BitsPerSample -ActiveArea \
  -BlackLevel -WhiteLevel -CFAPattern -ColorMatrix1 -AsShotNeutral -NoiseProfile sample.dng
```

### ImageJ / Fiji（无文件头 `.raw` / `.bin` 快速看图与 ROI 统计）
- **打开裸二进制 RAW**：`File -> Import -> Raw...`
  - 手动指定 `Image type`（如 `16-bit Unsigned`）、`Width`、`Height`、`Offset to first image` 及 `Little-endian byte order`；
  - 若行宽非紧密排列（存在 Stride Padding），先把 Width 临时设为 `stride_bytes / 2` 即可一眼看出右侧暗条填充区。
- **验证双帧差分时间噪声**：`Process -> Image Calculator...` 计算 `I1 - I2`（选用 32-bit float 输出避免负值截断！），再用 `Analyze -> Measure` 读取标准差并除以 $\sqrt{2}$。

## 2. Python 开源解码与调试

### `rawpy`（基于 LibRaw 的单反/DNG 解码）
做物理和噪声验证时，务必使用未经过后处理的传感器原始缓冲，**切忌直接用默认 `postprocess()` 的输出统计电子数或线性度**：
```python
import rawpy

with rawpy.imread("sample.dng") as raw:
    # raw_image_visible 剔除了周边 OB 暗像素但未扣黑电平、未去马赛克
    arr = raw.raw_image_visible.copy()
    print("Pattern:", raw.raw_pattern, "Desc:", raw.color_desc)
    print("Black levels:", raw.black_level_per_channel, "White level:", raw.white_level)
```

### `RawTherapee` / `darktable`
需要对比算法输出与传统专业开源软件的线性基线时，可在 RawTherapee 中选择 **`Neutral` 配置文件**并关闭所有锐化、降噪与色调曲线，导出 `16-bit Linear TIFF` 作为对比参考。

## 3. 实机采图防踩坑配置

| 端侧类型 | 推荐采集工具 / 接口 | 必须确认关闭或核实的项 |
| :--- | :--- | :--- |
| **Android 手机** | OpenCamera（启用 Camera2 API + RAW DNG） | 确认保存单帧 `DNG`，避开多帧降噪合成后的线性/伪影失真；固定手动 ISO 与快门 |
| **iPhone** | 专业相机 App（输出 Bayer RAW 而非 Apple ProRAW） | **Apple ProRAW 是已完成部分去马赛克与局部色调映射的 Linear DNG**，不适用于 `03/04` 原始 Bayer 检验 |
| **Linux / 嵌入式 MIPI** | `v4l2-ctl` / `media-ctl` | 记录 `v4l2-ctl --get-fmt-video` 中的 `Bytes per Line`（即真实 `stride_bytes`）与 `Pixel Format`（如 `SRGGB10P`） |
| **工业相机（GigE/USB3）** | Basler pylon / Hikrobot MVS / `harvesters` (GenICam) | 选 `Mono12`/`BayerRG12`，关闭 `ExposureAuto`/`GainAuto`/`BalanceWhiteAuto`/`LUT`/`Gamma=1.0`，同步采集匹配温度与曝光时间的盖盖暗场 |
