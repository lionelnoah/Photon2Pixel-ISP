# Stage 1 参考文献与工程标准汇编

汇总 `01`–`04` 阶段涉及的基础光学、辐射度学、色彩科学、CMOS 传感器器件物理、EMVA 1288 标定、RAW 容器规范与 Bayer 采样理论核心资料。

## 1. 成像物理、辐射度学与光学基础（Module 01）
- [NIST — Radiance Temperature Calibrations (SP 250-43)](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication250-43.pdf)：黑体辐射与辐亮度测量背景。
- [NIST — Photometric Calibrations (SP 250-95)](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-95.pdf)：明视觉光度测量 $V(\lambda)$、光谱与相关色温（CCT）。
- [CIE — Colour Temperature & Colorimetry Terms](https://cie.co.at/eilvterm/17-23-067)：CIE 色温与相关色温标准定义。
- [Physically Based Rendering (4th Ed.) — Surface Reflection](https://pbr-book.org/4ed/Radiometry%2C_Spectra%2C_and_Color/Surface_Reflection)：BRDF 与方向相关表面反射积分。
- [Edmund Optics — System Throughput, f/#, and Numerical Aperture](https://www.edmundoptics.com/knowledge-center/application-notes/imaging/lens-iris-aperture-setting/)：入瞳、F-number 与光通量。
- [Edmund Optics — The Airy Disk and Diffraction Limit](https://www.edmundoptics.com/knowledge-center/application-notes/imaging/limitations-on-resolution-and-contrast-the-airy-disk/)：圆孔衍射与像点尺度。
- [Edmund Optics — Introduction to Modulation Transfer Function](https://www.edmundoptics.com/knowledge-center/application-notes/optics/introduction-to-modulation-transfer-function/)：正弦调制度、空间频率与 MTF。
- [Edmund Optics — MTF Curves and Lens Performance](https://www.edmundoptics.com/knowledge-center/application-notes/imaging/mtf-curves-and-lens-performance/)：镜头 MTF 曲线读图与条件。
- [Edmund Optics — Relative Illumination, Roll-Off, and Vignetting](https://www.edmundoptics.in/knowledge-center/application-notes/imaging/sensor-relative-illumination-roll-off-and-vignetting/)：离轴光线、渐晕与相对照度滚降。
- [Edmund Optics — Sensors and Lenses & Resolution Testing](https://www.edmundoptics.com/knowledge-center/application-notes/imaging/resolution-and-mtf-testing/)：光学传递、传感器采样匹配与 SFR 整机测试。
- [Edmund Optics — Polarizer Selection Guide](https://www.edmundoptics.com/knowledge-center/application-notes/optics/polarizer-selection-guide/)：工业偏振选型与眩光抑制。
- [Thorlabs — Optical Microscopy](https://www.thorlabs.com/images/tabimages/MTN015225_A-CN02.pdf)：荧光激发与发射原理。

## 2. 红外热成像、硅吸收与量子效率（Module 01 & 附件 01）
- [Hamamatsu — Si Photodiodes Technical Note](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/si_pd_kspd9001e.pdf)：硅光电二极管吸收深度、带隙与响应度。
- [FLIR — LWIR Microbolometer & Window Materials](https://oem.flir.com/en-150/support/support-center/knowledge-base/what-material-is-used-for-the-sensor-windows-of-flirs-uncooled-cameras-does-the-window-have-an-anti-reflection-ar-coating-can-these-cameras-image-below-8/)：8–14 μm 非制冷热像仪波段与窗口材料。
- [FLIR — Infrared Camera Accuracy and Uncertainty](https://www.flir.com/en-ca/discover/rd-science/infrared-camera-accuracy-and-uncertainty-in-plain-language/)：红外辐射测温标定条件与发射率误差。
- [Edmund Optics — Mounted Infrared Filters](https://www.edmundoptics.com/f/mounted-infrared-ir-filters/11720/)：IR-cut 与 IR-pass 滤光曲线特性。
- [Basler — a2A2048-37gcPRO 文档](https://zh.docs.baslerweb.com/a2a2048-37gcpro)：工业彩色相机 IR-cut 与光谱响应示例。

## 3. CMOS 传感器架构与 EMVA 1288 标定（附件 02）
- [EMVA 1288 Release 4.0 Linear](https://www.emva.org/wp-content/uploads/EMVA1288Linear_4.0Release.pdf)：工业相机与图像传感器线性响应、PTC、QE、DSNU/PRNU 与 SNR 国际标准。
- [Janesick, J. R. — *Photon Transfer* (SPIE Press)](https://spie.org/publications/book/725073)：光子转移曲线（PTC）定量测量经典专著。
- [Nakamura, J. (Ed.) — *Image Sensors and Signal Processing for Digital Still Cameras*](https://www.routledge.com/Image-Sensors-and-Signal-Processing-for-Digital-Still-Cameras/Nakamura/p/book/9780849335457)：3T/4T 像素、CDS、列级 ADC 与 FPN 系统专著。
- [Fossum, E. R. & Hondongwa, D. B. (2014) — "A Review of the Pinned Photodiode for CCD and CMOS Image Sensors", *IEEE JEDS*](https://ieeexplore.ieee.org/document/6783952)：PPD 电荷转移、暗电流抑制与读出机理综述。

## 4. RAW 格式规范与 Bayer CFA 采样（附件 03 & 附件 04）
- [Adobe DNG Specification v1.7.1.0](https://helpx.adobe.com/content/dam/help/en/photoshop/pdf/dng_spec_1_7_1_0.pdf)：DNG IFD 标签、`BlackLevel`、`LinearizationTable`、`ColorMatrix` 与 `NoiseProfile` 标准。
- [EMVA GenICam PFNC (Pixel Format Naming Convention)](https://www.emva.org/standards-technology/genicam/genicam-downloads/)：工业相机标准像素打包命名与位序规范。
- [MIPI Alliance Camera Serial Interface 2 (CSI-2)](https://www.mipi.org/specifications/csi-2)：嵌入式 RAW8/10/12/14 打包字节流格式。
- [LibRaw Official Documentation](https://www.libraw.org/docs)：私有 RAW 解码接口与边界条件。
- [Alleys, D., Süsstrunk, S., & Hérault, J. (2005) — "Linear Demosaicing Inspired by the Human Visual System", *IEEE TIP*](https://infoscience.epfl.ch/record/54911)：Bayer CFA 2D 傅里叶频谱调制与混叠理论。
- [Sony Polarization Image Sensor Technology (Polarsens)](https://www.sony-semicon.com/en/technology/industry/polarization.html)：片上 DoFP 四向偏振阵列与 Stokes 计算架构。
