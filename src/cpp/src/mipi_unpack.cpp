#include "p2p/raw_stage1.hpp"

#include <stdexcept>

namespace p2p {

std::vector<uint16_t> unpack_mipi_raw10(
    const uint8_t* src,
    int height,
    int width,
    int stride_bytes) {
    if (src == nullptr || height <= 0 || width <= 0 || (width % 4) != 0) {
        throw std::invalid_argument("Invalid dimensions for MIPI RAW10 unpack");
    }
    const int min_row_bytes = (width * 10) / 8;
    const int stride = (stride_bytes == 0) ? min_row_bytes : stride_bytes;
    if (stride < min_row_bytes) {
        throw std::invalid_argument("stride_bytes smaller than minimum packed row size");
    }

    std::vector<uint16_t> dst(static_cast<std::size_t>(height) * width);
    const int groups = width / 4;

    for (int r = 0; r < height; ++r) {
        const uint8_t* row_src = src + static_cast<std::size_t>(r) * stride;
        uint16_t* row_dst = dst.data() + static_cast<std::size_t>(r) * width;
        for (int g = 0; g < groups; ++g) {
            const uint8_t b0 = row_src[g * 5 + 0];
            const uint8_t b1 = row_src[g * 5 + 1];
            const uint8_t b2 = row_src[g * 5 + 2];
            const uint8_t b3 = row_src[g * 5 + 3];
            const uint8_t lo = row_src[g * 5 + 4];

            row_dst[g * 4 + 0] = static_cast<uint16_t>((b0 << 2) | ((lo >> 0) & 0x03));
            row_dst[g * 4 + 1] = static_cast<uint16_t>((b1 << 2) | ((lo >> 2) & 0x03));
            row_dst[g * 4 + 2] = static_cast<uint16_t>((b2 << 2) | ((lo >> 4) & 0x03));
            row_dst[g * 4 + 3] = static_cast<uint16_t>((b3 << 2) | ((lo >> 6) & 0x03));
        }
    }
    return dst;
}

std::vector<uint8_t> pack_mipi_raw10(
    const uint16_t* src,
    int height,
    int width,
    int stride_bytes) {
    if (src == nullptr || height <= 0 || width <= 0 || (width % 4) != 0) {
        throw std::invalid_argument("Invalid dimensions for MIPI RAW10 pack");
    }
    const int min_row_bytes = (width * 10) / 8;
    const int stride = (stride_bytes == 0) ? min_row_bytes : stride_bytes;
    if (stride < min_row_bytes) {
        throw std::invalid_argument("stride_bytes smaller than minimum packed row size");
    }

    std::vector<uint8_t> dst(static_cast<std::size_t>(height) * stride, 0);
    const int groups = width / 4;

    for (int r = 0; r < height; ++r) {
        const uint16_t* row_src = src + static_cast<std::size_t>(r) * width;
        uint8_t* row_dst = dst.data() + static_cast<std::size_t>(r) * stride;
        for (int g = 0; g < groups; ++g) {
            const uint16_t p0 = row_src[g * 4 + 0] & 0x03FF;
            const uint16_t p1 = row_src[g * 4 + 1] & 0x03FF;
            const uint16_t p2 = row_src[g * 4 + 2] & 0x03FF;
            const uint16_t p3 = row_src[g * 4 + 3] & 0x03FF;

            row_dst[g * 5 + 0] = static_cast<uint8_t>(p0 >> 2);
            row_dst[g * 5 + 1] = static_cast<uint8_t>(p1 >> 2);
            row_dst[g * 5 + 2] = static_cast<uint8_t>(p2 >> 2);
            row_dst[g * 5 + 3] = static_cast<uint8_t>(p3 >> 2);
            row_dst[g * 5 + 4] = static_cast<uint8_t>(
                ((p0 & 0x03) << 0) |
                ((p1 & 0x03) << 2) |
                ((p2 & 0x03) << 4) |
                ((p3 & 0x03) << 6));
        }
    }
    return dst;
}

std::vector<uint16_t> unpack_mipi_raw12(
    const uint8_t* src,
    int height,
    int width,
    int stride_bytes) {
    if (src == nullptr || height <= 0 || width <= 0 || (width % 2) != 0) {
        throw std::invalid_argument("Invalid dimensions for MIPI RAW12 unpack");
    }
    const int min_row_bytes = (width * 12) / 8;
    const int stride = (stride_bytes == 0) ? min_row_bytes : stride_bytes;
    if (stride < min_row_bytes) {
        throw std::invalid_argument("stride_bytes smaller than minimum packed row size");
    }

    std::vector<uint16_t> dst(static_cast<std::size_t>(height) * width);
    const int pairs = width / 2;

    for (int r = 0; r < height; ++r) {
        const uint8_t* row_src = src + static_cast<std::size_t>(r) * stride;
        uint16_t* row_dst = dst.data() + static_cast<std::size_t>(r) * width;
        for (int p = 0; p < pairs; ++p) {
            const uint8_t b0 = row_src[p * 3 + 0];
            const uint8_t b1 = row_src[p * 3 + 1];
            const uint8_t lo = row_src[p * 3 + 2];

            row_dst[p * 2 + 0] = static_cast<uint16_t>((b0 << 4) | (lo & 0x0F));
            row_dst[p * 2 + 1] = static_cast<uint16_t>((b1 << 4) | ((lo >> 4) & 0x0F));
        }
    }
    return dst;
}

std::vector<uint8_t> pack_mipi_raw12(
    const uint16_t* src,
    int height,
    int width,
    int stride_bytes) {
    if (src == nullptr || height <= 0 || width <= 0 || (width % 2) != 0) {
        throw std::invalid_argument("Invalid dimensions for MIPI RAW12 pack");
    }
    const int min_row_bytes = (width * 12) / 8;
    const int stride = (stride_bytes == 0) ? min_row_bytes : stride_bytes;
    if (stride < min_row_bytes) {
        throw std::invalid_argument("stride_bytes smaller than minimum packed row size");
    }

    std::vector<uint8_t> dst(static_cast<std::size_t>(height) * stride, 0);
    const int pairs = width / 2;

    for (int r = 0; r < height; ++r) {
        const uint16_t* row_src = src + static_cast<std::size_t>(r) * width;
        uint8_t* row_dst = dst.data() + static_cast<std::size_t>(r) * stride;
        for (int p = 0; p < pairs; ++p) {
            const uint16_t p0 = row_src[p * 2 + 0] & 0x0FFF;
            const uint16_t p1 = row_src[p * 2 + 1] & 0x0FFF;

            row_dst[p * 3 + 0] = static_cast<uint8_t>(p0 >> 4);
            row_dst[p * 3 + 1] = static_cast<uint8_t>(p1 >> 4);
            row_dst[p * 3 + 2] = static_cast<uint8_t>((p0 & 0x0F) | ((p1 & 0x0F) << 4));
        }
    }
    return dst;
}

} // namespace p2p
