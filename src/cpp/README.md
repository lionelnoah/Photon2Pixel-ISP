# Stage 1 C++17 底层 RAW 算子库

面向嵌入式与工程 ISP 前端的无重依赖 C++17 静态库（`p2p_stage1`），覆盖 `附件 03` 与 `附件 02` 中的核心字节级/像素级预处理算子。

## 包含组件

- `include/p2p/raw_types.hpp`：Bayer 相位、打包格式枚举、PWL 拐点与统计结构定义
- `include/p2p/raw_stage1.hpp`：公开接口声明
- `src/mipi_unpack.cpp`：MIPI CSI-2 `RAW10`（4 px / 5 Bytes）与 `RAW12`（2 px / 3 Bytes）打包与解包（支持自定义行跨度 `stride_bytes`）
- `src/raw_preprocess.cpp`：分通道 BLC 黑电平扣减（默认保留有符号浮点噪声尾部）、PWL 分段线性反压扩、同色通道邻域 DPC 坏点修复、EMVA 1288 双帧差分 PTC 均值与时间方差统计
- `tests/test_stage1_raw.cpp`：Bit-exact 打包解包往返校验与预处理单元测试

## 构建与测试

```bash
cmake -S src/cpp -B src/cpp/build
cmake --build src/cpp/build
ctest --test-dir src/cpp/build --output-on-failure
```
