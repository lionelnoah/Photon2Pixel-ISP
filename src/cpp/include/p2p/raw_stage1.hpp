#pragma once

#include "p2p/raw_types.hpp"

#include <cstddef>
#include <cstdint>
#include <vector>

namespace p2p {

// Unpack / pack MIPI CSI-2 RAW10 (4 pixels -> 5 bytes). stride_bytes == 0 uses minimal row size.
std::vector<uint16_t> unpack_mipi_raw10(
    const uint8_t* src,
    int height,
    int width,
    int stride_bytes = 0);

std::vector<uint8_t> pack_mipi_raw10(
    const uint16_t* src,
    int height,
    int width,
    int stride_bytes = 0);

// Unpack / pack MIPI CSI-2 RAW12 (2 pixels -> 3 bytes). stride_bytes == 0 uses minimal row size.
std::vector<uint16_t> unpack_mipi_raw12(
    const uint8_t* src,
    int height,
    int width,
    int stride_bytes = 0);

std::vector<uint8_t> pack_mipi_raw12(
    const uint16_t* src,
    int height,
    int width,
    int stride_bytes = 0);

// Subtract 2x2 black levels (TL, TR, BL, BR) preserving signed float noise when clip_zero == false.
std::vector<float> apply_blc(
    const uint16_t* raw,
    int height,
    int width,
    const float black_level[4],
    bool clip_zero = false);

// Piecewise-linear (PWL) decompanding from companded RAW domain back to linear photon domain.
std::vector<float> pwl_decompand(
    const float* companded,
    std::size_t count,
    const std::vector<PwlKnot>& knots);

// Dynamic defect pixel correction strictly over same-color Bayer neighbors (stride 2).
std::vector<float> apply_dpc(
    const float* raw,
    int height,
    int width,
    float threshold_ratio = 0.4f,
    float min_abs_diff = 20.0f);

// Compute 2x2 sub-channel spatial means and two-frame differential temporal variances (EMVA 1288).
ChannelStats compute_ptc_pair_stats(
    const float* frame_a,
    const float* frame_b,
    int height,
    int width);

} // namespace p2p
