#pragma once

#include <cstdint>
#include <utility>
#include <vector>

namespace p2p {

enum class BayerPattern {
    RGGB = 0,
    BGGR = 1,
    GRBG = 2,
    GBRG = 3
};

enum class RawPacking {
    Unpacked16LSB = 0,
    MipiRaw10 = 1,
    MipiRaw12 = 2
};

struct PwlKnot {
    float companded;
    float linear;
};

struct ChannelStats {
    double mean[4] = {0.0, 0.0, 0.0, 0.0}; // TopLeft, TopRight, BottomLeft, BottomRight
    double var[4]  = {0.0, 0.0, 0.0, 0.0};
};

} // namespace p2p
