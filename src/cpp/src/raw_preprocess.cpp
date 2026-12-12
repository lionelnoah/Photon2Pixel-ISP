#include "p2p/raw_stage1.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>

namespace p2p {

std::vector<float> apply_blc(
    const uint16_t* raw,
    int height,
    int width,
    const float black_level[4],
    bool clip_zero) {
    if (raw == nullptr || height <= 0 || width <= 0) {
        throw std::invalid_argument("Invalid raw buffer for BLC");
    }
    std::vector<float> out(static_cast<std::size_t>(height) * width);
    for (int r = 0; r < height; ++r) {
        const int r_par = r & 1;
        for (int c = 0; c < width; ++c) {
            const int idx = (r_par << 1) | (c & 1);
            const std::size_t pos = static_cast<std::size_t>(r) * width + c;
            float val = static_cast<float>(raw[pos]) - black_level[idx];
            if (clip_zero && val < 0.0f) {
                val = 0.0f;
            }
            out[pos] = val;
        }
    }
    return out;
}

std::vector<float> pwl_decompand(
    const float* companded,
    std::size_t count,
    const std::vector<PwlKnot>& knots) {
    if (companded == nullptr || knots.size() < 2) {
        throw std::invalid_argument("Invalid arguments for PWL decompanding");
    }
    for (std::size_t k = 1; k < knots.size(); ++k) {
        if (knots[k].companded <= knots[k - 1].companded) {
            throw std::invalid_argument("PWL companded knots must be strictly increasing");
        }
    }

    std::vector<float> out(count);
    for (std::size_t i = 0; i < count; ++i) {
        const float x = companded[i];
        if (x <= knots.front().companded) {
            out[i] = knots.front().linear;
            continue;
        }
        if (x >= knots.back().companded) {
            out[i] = knots.back().linear;
            continue;
        }
        // Piecewise linear segment lookup
        for (std::size_t k = 1; k < knots.size(); ++k) {
            if (x <= knots[k].companded) {
                const float x0 = knots[k - 1].companded;
                const float x1 = knots[k].companded;
                const float y0 = knots[k - 1].linear;
                const float y1 = knots[k].linear;
                out[i] = y0 + (y1 - y0) * ((x - x0) / (x1 - x0));
                break;
            }
        }
    }
    return out;
}

namespace {
inline int reflect_index(int idx, int limit) {
    if (limit <= 1) {
        return 0;
    }
    while (idx < 0 || idx >= limit) {
        if (idx < 0) {
            idx = -idx;
        }
        if (idx >= limit) {
            idx = 2 * limit - 2 - idx;
        }
    }
    return idx;
}
} // namespace

std::vector<float> apply_dpc(
    const float* raw,
    int height,
    int width,
    float threshold_ratio,
    float min_abs_diff) {
    if (raw == nullptr || height <= 0 || width <= 0) {
        throw std::invalid_argument("Invalid raw buffer for DPC");
    }
    std::vector<float> out(raw, raw + static_cast<std::size_t>(height) * width);

    for (int r = 0; r < height; ++r) {
        const int ru = reflect_index(r - 2, height);
        const int rd = reflect_index(r + 2, height);
        for (int c = 0; c < width; ++c) {
            const int cl = reflect_index(c - 2, width);
            const int cr = reflect_index(c + 2, width);

            std::array<float, 4> nb = {
                raw[static_cast<std::size_t>(ru) * width + c],
                raw[static_cast<std::size_t>(rd) * width + c],
                raw[static_cast<std::size_t>(r) * width + cl],
                raw[static_cast<std::size_t>(r) * width + cr],
            };
            std::sort(nb.begin(), nb.end());
            const float n_min = nb[0];
            const float n_max = nb[3];
            const float med = 0.5f * (nb[1] + nb[2]);
            const float span = std::max(n_max - n_min, min_abs_diff);
            const float thresh = threshold_ratio * span + min_abs_diff;

            const std::size_t pos = static_cast<std::size_t>(r) * width + c;
            const float center = raw[pos];
            if ((center - n_max) > thresh || (n_min - center) > thresh) {
                out[pos] = med;
            }
        }
    }
    return out;
}

ChannelStats compute_ptc_pair_stats(
    const float* frame_a,
    const float* frame_b,
    int height,
    int width) {
    if (frame_a == nullptr || frame_b == nullptr || height < 2 || width < 2) {
        throw std::invalid_argument("Invalid frames for PTC pair stats");
    }

    double sum[4] = {0.0, 0.0, 0.0, 0.0};
    double diff_sum[4] = {0.0, 0.0, 0.0, 0.0};
    double diff_sq_sum[4] = {0.0, 0.0, 0.0, 0.0};
    std::size_t count[4] = {0, 0, 0, 0};

    for (int r = 0; r < height; ++r) {
        const int r_par = r & 1;
        for (int c = 0; c < width; ++c) {
            const int ch = (r_par << 1) | (c & 1);
            const std::size_t pos = static_cast<std::size_t>(r) * width + c;
            const double a = static_cast<double>(frame_a[pos]);
            const double b = static_cast<double>(frame_b[pos]);
            const double d = a - b;
            sum[ch] += 0.5 * (a + b);
            diff_sum[ch] += d;
            diff_sq_sum[ch] += d * d;
            ++count[ch];
        }
    }

    ChannelStats stats;
    for (int ch = 0; ch < 4; ++ch) {
        const double n = static_cast<double>(count[ch]);
        stats.mean[ch] = sum[ch] / n;
        const double diff_mean = diff_sum[ch] / n;
        const double diff_var = (diff_sq_sum[ch] - n * diff_mean * diff_mean) / std::max(1.0, n - 1.0);
        // Temporal single-frame variance is half the two-frame difference variance
        stats.var[ch] = 0.5 * diff_var;
    }
    return stats;
}

} // namespace p2p
