#include "p2p/raw_stage1.hpp"

#include <cassert>
#include <cmath>
#include <iostream>
#include <vector>

int main() {
    using namespace p2p;

    // 1. MIPI RAW10 pack/unpack bit-exact roundtrip with stride padding
    {
        const int h = 8, w = 16, stride = 32; // min = 20 bytes
        std::vector<uint16_t> img(h * w);
        for (int i = 0; i < h * w; ++i) {
            img[i] = static_cast<uint16_t>((i * 73) & 0x03FF);
        }
        auto packed = pack_mipi_raw10(img.data(), h, w, stride);
        assert(packed.size() == static_cast<std::size_t>(h * stride));
        auto unpacked = unpack_mipi_raw10(packed.data(), h, w, stride);
        assert(unpacked == img);
    }

    // 2. MIPI RAW12 pack/unpack bit-exact roundtrip with stride padding
    {
        const int h = 6, w = 14, stride = 32; // min = 21 bytes
        std::vector<uint16_t> img(h * w);
        for (int i = 0; i < h * w; ++i) {
            img[i] = static_cast<uint16_t>((i * 211) & 0x0FFF);
        }
        auto packed = pack_mipi_raw12(img.data(), h, w, stride);
        assert(packed.size() == static_cast<std::size_t>(h * stride));
        auto unpacked = unpack_mipi_raw12(packed.data(), h, w, stride);
        assert(unpacked == img);
    }

    // 3. BLC signed preservation vs zero-clipping
    {
        std::vector<uint16_t> raw = {62, 66, 63, 65}; // mean == 64.0 around black level
        float bl[4] = {64.0f, 64.0f, 64.0f, 64.0f};
        auto blc_signed = apply_blc(raw.data(), 2, 2, bl, false);
        assert(std::fabs((blc_signed[0] + blc_signed[1] + blc_signed[2] + blc_signed[3]) / 4.0f) < 1e-5f);
        auto blc_clipped = apply_blc(raw.data(), 2, 2, bl, true);
        assert(blc_clipped[0] == 0.0f && blc_clipped[1] == 2.0f);
    }

    // 4. PWL decompanding
    {
        std::vector<PwlKnot> knots = {{0.0f, 0.0f}, {1024.0f, 1024.0f}, {2048.0f, 5120.0f}};
        std::vector<float> comp = {512.0f, 1536.0f};
        auto lin = pwl_decompand(comp.data(), comp.size(), knots);
        assert(std::fabs(lin[0] - 512.0f) < 1e-4f);
        assert(std::fabs(lin[1] - 3072.0f) < 1e-4f);
    }

    // 5. Same-color-channel DPC
    {
        std::vector<float> raw(8 * 8, 120.0f);
        raw[4 * 8 + 4] = 3500.0f; // hot pixel
        auto fixed = apply_dpc(raw.data(), 8, 8);
        assert(std::fabs(fixed[4 * 8 + 4] - 120.0f) < 1e-4f);
    }

    // 6. Dual-frame PTC pair stats
    {
        std::vector<float> fa(4 * 4, 100.0f);
        std::vector<float> fb(4 * 4, 100.0f);
        fa[0] = 102.0f; // diff = +2 on channel 0 -> sample variance across 4 pixels of ch0
        auto st = compute_ptc_pair_stats(fa.data(), fb.data(), 4, 4);
        assert(std::fabs(st.mean[0] - 100.25) < 1e-6);
        assert(st.var[0] > 0.0);
        assert(std::fabs(st.var[1]) < 1e-9);
    }

    std::cout << "All Stage 1 C++ RAW tests passed!\n";
    return 0;
}
