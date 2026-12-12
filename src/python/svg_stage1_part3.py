"""Stage 1 bilingual educational SVGs — Part 3 (Attachments 02–04: CMOS, RAW, Bayer CFA, #21–#32)."""

from __future__ import annotations

import base64
import math
from pathlib import Path

import cv2
import numpy as np

from stage1_cfa import compute_2d_spectrum_db, generate_zone_plate_rgb, mosaic_image
from stage1_sensor import SensorParams, analyze_ptc_pairs, simulate_ptc_dataset
from svg_helpers import (
    MONO_STACK,
    draw_axes,
    draw_panel,
    esc,
    map_x,
    map_y,
    polyline_points,
    svg_header,
)


def gen_02_pixel_4t_ppd_cds_well(assets_dir: Path) -> None:
    """#21: 4T PPD potential well 'water dam' transfer & True CDS removing kTC reset noise."""
    w, h = 920, 450
    parts = svg_header(
        w,
        h,
        "第七站微观奇迹：4T PPD 势阱电荷转移与 True CDS（真相关双采样）消 kTC 噪声",
        "用“水坝倒水 + 先量空桶随机底数再量倒水后总额做减法”，直观看懂 CMOS 为何能把读出噪声压到 1–3 e⁻",
    )

    # Top row: 4-step potential well bucket diagram
    draw_panel(parts, 24, 62, 872, 224, "A. 4T PPD 像素工作四步曲：势阱电荷完全转移与相关双采样差分", "#4f46e5", "#f8fafc", "#4338ca")
    steps = [
        (40, "① 积分期：PPD 攒电子", "TG 闸门关闭\n光生电子乖乖存进 PPD 深井", True, False, False, "#f59e0b"),
        (254, "② 复位 FD：留随机 kTC 水位", "RST 断开产生随机 kTC 偏置\n立即采样记住基准 V_rst", True, True, False, "#e11d48"),
        (468, "③ TG 开闸：电荷完全倒进 FD", "TG 拉高，PPD 电子全滑入 FD\nFD 节点电压随 N_e·q/C_FD 下降", False, True, True, "#0891b2"),
        (682, "④ 差分相减：kTC 完美抵消！", "立即采样 V_sig\n(V_sig − V_rst) 仅剩真实光生信号！", False, True, True, "#059669"),
    ]
    for sx, stitle, sdesc, ppd_full, has_ktc, sig_in_fd, col in steps:
        parts.append(f'  <rect x="{sx}" y="94" width="198" height="176" rx="8" fill="#ffffff" stroke="{col}" stroke-width="1.6"/>')
        parts.append(f'  <text x="{sx+99}" y="114" text-anchor="middle" font-size="10.5" font-weight="800" fill="{col}">{esc(stitle)}</text>')
        # Well schematic: PPD box (left) | TG gate (middle) | FD box (right)
        parts.append(f'  <rect x="{sx+18}" y="132" width="58" height="62" rx="4" fill="#ecfdf5" stroke="#059669"/>')
        parts.append(f'  <text x="{sx+47}" y="208" text-anchor="middle" font-size="9.5" font-weight="700" fill="#065f46">PPD</text>')
        if ppd_full:
            parts.append(f'  <rect x="{sx+21}" y="160" width="52" height="31" rx="2" fill="#3b82f6" opacity="0.75"/>')
            parts.append(f'  <text x="{sx+47}" y="180" text-anchor="middle" font-size="9.5" font-weight="800" fill="#ffffff">N_e e⁻</text>')
        # TG gate
        tg_y = 148 if not sig_in_fd or "②" in stitle or "④" in stitle else 174
        parts.append(f'  <rect x="{sx+81}" y="{tg_y}" width="26" height="16" rx="3" fill="#f59e0b"/>')
        parts.append(f'  <text x="{sx+94}" y="{tg_y+11}" text-anchor="middle" font-size="8.5" font-weight="800" fill="#ffffff">TG</text>')
        if "③" in stitle:
            parts.append(f'  <line x1="{sx+74}" y1="168" x2="{sx+116}" y2="168" stroke="#0891b2" stroke-width="2" marker-end="url(#arr-cyan)"/>')
        # FD box
        parts.append(f'  <rect x="{sx+112}" y="132" width="66" height="62" rx="4" fill="#eef2ff" stroke="#4f46e5"/>')
        parts.append(f'  <text x="{sx+145}" y="208" text-anchor="middle" font-size="9.5" font-weight="700" fill="#4338ca">FD 节点</text>')
        if has_ktc:
            parts.append(f'  <rect x="{sx+115}" y="176" width="60" height="15" fill="#fda4af"/>')
            parts.append(f'  <text x="{sx+145}" y="187" text-anchor="middle" font-size="8.5" font-weight="700" fill="#be123c">kTC 偏置</text>')
        if sig_in_fd:
            parts.append(f'  <rect x="{sx+115}" y="144" width="60" height="30" fill="#3b82f6" opacity="0.8"/>')
            parts.append(f'  <text x="{sx+145}" y="163" text-anchor="middle" font-size="9" font-weight="800" fill="#ffffff">+ 光生 N_e</text>')

        for li, line in enumerate(sdesc.split("\n")):
            parts.append(f'  <text x="{sx+99}" y="{230 + li*16}" text-anchor="middle" font-size="9.5" fill="#334155">{esc(line)}</text>')

    # Bottom row: 3T APS vs 4T PPD vs 5T/8T GS comparison
    draw_panel(parts, 24, 300, 872, 130, "B. 像素家族三代演进对照：为何 4T PPD 是绝对主流，而工业高速需要 5T/8T 全局快门？", "#059669", "#ecfdf5", "#065f46")
    arch = [
        (40, "3T APS（RST+SF+SEL）", "无 TG 与独立存储：复位跨越整帧曝光\n只能做 DDS，留 ~28 e⁻ kTC 噪声", "#dc2626"),
        (324, "4T PPD（+ TG + 表面 p⁺ 钉扎）", "V_rst 与 V_sig 间隔仅微秒！True CDS\n消 kTC（1–3 e⁻），且钉扎层大幅降暗电流", "#059669"),
        (608, "5T / 8T 全局快门（增设 SD 遮光区）", "曝光结束全阵列同时把电荷锁入遮光 SD\n再逐行读出，彻底消灭果冻歪斜（谨防 PLS）", "#0891b2"),
    ]
    for ax, at, ad, col in arch:
        parts.append(f'  <rect x="{ax}" y="334" width="266" height="82" rx="8" fill="#ffffff" stroke="{col}" stroke-width="1.5"/>')
        parts.append(f'  <text x="{ax+133}" y="354" text-anchor="middle" font-size="10.5" font-weight="800" fill="{col}">{esc(at)}</text>')
        for li, line in enumerate(ad.split("\n")):
            parts.append(f'  <text x="{ax+133}" y="{378 + li*18}" text-anchor="middle" font-size="9.5" fill="#1e293b">{esc(line)}</text>')

    parts.append("</svg>")
    (assets_dir / "02_pixel_4t_ppd_cds_well.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_02_fsi_bsi_stacked_dti(assets_dir: Path) -> None:
    """#22: FSI vs BSI vs 3D Stacked + DTI deep trench isolation + Blooming/PLS."""
    w, h = 920, 440
    parts = svg_header(
        w,
        h,
        "芯片工艺演进：FSI 前照式 → BSI 背照式 → 3D 堆叠 + DTI 深槽隔离防串扰",
        "两大工艺使命：让斜入射光子不再撞上金属布线井（高 QE），把光与电子“关在各自像素围墙里”（低串扰）",
    )

    # 3 Columns: FSI, BSI, 3D Stacked + DTI
    cols = [
        (24, "1. FSI 前照式（早期工艺）", "#d97706", "#fffbeb"),
        (322, "2. BSI 背照式（翻转减薄）", "#0891b2", "#ecfeff"),
        (620, "3. 3D Stacked 堆叠 + DTI 隔离墙", "#4f46e5", "#eef2ff"),
    ]
    for cx, title, col, bg in cols:
        draw_panel(parts, cx, 62, 276, 266, title, col, bg, col)
        # Microlens + CFA
        parts.append(f'  <path d="M {cx+54} 118 Q {cx+94} 96 {cx+134} 118 Z" fill="#c7d2fe" stroke="#4f46e5"/>')
        parts.append(f'  <path d="M {cx+142} 118 Q {cx+182} 96 {cx+222} 118 Z" fill="#c7d2fe" stroke="#4f46e5"/>')
        parts.append(f'  <rect x="{cx+54}" y="118" width="80" height="16" fill="#86efac" stroke="#16a34a"/>')
        parts.append(f'  <rect x="{cx+142}" y="118" width="80" height="16" fill="#fca5a5" stroke="#dc2626"/>')
        parts.append(f'  <text x="{cx+94}" y="130" text-anchor="middle" font-size="9" font-weight="700" fill="#065f46">G CFA</text>')
        parts.append(f'  <text x="{cx+182}" y="130" text-anchor="middle" font-size="9" font-weight="700" fill="#991b1b">R CFA</text>')

        if "FSI" in title:
            # Metal wires blocking light!
            parts.append(f'  <rect x="{cx+46}" y="142" width="184" height="58" fill="#f1f5f9" stroke="#94a3b8"/>')
            for mx in (cx + 52, cx + 126, cx + 200):
                parts.append(f'  <rect x="{mx}" y="148" width="22" height="12" fill="#f59e0b" stroke="#b45309"/>')
                parts.append(f'  <rect x="{mx+4}" y="172" width="20" height="12" fill="#f59e0b" stroke="#b45309"/>')
            parts.append(f'  <text x="{cx+138}" y="167" text-anchor="middle" font-size="9.5" font-weight="800" fill="#b45309">金属布线遮挡大斜角光!</text>')
            parts.append(f'  <rect x="{cx+46}" y="200" width="184" height="62" fill="#d1fae5" stroke="#059669"/>')
            parts.append(f'  <text x="{cx+138}" y="234" text-anchor="middle" font-size="10" font-weight="700" fill="#065f46">深埋底部的硅光电二极管</text>')
            parts.append(f'  <text x="{cx+138}" y="294" text-anchor="middle" font-size="10" fill="#334155">斜光线在深井撞金属反弹 →</text>')
            parts.append(f'  <text x="{cx+138}" y="311" text-anchor="middle" font-size="10" font-weight="700" fill="#dc2626">暗角严重、边缘 QE 低</text>')
        elif "BSI" in title:
            parts.append(f'  <rect x="{cx+46}" y="138" width="184" height="72" fill="#d1fae5" stroke="#059669"/>')
            parts.append(f'  <text x="{cx+138}" y="172" text-anchor="middle" font-size="10" font-weight="800" fill="#065f46">减薄硅晶圆（直面来光!）</text>')
            # Oblique red ray leaking into neighbor
            parts.append(f'  <line x1="{cx+115}" y1="138" x2="{cx+165}" y2="196" stroke="#dc2626" stroke-width="2" stroke-dasharray="3 2" marker-end="url(#arr-rose)"/>')
            parts.append(f'  <rect x="{cx+46}" y="210" width="184" height="48" fill="#f1f5f9" stroke="#94a3b8"/>')
            parts.append(f'  <text x="{cx+138}" y="238" text-anchor="middle" font-size="9.5" font-weight="700" fill="#475569">金属布线搬到背面去！</text>')
            parts.append(f'  <text x="{cx+138}" y="294" text-anchor="middle" font-size="10" fill="#0e7490">正面无遮挡，大 CRA 进光飙升</text>')
            parts.append(f'  <text x="{cx+138}" y="311" text-anchor="middle" font-size="10" font-weight="700" fill="#dc2626">但深红光斜穿仍可能串扰邻格</text>')
        else:
            parts.append(f'  <rect x="{cx+46}" y="138" width="184" height="62" fill="#d1fae5" stroke="#059669"/>')
            # DTI oxide trench wall!
            parts.append(f'  <rect x="{cx+134}" y="138" width="8" height="62" fill="#0f172a"/>')
            parts.append(f'  <text x="{cx+138}" y="174" text-anchor="middle" font-size="8.5" font-weight="800" fill="#ffffff" transform="rotate(-90 {cx+138} 174)">DTI</text>')
            parts.append(f'  <polyline fill="none" stroke="#dc2626" stroke-width="2" points="{cx+172},138 {cx+144},164 {cx+172},188"/>')
            parts.append(f'  <line x1="{cx+46}" y1="204" x2="{cx+230}" y2="204" stroke="#d97706" stroke-width="3" stroke-dasharray="6 3"/>')
            parts.append(f'  <text x="{cx+138}" y="217" text-anchor="middle" font-size="8.5" font-weight="800" fill="#b45309">Cu-Cu 混合键合层</text>')
            parts.append(f'  <rect x="{cx+46}" y="222" width="184" height="38" fill="#c7d2fe" stroke="#4f46e5"/>')
            parts.append(f'  <text x="{cx+138}" y="245" text-anchor="middle" font-size="9.5" font-weight="800" fill="#312e81">独立高速逻辑/ADC/DRAM 芯片</text>')
            parts.append(f'  <text x="{cx+138}" y="294" text-anchor="middle" font-size="10" fill="#4338ca">DTI 低折射壁全反射锁住光子/电子</text>')
            parts.append(f'  <text x="{cx+138}" y="311" text-anchor="middle" font-size="10" font-weight="700" fill="#059669">低色串扰 + 极速高帧率读出！</text>')

    # Bottom bar: Blooming & PLS
    draw_panel(parts, 24, 342, 872, 82, "非理想溢出与漏光防线：Blooming（满阱溢光）与 PLS（全局快门寄生漏光）", "#e11d48", "#fff1f2", "#be123c")
    parts.append('  <text x="42" y="386" font-size="10.5" fill="#1e293b"><tspan font-weight="800" fill="#be123c">• Blooming 溢光与防溢泄放：</tspan>强光溢出 FWC 若漫进邻格会形成刺眼大白斑/竖条，现代像素旁设 Anti-Blooming Drain 将多余电子安全放走。</text>')
    parts.append('  <text x="42" y="407" font-size="10.5" fill="#1e293b"><tspan font-weight="800" fill="#be123c">• PLS 寄生光灵敏度：</tspan>全局快门全阵转移进 SD 遮光节点后，在长达数毫秒的逐行读出期间，若强光斜射/深扩散渗入 SD（如 −80 dB），即在画面留下残影。</text>')

    parts.append("</svg>")
    (assets_dir / "02_fsi_bsi_stacked_dti.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_02_timing_schematic(assets_dir: Path) -> None:
    """#23 (Upgraded Bilingual): Rolling Shutter vs Global Shutter timing & strobe sync."""
    w, h = 860, 390
    parts = svg_header(
        w,
        h,
        "CMOS 快门时序：卷帘快门 Rolling（逐行错拍）vs 全局快门 Global（全阵同步 + 频闪触发）",
        "为何 100 Hz PWM 灯光会在手机画面上拉出横条带？为何工业飞拍需要 Trigger In 与 Strobe Out 精确对齐？",
    )

    draw_panel(parts, 24, 62, 396, 304, "卷帘快门 Rolling Shutter（4T 逐行依次曝光读出）", "#d97706", "#fffbeb", "#b45309")
    for r in range(5):
        y = 104 + r * 40
        x0 = 84 + r * 26
        parts.append(f'  <text x="38" y="{y+16}" font-size="10.5" font-weight="700" fill="#475569">第 {r} 行</text>')
        parts.append(f'  <rect x="{x0}" y="{y}" width="18" height="24" rx="3" fill="#94a3b8"/>')
        parts.append(f'  <rect x="{x0+20}" y="{y}" width="134" height="24" rx="3" fill="#fef3c7" stroke="#f59e0b"/>')
        parts.append(f'  <text x="{x0+87}" y="{y+16}" text-anchor="middle" font-size="10" font-weight="700" fill="#92400e">积分窗口 t_exp</text>')
        parts.append(f'  <rect x="{x0+156}" y="{y}" width="36" height="24" rx="3" fill="#059669"/>')
        parts.append(f'  <text x="{x0+174}" y="{y+16}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#ffffff">CDS</text>')
    parts.append('  <text x="222" y="324" text-anchor="middle" font-size="10.5" font-weight="700" fill="#b45309">相邻行错开 t_row：高速物体被斜拉（果冻 Jello）</text>')
    parts.append('  <text x="222" y="344" text-anchor="middle" font-size="10" fill="#475569">PWM/市电闪烁条带行周期 P_rows = 1 / (f_light · t_row)</text>')

    draw_panel(parts, 440, 62, 396, 304, "全局快门 Global Shutter（同步瞬间冻结 + 频闪打光）", "#0891b2", "#ecfeff", "#0e7490")
    for r in range(5):
        y = 104 + r * 40
        x0 = 498
        parts.append(f'  <text x="452" y="{y+16}" font-size="10.5" font-weight="700" fill="#475569">第 {r} 行</text>')
        parts.append(f'  <rect x="{x0}" y="{y}" width="120" height="24" rx="3" fill="#cffafe" stroke="#0284c7"/>')
        parts.append(f'  <text x="{x0+60}" y="{y+16}" text-anchor="middle" font-size="10" font-weight="700" fill="#0369a1">全体同步曝光</text>')
        x_rd = 628 + r * 26
        parts.append(f'  <rect x="{x_rd}" y="{y}" width="38" height="24" rx="3" fill="#4f46e5"/>')
        parts.append(f'  <text x="{x_rd+19}" y="{y+16}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#ffffff">读出</text>')
    parts.append('  <rect x="520" y="300" width="78" height="18" rx="4" fill="#e11d48"/>')
    parts.append('  <text x="559" y="313" text-anchor="middle" font-size="9.5" font-weight="800" fill="#ffffff">Strobe 脉冲灯</text>')
    parts.append('  <text x="638" y="344" text-anchor="middle" font-size="10" font-weight="700" fill="#0e7490">Trigger In 触发同步：无果冻斜倾（仍需控运动模糊）</text>')

    parts.append("</svg>")
    (assets_dir / "02_4t_ppd_timing_and_rs_gs.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_02_dcg_lofic_dol_pdaf(assets_dir: Path) -> None:
    """#24: Modern CMOS on-chip features: DCG/LOFIC, DOL-HDR timing boundary, and 3 PDAF pixel types."""
    w, h = 920, 470
    parts = svg_header(
        w,
        h,
        "现代 CMOS 三大片上硬件绝技：DCG/LOFIC 扩动态、DOL-HDR 时序与片上 PDAF 像素",
        "明晰硬件与算法的“软硬解耦边界”：Sensor 只管把光生电荷或视差无损打包进 RAW，对齐与对焦搜索交给下游 ISP",
    )

    # Panel A: DCG & LOFIC
    draw_panel(parts, 24, 62, 426, 198, "A. DCG（双转换增益开关）与 LOFIC（横向溢流积分电容）", "#4f46e5", "#eef2ff", "#4338ca")
    parts.append('  <rect x="40" y="96" width="186" height="90" rx="7" fill="#ffffff" stroke="#818cf8"/>')
    parts.append('  <text x="133" y="114" text-anchor="middle" font-size="10.5" font-weight="800" fill="#4338ca">HCG（开关断开 · 小 C_FD）</text>')
    parts.append('  <text x="133" y="134" text-anchor="middle" font-size="10" fill="#1e293b">1 个电子电压摆幅很大！</text>')
    parts.append('  <text x="133" y="152" text-anchor="middle" font-size="10" font-weight="700" fill="#059669">✓ 暗光压低读出噪声至 ~1.1 e⁻</text>')
    parts.append('  <text x="133" y="170" text-anchor="middle" font-size="10" fill="#dc2626">✗ 缺点：高光容易提早撞饱和</text>')

    parts.append('  <rect x="242" y="96" width="192" height="90" rx="7" fill="#ffffff" stroke="#0891b2"/>')
    parts.append('  <text x="338" y="114" text-anchor="middle" font-size="10.5" font-weight="800" fill="#0e7490">LCG（开关闭合并联 C_ext）</text>')
    parts.append('  <text x="338" y="134" text-anchor="middle" font-size="10" fill="#1e293b">水桶骤然变胖，电压爬得慢</text>')
    parts.append('  <text x="338" y="152" text-anchor="middle" font-size="10" font-weight="700" fill="#059669">✓ 容纳海量电子防高光死白</text>')
    parts.append('  <text x="338" y="170" text-anchor="middle" font-size="10" fill="#0e7490">LOFIC：更直接在旁接巨型电容</text>')

    parts.append('  <text x="237" y="212" text-anchor="middle" font-size="10.5" font-weight="800" fill="#4338ca">单帧双读出（iDCG / LOFIC）→ 单次曝光零运动鬼影突破 100–120 dB！</text>')
    parts.append('  <text x="237" y="232" text-anchor="middle" font-size="9.5" fill="#475569">物理公式矛盾根源：转换增益 CG = q / C_FD（灵敏度与容量天然跷跷板）</text>')

    # Panel B: DOL-HDR / Staggered HDR
    draw_panel(parts, 470, 62, 426, 198, "B. DOL-HDR / Staggered HDR：长短曝光交错输出边界", "#d97706", "#fffbeb", "#b45309")
    parts.append('  <rect x="492" y="102" width="240" height="22" rx="4" fill="#fef3c7" stroke="#f59e0b"/>')
    parts.append('  <text x="612" y="117" text-anchor="middle" font-size="10" font-weight="700" fill="#92400e">第 y 行：长曝光 t_L（拍暗部细节）</text>')
    parts.append('  <rect x="742" y="102" width="52" height="22" rx="4" fill="#4f46e5"/>')
    parts.append('  <text x="768" y="117" text-anchor="middle" font-size="9.5" font-weight="700" fill="#fff">读 L</text>')

    parts.append('  <rect x="752" y="136" width="56" height="22" rx="4" fill="#cffafe" stroke="#0891b2"/>')
    parts.append('  <text x="780" y="151" text-anchor="middle" font-size="10" font-weight="700" fill="#0e7490">短 t_S</text>')
    parts.append('  <rect x="814" y="136" width="52" height="22" rx="4" fill="#0891b2"/>')
    parts.append('  <text x="840" y="151" text-anchor="middle" font-size="9.5" font-weight="700" fill="#fff">读 S</text>')

    parts.append('  <text x="683" y="190" text-anchor="middle" font-size="10.5" font-weight="800" fill="#dc2626">⚠ 运动鬼影与频闪根源：t_L 与 t_S 起止时刻错开！</text>')
    parts.append('  <text x="683" y="212" text-anchor="middle" font-size="10" fill="#334155">MIPI 交错吐出 L/S 行流 → 如何做运动对齐、去鬼影</text>')
    parts.append('  <text x="683" y="230" text-anchor="middle" font-size="10" font-weight="700" fill="#b45309">与无接缝融合，属于下游「09 HDR」算法职责边界</text>')

    # Panel C: 3 PDAF Pixel Hardware Types
    draw_panel(parts, 24, 274, 872, 180, "C. 片上相位对焦（PDAF）三种硬件物理架构与对 RAW 画质的副作用", "#059669", "#ecfdf5", "#065f46")
    pdafs = [
        (40, "1. Shielded 掩膜像素（左右半遮金属）", "一半感光区被金属挡死以分左右光瞳\n→ 损失 ≥50% 光量！必须在 RAW 早期\n像“准坏点”一样插值抹平", "shield"),
        (324, "2. 2×1 OCL 共顶一颗大微透镜", "左右两相邻像素共享微透镜，几乎无损\n→ 边缘大 CRA 存在左右不对称增益差，\n需出厂标定 PD Gain Map 校准", "ocl"),
        (608, "3. Dual-PD 全像素双核（100% 像素切分）", "每个像素内部纵切 L/R 两个独立 PD！\n→ 暗光超稳；成像时 L+R 电荷相加\n不损画质，代价是面积与读出翻倍", "dual"),
    ]
    for px, pt, pd, kind in pdafs:
        parts.append(f'  <rect x="{px}" y="308" width="266" height="132" rx="8" fill="#ffffff" stroke="#10b981"/>')
        parts.append(f'  <text x="{px+133}" y="326" text-anchor="middle" font-size="10.5" font-weight="800" fill="#065f46">{esc(pt)}</text>')
        # Mini lens + PD icon
        parts.append(f'  <path d="M {px+95} 348 Q {px+133} 330 {px+171} 348 Z" fill="#c7d2fe" stroke="#4f46e5"/>')
        if kind == "shield":
            parts.append(f'  <rect x="{px+97}" y="350" width="36" height="6" fill="#0f172a"/>')
            parts.append(f'  <rect x="{px+97}" y="358" width="72" height="18" fill="#a7f3d0" stroke="#059669"/>')
        elif kind == "ocl":
            parts.append(f'  <rect x="{px+97}" y="352" width="34" height="22" fill="#a7f3d0" stroke="#059669"/>')
            parts.append(f'  <rect x="{px+135}" y="352" width="34" height="22" fill="#a7f3d0" stroke="#059669"/>')
        else:
            parts.append(f'  <rect x="{px+97}" y="352" width="35" height="22" fill="#6ee7b7" stroke="#059669"/>')
            parts.append(f'  <rect x="{px+134}" y="352" width="35" height="22" fill="#6ee7b7" stroke="#059669"/>')
            parts.append(f'  <line x1="{px+133}" y1="352" x2="{px+133}" y2="374" stroke="#0f172a" stroke-width="2"/>')
        for li, line in enumerate(pd.split("\n")):
            parts.append(f'  <text x="{px+133}" y="{394 + li*15}" text-anchor="middle" font-size="9.5" fill="#334155">{esc(line)}</text>')

    parts.append("</svg>")
    (assets_dir / "02_dcg_lofic_dol_pdaf.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_02_adc_and_noise_sources(assets_dir: Path) -> None:
    """#25: Column-parallel ADC (Single-Slope vs SAR) & deep sensor noise taxonomy."""
    w, h = 920, 440
    parts = svg_header(
        w,
        h,
        "列并行读出 ADC 权衡与传感器深层噪声家族解剖",
        "理解为何消费级主推 Single-Slope、高速工业机选 SAR，以及热噪声、RTS 闪烁点、行列条纹与 PRNU 天花板",
    )

    draw_panel(parts, 24, 62, 412, 356, "A. 列并行 ADC 架构权衡与 CDS vs DDS", "#4f46e5", "#eef2ff", "#4338ca")
    parts.append('  <rect x="40" y="98" width="380" height="106" rx="7" fill="#ffffff" stroke="#818cf8"/>')
    parts.append('  <text x="230" y="118" text-anchor="middle" font-size="11" font-weight="800" fill="#4338ca">1. Single-Slope 单斜率 ADC（消费/手机主流）</text>')
    parts.append('  <text x="54" y="138" font-size="10" fill="#1e293b">• 全芯共用一个斜坡电压 Ramp + 每列 1 颗极简比较器+计数器</text>')
    parts.append('  <text x="54" y="156" font-size="10" fill="#059669">✓ 面积超小、列间一致性好、极少竖直列条纹</text>')
    parts.append('  <text x="54" y="174" font-size="10" fill="#dc2626">✗ 耗时按 2^b 翻倍：14-bit 比 10-bit 计数周期暴涨 16 倍！</text>')

    parts.append('  <rect x="40" y="216" width="380" height="102" rx="7" fill="#ffffff" stroke="#0891b2"/>')
    parts.append('  <text x="230" y="236" text-anchor="middle" font-size="11" font-weight="800" fill="#0e7490">2. SAR / Cyclic 逐次逼近 ADC（高速工业首选）</text>')
    parts.append('  <text x="54" y="256" font-size="10" fill="#1e293b">• 二分猜数字：b 位仅需 O(b) 个时钟节拍，帧率极高</text>')
    parts.append('  <text x="54" y="274" font-size="10" fill="#dc2626">✗ 每列需电容阵列占面积大，列电容失配易引入竖向 Column FPN</text>')
    parts.append('  <text x="54" y="294" font-size="10" font-weight="700" fill="#4338ca">• CDS 消当帧 kTC 随机复位 ｜ DDS 仅扣固定静态偏置！</text>')

    parts.append('  <text x="230" y="346" text-anchor="middle" font-size="10" font-weight="700" fill="#334155">💡 列并行读出：整行千列同步进 ADC，</text>')
    parts.append('  <text x="230" y="366" text-anchor="middle" font-size="10" fill="#475569">只要某列放大器偏置微偏 1 DN，整列都会出现人眼敏感的竖条纹</text>')

    draw_panel(parts, 452, 62, 444, 356, "B. 器件级五类深层噪声（超越简单白高斯假设）", "#e11d48", "#fff1f2", "#be123c")
    noises = [
        ("1. Arrhenius 暗电流指数暴涨", "无光也生热电子：大约每升高 6–8 °C 翻倍！芯片结温 65 °C 比室温暴增数十倍"),
        ("2. 热像素 (Hot Pixel)", "晶圆局部金属杂质导致暗电流高 1–3 个数量级 → 长曝光暗场出现刺眼固定白点"),
        ("3. RTS 随机电报闪烁噪声", "源随器 SF 氧化层单原子陷阱随机抓/放电子 → 电压在两台阶跳变（暗夜视频闪烁彩点）"),
        ("4. Row / Column FPN 条纹", "电源轨波动导致整行同漂（Row Noise）或列 ADC 失调导致竖纹，人眼远比白噪敏感"),
        ("5. PRNU 天花板（~0.5–2%）", "μ_e=10,000 e⁻ 时 1% PRNU=100 e⁻ = 散粒噪声！再延曝光单帧均匀度不再变好，须 FFC 平场"),
    ]
    for idx, (nt, nd) in enumerate(noises):
        ny = 98 + idx * 62
        parts.append(f'  <rect x="468" y="{ny}" width="412" height="54" rx="7" fill="#ffffff" stroke="#fda4af"/>')
        parts.append(f'  <text x="480" y="{ny+20}" font-size="10.5" font-weight="800" fill="#be123c">{esc(nt)}</text>')
        parts.append(f'  <text x="480" y="{ny+39}" font-size="9.5" fill="#1e293b">{esc(nd)}</text>')

    parts.append("</svg>")
    (assets_dir / "02_adc_and_noise_sources.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_02_emva1288_ptc(assets_dir: Path) -> None:
    """#26 (Upgraded Bilingual): EMVA 1288 Photon Transfer Curve."""
    params = SensorParams(width=128, height=128, bit_depth=12, fwc_e=10000.0, gain_dn_per_e=0.30, black_level_dn=64.0, read_noise_e=2.8, prnu_sigma=0.015)
    bright_pairs, dark_pairs = simulate_ptc_dataset(params, num_levels=36, seed=2026)
    res = analyze_ptc_pairs(bright_pairs, dark_pairs)

    valid = res.mu_dn > 0.5
    lx = np.log10(res.mu_dn[valid])
    ly = np.log10(np.sqrt(np.maximum(res.var_dn[valid], 1e-6)))

    w, h = 840, 425
    px0, py0, pw, ph = 78, 66, 720, 285
    xmin, xmax = 0.0, 3.8
    ymin, ymax = -0.3, 2.0

    parts = svg_header(
        w,
        h,
        "EMVA 1288 双帧差分光子转移曲线（PTC）：不拆芯片反演增益 K、读出噪声与满阱",
        "核心诀窍：必须同条件双帧相减 (I_A − I_B)/2 剔除 1.5% PRNU 空间纹，才能还原精准的斜率 1/2 散粒噪声主线",
    )
    xticks = [(0.0, "1"), (1.0, "10"), (2.0, "100"), (3.0, "1000"), (3.6, "4000")]
    yticks = [(0.0, "1"), (0.5, "3.16"), (1.0, "10"), (1.5, "31.6"), (2.0, "100")]
    draw_axes(parts, px0, py0, pw, ph, xmin, xmax, ymin, ymax, xticks, yticks, "净均值信号 μ_DN (DN, 对数刻度)", "时间噪声标准差 σ_DN (DN, 对数刻度)")

    fit_x = np.linspace(0.6, math.log10(max(res.saturation_dn, 10.0)), 80) if False else np.linspace(0.6, np.log10(max(res.saturation_dn, 10.0)), 80)
    fit_sig = np.sqrt(res.read_noise_dn**2 + res.system_gain_k * np.power(10.0, fit_x))
    parts.append(
        f'  <polyline fill="none" stroke="#4f46e5" stroke-width="2.2" stroke-dasharray="5 4" '
        f'points="{polyline_points(map_x(fit_x, xmin, xmax, px0, pw), map_y(np.log10(fit_sig), ymin, ymax, py0, ph))}"/>'
    )

    xs = map_x(lx, xmin, xmax, px0, pw)
    ys = map_y(ly, ymin, ymax, py0, ph)
    parts.append(f'  <polyline fill="none" stroke="#0f172a" stroke-width="2.3" points="{polyline_points(xs, ys)}"/>')
    for xpt, ypt in zip(xs, ys):
        parts.append(f'  <circle cx="{xpt:.1f}" cy="{ypt:.1f}" r="3.4" fill="#06b6d4" stroke="#0f172a" stroke-width="0.9"/>')

    parts.append(
        f'  <rect x="{px0+18}" y="{py0+16}" width="340" height="92" rx="7" fill="#ffffff" stroke="#cbd5e1"/>'
        f'  <text x="{px0+30}" y="{py0+36}" font-size="11.5" font-weight="800" fill="#0f172a">双帧差分反演标定结果（Noise Profile NLF）：</text>'
        f'  <text x="{px0+30}" y="{py0+56}" font-size="10.5" fill="#1e293b">• 系统增益 K = {res.system_gain_k:.3f} DN/e⁻（真值：{params.gain_dn_per_e:.3f}）</text>'
        f'  <text x="{px0+30}" y="{py0+74}" font-size="10.5" fill="#1e293b">• 读出噪声 σ_r = {res.read_noise_e:.2f} e⁻ ｜ 可用饱和容量 ≈ {res.saturation_e:.0f} e⁻</text>'
        f'  <text x="{px0+30}" y="{py0+92}" font-size="10.5" font-weight="700" fill="#059669">• 线性动态范围 DR ≈ {res.dynamic_range_db:.1f} dB（散粒区斜率 = 1/2）</text>'
    )
    parts.append(f'  <text x="{px0+530}" y="{py0+30}" font-size="10.5" font-weight="800" fill="#dc2626">满阱饱和区：信号削平，方差断崖暴跌 ↓</text>')

    parts.append("</svg>")
    (assets_dir / "02_emva1288_ptc_curve.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_03_raw_container_stride_trap(assets_dir: Path) -> None:
    """#27: Unpacked 16-bit LSB vs MSB alignment, Endianness, and Stride padding skew accidents."""
    w, h = 920, 440
    parts = svg_header(
        w,
        h,
        "RAW 二进制解码三大工程陷阱：高低位对齐、字节序与 Stride 行跨度错位",
        "裸 .raw 文件没有任何文件头！只要 1 个比特位序或行尾对齐字节猜错，画风瞬间从科学数据变成花屏玄学",
    )

    # Panel A: LSB vs MSB alignment in uint16
    draw_panel(parts, 24, 62, 434, 180, "A. 16-bit 容器内的 RAW10：右对齐 (LSB) vs 左对齐 (MSB)", "#4f46e5", "#eef2ff", "#4338ca")
    parts.append('  <text x="42" y="106" font-size="10.5" font-weight="800" fill="#059669">LSB-aligned（右对齐，手机/NumPy 常见，最大 1023）：</text>')
    parts.append(f'  <rect x="42" y="114" width="398" height="24" rx="4" fill="#ffffff" stroke="#059669"/>')
    parts.append(f'  <text x="241" y="130" text-anchor="middle" font-family="{MONO_STACK}" font-size="11" font-weight="700" fill="#065f46">0000 00 | xx xxxx xxxx  (步长=1, 误右移6位→暗64×!)</text>')
    parts.append('  <text x="42" y="162" font-size="10.5" font-weight="800" fill="#d97706">MSB-aligned（左对齐，部分 FPGA/DMA，最大 65472）：</text>')
    parts.append(f'  <rect x="42" y="170" width="398" height="24" rx="4" fill="#ffffff" stroke="#d97706"/>')
    parts.append(f'  <text x="241" y="186" text-anchor="middle" font-family="{MONO_STACK}" font-size="11" font-weight="700" fill="#92400e">xxxx xxxx xx | 00 0000  (值全为64整数倍→PTC虚高64×!)</text>')
    parts.append('  <text x="241" y="224" text-anchor="middle" font-size="10" font-weight="700" fill="#4338ca">💡 照妖镜自查：拉灰纸直方图，步长 4/16/64 即左对齐；高低字节序反了则出锯齿爆噪</text>')

    # Panel B: Minimal 8 metadata contract
    draw_panel(parts, 474, 62, 422, 180, "B. 裸 .raw 必须附带的“8 项契约”与片上隐式处理真相", "#0891b2", "#ecfeff", "#0e7490")
    meta_txt = [
        "1. width × height (是否含 OB)   5. black_level[4] (四通道独立)",
        "2. stride_bytes (含行尾补齐)    6. white_level (真实饱和上限)",
        "3. bit_depth &amp; packing layout    7. exposure_ns &amp; analog_gain",
        "4. cfa_pattern (首像素相位)     8. decompand_lut (是否 PWL)",
    ]
    for i, line in enumerate(meta_txt):
        parts.append(f'  <text x="490" y="{108 + i*21}" font-family="{MONO_STACK}" font-size="10" fill="#0f172a">{line}</text>')
    parts.append('  <rect x="490" y="190" width="390" height="40" rx="6" fill="#fff1f2" stroke="#fda4af"/>')
    parts.append('  <text x="685" y="207" text-anchor="middle" font-size="10" font-weight="800" fill="#be123c">⚠ RAW 并非绝对“生”：需警惕片上隐式列校正(Black Sun)、</text>')
    parts.append('  <text x="685" y="223" text-anchor="middle" font-size="10" fill="#9f1239">坏点抹星(Star Eater)、有损压缩及暗场提前零截断！</text>')

    # Panel C: Stride Line Padding Skew
    draw_panel(parts, 24, 256, 872, 166, "C. Stride（行跨度对齐）陷阱：DMA 每行末尾填 12 字节垃圾对齐，若没跳过就会逐行斜裂并伴随相位漂移", "#e11d48", "#fff1f2", "#be123c")
    # Left memory layout
    parts.append('  <text x="42" y="294" font-size="10.5" font-weight="800" fill="#1e293b">真实内存缓冲区 (例：width=1936 RAW10 → 有效 2420B，64B 对齐 Stride = 2432B)：</text>')
    for r in range(3):
        ry = 304 + r * 30
        parts.append(f'  <rect x="42" y="{ry}" width="320" height="22" rx="3" fill="#d1fae5" stroke="#059669"/>')
        parts.append(f'  <text x="202" y="{ry+15}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#065f46">Row {r} 有效像素流 (2420 Bytes)</text>')
        parts.append(f'  <rect x="364" y="{ry}" width="66" height="22" rx="3" fill="#fecdd3" stroke="#e11d48"/>')
        parts.append(f'  <text x="397" y="{ry+15}" text-anchor="middle" font-size="9" font-weight="700" fill="#be123c">12B 填充</text>')

    # Right effect: straight vertical edge turns into diagonal skewed edge!
    parts.append('  <rect x="470" y="298" width="180" height="104" rx="6" fill="#ffffff" stroke="#059669"/>')
    parts.append('  <text x="560" y="315" text-anchor="middle" font-size="10" font-weight="800" fill="#059669">✓ 按 stride 跳过填充后</text>')
    parts.append('  <line x1="560" y1="324" x2="560" y2="392" stroke="#0f172a" stroke-width="5"/>')

    parts.append('  <rect x="680" y="298" width="196" height="104" rx="6" fill="#ffffff" stroke="#e11d48"/>')
    parts.append('  <text x="778" y="315" text-anchor="middle" font-size="10" font-weight="800" fill="#e11d48">✗ 漏算 12B → 逐行错移斜纹!</text>')
    for r in range(6):
        rx = 740 + r * 14
        ry = 326 + r * 11
        parts.append(f'  <line x1="{rx}" y1="{ry}" x2="{rx}" y2="{ry+9}" stroke="#e11d48" stroke-width="4.5"/>')

    parts.append("</svg>")
    (assets_dir / "03_raw_container_stride_trap.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_03_mipi_raw10_pwl(assets_dir: Path) -> None:
    """#28 (Upgraded Bilingual): MIPI CSI-2 RAW10 bit packing & 20-to-12 bit PWL companding curve."""
    w, h = 860, 435
    parts = svg_header(
        w,
        h,
        "MIPI CSI-2 RAW10 位打包（4 像素 = 5 字节）与 20-bit → 12-bit PWL 分段压扩",
        "如何用更少总线带宽传输超高动态 HDR 数据？以及反压扩后高光段噪声方差按斜率平方 s_k² 暴涨的陷阱",
    )

    byte_labels = [
        ("Byte 0", "P0[9:2] 高 8 位", "#4f46e5"),
        ("Byte 1", "P1[9:2] 高 8 位", "#0891b2"),
        ("Byte 2", "P2[9:2] 高 8 位", "#059669"),
        ("Byte 3", "P3[9:2] 高 8 位", "#d97706"),
        ("Byte 4", "低 2 位打包: P3[1:0] P2[1:0] P1[1:0] P0[1:0]", "#db2777"),
    ]
    bx = 34
    for title, sub, col in byte_labels:
        bw = 258 if title == "Byte 4" else 118
        parts.append(f'  <rect x="{bx}" y="68" width="{bw}" height="56" rx="7" fill="#f8fafc" stroke="{col}" stroke-width="2"/>')
        parts.append(f'  <text x="{bx + bw/2:.1f}" y="89" text-anchor="middle" font-size="11.5" font-weight="800" fill="{col}">{esc(title)}</text>')
        parts.append(f'  <text x="{bx + bw/2:.1f}" y="110" text-anchor="middle" font-size="10" fill="#1e293b">{esc(sub)}</text>')
        bx += bw + 14

    px0, py0, pw, ph = 86, 162, 705, 200
    knots_lin = np.array([0.0, 2048.0, 32768.0, 262144.0, 1048575.0])
    knots_comp = np.array([0.0, 2048.0, 3072.0, 3840.0, 4095.0])
    xticks = [(0.0, "0"), (262144.0, "262k"), (524288.0, "524k"), (786432.0, "786k"), (1048575.0, "1048k (20-bit 线性)")]
    yticks = [(0.0, "0"), (1024.0, "1024"), (2048.0, "2048"), (3072.0, "3072"), (4095.0, "4095 (12-bit 传输)")]
    draw_axes(parts, px0, py0, pw, ph, 0.0, 1050000.0, 0.0, 4200.0, xticks, yticks, "片内线性光子信号 (20-bit)", "MIPI 总线传输 PWL 值 (12-bit)")

    xs = map_x(knots_lin, 0.0, 1050000.0, px0, pw)
    ys = map_y(knots_comp, 0.0, 4200.0, py0, ph)
    parts.append(f'  <polyline fill="none" stroke="#7c3aed" stroke-width="3" points="{polyline_points(xs, ys)}"/>')
    for xpt, ypt in zip(xs, ys):
        parts.append(f'  <circle cx="{xpt:.1f}" cy="{ypt:.1f}" r="4.8" fill="#db2777" stroke="#ffffff" stroke-width="1.3"/>')
    parts.append(f'  <text x="{px0+205}" y="{py0+62}" font-size="10.5" font-weight="700" fill="#6d28d9">暗部斜率 1× 保高精度；高光折压放进 12-bit 总线（反压扩恢复线性后才能做 AWB/CCM！）</text>')
    parts.append(f'  <text x="{px0+205}" y="{py0+82}" font-size="10.5" font-weight="700" fill="#dc2626">⚠ 噪声警示：高光压缩比 1/64× 解压还原时，噪声方差同步按 64² = 4096 倍跳变！</text>')

    parts.append("</svg>")
    (assets_dir / "03_mipi_raw10_bitpacking.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_03_ob_blc_zeroclip_dpc(assets_dir: Path) -> None:
    """#29: OB dark frame border, BLC zero-clipping bias histogram, and same-color DPC kernel."""
    w, h = 920, 440
    parts = svg_header(
        w,
        h,
        "RAW 前端三大校准规范：OB 暗边参考 · 禁早零截断（防暗部偏色）· 同色邻域 DPC",
        "为何扣黑电平后必须保留负噪声（int16/float32）？为何去坏点不能直接用 3×3 异色邻域？",
    )

    # Panel A: Sensor OB frame
    draw_panel(parts, 24, 62, 266, 356, "A. 传感器四周 OB 遮光参考暗区", "#4f46e5", "#eef2ff", "#4338ca")
    parts.append('  <rect x="44" y="106" width="226" height="180" rx="6" fill="#334155" stroke="#0f172a" stroke-width="2"/>')
    parts.append('  <text x="157" y="124" text-anchor="middle" font-size="9.5" font-weight="700" fill="#e2e8f0">Top OB（垂直金属遮光暗行）</text>')
    parts.append('  <text x="58" y="200" text-anchor="middle" font-size="8.5" font-weight="700" fill="#cbd5e1" transform="rotate(-90 58 200)">Left OB</text>')
    parts.append('  <text x="256" y="200" text-anchor="middle" font-size="8.5" font-weight="700" fill="#cbd5e1" transform="rotate(-90 256 200)">Right OB</text>')
    parts.append('  <rect x="72" y="134" width="170" height="126" rx="4" fill="#d1fae5" stroke="#10b981" stroke-width="1.8"/>')
    parts.append('  <text x="157" y="190" text-anchor="middle" font-size="11" font-weight="800" fill="#065f46">Active Area</text>')
    parts.append('  <text x="157" y="208" text-anchor="middle" font-size="10" fill="#065f46">有效感光区 (RGGB)</text>')
    parts.append('  <text x="157" y="314" text-anchor="middle" font-size="10" font-weight="700" fill="#1e293b">• OB 像元结构相同但不见光</text>')
    parts.append('  <text x="157" y="332" text-anchor="middle" font-size="10" fill="#334155">实时追踪当前温度暗电流与偏置</text>')
    parts.append('  <text x="157" y="352" text-anchor="middle" font-size="10" font-weight="700" fill="#4338ca">• R / Gr / Gb / B 须分通道</text>')
    parts.append('  <text x="157" y="370" text-anchor="middle" font-size="10" fill="#334155">独立截尾均值扣减 (避开偶发白点)</text>')

    # Panel B: Zero-clipping bias histogram
    draw_panel(parts, 306, 62, 326, 356, "B. BLC 禁止过早 Zero-Clipping 截断！", "#e11d48", "#fff1f2", "#be123c")
    parts.append('  <rect x="322" y="102" width="294" height="176" rx="7" fill="#ffffff" stroke="#fda4af"/>')
    # Draw symmetric bell (blue) vs half-clipped bell with huge spike at 0 (red)
    xs_h = np.linspace(-10, 10, 80)
    pts_sym = " ".join(f"{469 + x*11:.1f},{248 - 110*math.exp(-0.5*(x/3)**2):.1f}" for x in xs_h)
    parts.append(f'  <polyline fill="none" stroke="#2563eb" stroke-width="2.6" points="{pts_sym}"/>')
    parts.append('  <line x1="469" y1="112" x2="469" y2="250" stroke="#0f172a" stroke-dasharray="4 3"/>')
    parts.append('  <rect x="466" y="114" width="7" height="134" fill="#e11d48" opacity="0.85"/>')
    parts.append('  <text x="478" y="128" font-size="9.5" font-weight="800" fill="#be123c">← 零点堆出巨型尖峰！</text>')
    parts.append('  <text x="469" y="266" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0f172a">0 DN (扣黑电平后)</text>')
    parts.append('  <text x="336" y="304" font-size="10" font-weight="700" fill="#2563eb">蓝线（保留负值 int16/float）：均值=0（无偏）</text>')
    parts.append('  <text x="336" y="324" font-size="10" font-weight="700" fill="#be123c">红柱（max(0, x−B) 砍负）：</text>')
    parts.append('  <text x="336" y="342" font-size="9.5" fill="#1e293b">1. 纯黑均值被虚假抬高 +0.4·σ_r！</text>')
    parts.append('  <text x="336" y="360" font-size="9.5" fill="#1e293b">2. 各通道偏置差 → 极暗图发绿或偏紫红！</text>')
    parts.append('  <text x="336" y="378" font-size="9.5" fill="#1e293b">3. 多帧平均降噪无法收敛到 0 基准！</text>')

    # Panel C: Same-color 5x5 DPC
    draw_panel(parts, 648, 62, 248, 356, "C. 同色 2 步长坏点修复", "#059669", "#ecfdf5", "#065f46")
    cfa = [["R", "G", "R", "G", "R"], ["G", "B", "G", "B", "G"], ["R", "G", "R", "G", "R"], ["G", "B", "G", "B", "G"], ["R", "G", "R", "G", "R"]]
    col_map = {"R": "#fca5a5", "G": "#86efac", "B": "#93c5fd"}
    gx0, gy0, cs = 682, 108, 36
    for rr in range(5):
        for cc in range(5):
            ch = cfa[rr][cc]
            is_center = rr == 2 and cc == 2
            is_neighbor = (rr in (0, 2, 4) and cc in (0, 2, 4)) and not is_center
            stroke = "#dc2626" if is_center else ("#0f172a" if is_neighbor else "#cbd5e1")
            sw = "2.5" if (is_center or is_neighbor) else "1"
            parts.append(f'  <rect x="{gx0 + cc*cs}" y="{gy0 + rr*cs}" width="{cs-2}" height="{cs-2}" rx="4" fill="{col_map[ch]}" stroke="{stroke}" stroke-width="{sw}"/>')
            lbl = "坏!" if is_center else ch
            parts.append(f'  <text x="{gx0 + cc*cs + (cs-2)/2}" y="{gy0 + rr*cs + 22}" text-anchor="middle" font-size="11" font-weight="800" fill="{"#991b1b" if is_center else "#0f172a"}">{lbl}</text>')
    parts.append('  <text x="772" y="312" text-anchor="middle" font-size="10" font-weight="700" fill="#065f46">DPC 动态坏点只能看黑框</text>')
    parts.append('  <text x="772" y="330" text-anchor="middle" font-size="10" fill="#334155">同色 2 步长邻域比较（如周围 R）</text>')
    parts.append('  <text x="772" y="352" text-anchor="middle" font-size="10" fill="#dc2626">绝不可直接混用紧邻 G/B 值，</text>')
    parts.append('  <text x="772" y="370" text-anchor="middle" font-size="10" fill="#dc2626">否则 1px 真实锐边将被误杀！</text>')

    parts.append("</svg>")
    (assets_dir / "03_ob_blc_zeroclip_dpc.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_04_bayer_phases_and_crosstalk(assets_dir: Path) -> None:
    """#30: Bayer 4 phases, odd-crop/flip phase jumps, and Gr/Gb Green Imbalance crosstalk."""
    w, h = 920, 440
    parts = svg_header(
        w,
        h,
        "Bayer CFA 工程排雷：四相位排列、奇偶裁剪跳变与 Gr/Gb 绿通道不平衡",
        "为何裁剪奇数行坐标就会让整张图瞬间变洋红？为何平平无奇的天空会被插值出细密迷宫纹？",
    )

    # Top: 4 phases + Odd crop/flip trap
    draw_panel(parts, 24, 62, 872, 184, "A. 四种标准 Bayer 相位与 ROI 奇偶裁剪 / 镜像翻转跳变规律", "#059669", "#ecfdf5", "#065f46")
    phases = [
        (46, "RGGB（标准）", [["R", "Gr"], ["Gb", "B"]], "原始参考相位"),
        (258, "GRBG（左移1列 / 水平镜像）", [["Gr", "R"], ["B", "Gb"]], "错当RGGB→全图偏绿/紫!"),
        (470, "GBRG（下移1行 / 垂直翻转）", [["Gb", "B"], ["R", "Gr"]], "错当RGGB→斜边伪纹!"),
        (682, "BGGR（斜移1,1 / 旋转180°）", [["B", "Gb"], ["Gr", "R"]], "错当RGGB→红蓝彻底互换!"),
    ]
    c_fill = {"R": "#ef4444", "Gr": "#10b981", "Gb": "#059669", "B": "#3b82f6"}
    for px, ptitle, mat, pnote in phases:
        parts.append(f'  <rect x="{px}" y="94" width="194" height="140" rx="8" fill="#ffffff" stroke="#a7f3d0"/>')
        parts.append(f'  <text x="{px+97}" y="112" text-anchor="middle" font-size="10" font-weight="800" fill="#065f46">{esc(ptitle)}</text>')
        for r in range(2):
            for c in range(2):
                ch = mat[r][c]
                parts.append(f'  <rect x="{px+62+c*36}" y="{122+r*36}" width="32" height="32" rx="5" fill="{c_fill[ch]}"/>')
                parts.append(f'  <text x="{px+78+c*36}" y="{143+r*36}" text-anchor="middle" font-size="12" font-weight="800" fill="#ffffff">{ch}</text>')
        parts.append(f'  <text x="{px+97}" y="216" text-anchor="middle" font-size="9.5" font-weight="700" fill="#be123c">{esc(pnote)}</text>')

    # Bottom: Gr / Gb imbalance crosstalk
    draw_panel(parts, 24, 260, 872, 162, "B. Gr vs Gb 绿通道不平衡（Green Imbalance）：同一颗“绿滤光片”为什么测出两种亮度？", "#4f46e5", "#eef2ff", "#4338ca")
    parts.append('  <rect x="44" y="294" width="280" height="114" rx="8" fill="#ffffff" stroke="#c7d2fe"/>')
    parts.append('  <rect x="74" y="314" width="38" height="38" rx="4" fill="#ef4444"/><text x="93" y="338" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">R</text>')
    parts.append('  <rect x="116" y="314" width="38" height="38" rx="4" fill="#10b981" stroke="#0f172a" stroke-width="2"/><text x="135" y="338" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">Gr</text>')
    parts.append('  <rect x="158" y="314" width="38" height="38" rx="4" fill="#ef4444"/><text x="177" y="338" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">R</text>')
    parts.append('  <rect x="74" y="356" width="38" height="38" rx="4" fill="#3b82f6"/><text x="93" y="380" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">B</text>')
    parts.append('  <rect x="116" y="356" width="38" height="38" rx="4" fill="#059669" stroke="#0f172a" stroke-width="2"/><text x="135" y="380" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">Gb</text>')
    parts.append('  <rect x="158" y="356" width="38" height="38" rx="4" fill="#3b82f6"/><text x="177" y="380" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">B</text>')
    parts.append('  <text x="260" y="336" text-anchor="middle" font-size="10" font-weight="700" fill="#dc2626">← 邻 R（深渗透易窜出电子）</text>')
    parts.append('  <text x="260" y="378" text-anchor="middle" font-size="10" font-weight="700" fill="#2563eb">← 邻 B（浅表吸收串扰少）</text>')

    parts.append('  <rect x="342" y="294" width="534" height="114" rx="8" fill="#ffffff" stroke="#c7d2fe"/>')
    parts.append('  <text x="360" y="318" font-size="11" font-weight="800" fill="#4338ca">物理诱因与致命后果：</text>')
    parts.append('  <text x="360" y="340" font-size="10" fill="#1e293b">1. Gr 左右被“红格子”夹击，Gb 左右被“蓝格子”夹击；斜入射 CRA 与电子扩散导致两者差 1%~5%！</text>')
    parts.append('  <text x="360" y="360" font-size="10" fill="#1e293b">2. 奇偶行读出总线微小耦合也会拉偏 Gr/Gb 均值。</text>')
    parts.append('  <text x="360" y="384" font-size="10.5" font-weight="800" fill="#dc2626">3. 若未经 GIC（绿平衡校正）直接进方向性去马赛克，平滑天空会被插值出细密“迷宫伪纹 (Maze)”！</text>')

    parts.append("</svg>")
    (assets_dir / "04_bayer_phases_and_crosstalk.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_04_bayer_2d_fft(assets_dir: Path) -> None:
    """#31 (Upgraded Bilingual): Bayer Zone Plate + 2D FFT Spectrum L / C1 / C2."""
    zp = generate_zone_plate_rgb(256, 256, chroma_tint=(1.0, 0.90, 0.78))
    bayer = mosaic_image(zp, "RGGB")
    spec_db = compute_2d_spectrum_db(bayer, apply_hann=True)

    norm = np.clip((spec_db + 65.0) / 65.0, 0.0, 1.0)
    gray_u8 = (norm * 255.0).astype(np.uint8)
    heatmap = cv2.applyColorMap(gray_u8, cv2.COLORMAP_INFERNO)
    ok_spec, buf_spec = cv2.imencode(".png", heatmap)
    if not ok_spec:
        raise RuntimeError("Failed to encode FFT heatmap")
    b64_spec = base64.b64encode(buf_spec.tobytes()).decode("ascii")

    zp_u8 = np.clip(bayer * 255.0, 0, 255).astype(np.uint8)
    ok_zp, buf_zp = cv2.imencode(".png", zp_u8)
    if not ok_zp:
        raise RuntimeError("Failed to encode Zone Plate mosaic")
    b64_zp = base64.b64encode(buf_zp.tobytes()).decode("ascii")

    w, h = 860, 445
    parts = svg_header(
        w,
        h,
        "Bayer RGGB 二维采样与 2D 傅里叶频谱（Alleys 调制模型）：L 基带 vs C₁/C₂ 边带",
        "为何百叶窗高频黑白纹理会闹出彩色摩尔纹？当基带亮度 L 的高频外翼撞进 C₁/C₂ 边带领地时，滤波器已无法分辨亮度与色度",
    )

    parts.append('  <image x="52" y="66" width="320" height="320" href="data:image/png;base64,' + b64_zp + '"/>')
    parts.append('  <rect x="52" y="66" width="320" height="320" fill="none" stroke="#94a3b8" stroke-width="1.5"/>')
    parts.append('  <text x="212" y="406" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e293b">RGGB 马赛克径向辐射靶（向外频密至 Nyquist）</text>')

    sx, sy, sw = 456, 66, 320
    parts.append(f'  <image x="{sx}" y="{sy}" width="{sw}" height="{sw}" href="data:image/png;base64,{b64_spec}"/>')
    parts.append(f'  <rect x="{sx}" y="{sy}" width="{sw}" height="{sw}" fill="none" stroke="#94a3b8" stroke-width="1.5"/>')
    cx, cy = sx + sw / 2, sy + sw / 2
    labels = [
        (cx, cy, "L 基带 (0,0)", "#38bdf8"),
        (sx + 38, sy + 22, "C₁ (-π,+π)", "#4ade80"),
        (sx + sw - 38, sy + 22, "C₁ (+π,+π)", "#4ade80"),
        (sx + 38, sy + sw - 12, "C₁ (-π,-π)", "#4ade80"),
        (sx + sw - 38, sy + sw - 12, "C₁ (+π,-π)", "#4ade80"),
        (cx, sy + 18, "C₂ (0,+π)", "#facc15"),
        (sx + 34, cy + 4, "C₂ (-π,0)", "#facc15"),
        (sx + sw - 34, cy + 4, "C₂ (+π,0)", "#facc15"),
    ]
    for lx, ly, txt, col in labels:
        parts.append(f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="10.5" font-weight="800" fill="{col}" stroke="#0f172a" stroke-width="0.4">{txt}</text>')
    parts.append(f'  <text x="{cx:.1f}" y="406" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e293b">2D FFT 频谱幅值：中心 L · 边中点 C₂(R−B) · 四角 C₁(G对)</text>')
    parts.append('  <text x="430" y="428" text-anchor="middle" font-size="10" font-weight="700" fill="#dc2626">G 梅花采样的横竖极限宽于 R/B(±π/2)，故高密水平/竖直黑白纹最先撞进 C₂ 爆红蓝伪彩摩尔纹！</text>')

    parts.append("</svg>")
    (assets_dir / "04_bayer_2d_fft_aliasing.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_04_modern_cfa_and_dofp_msfa(assets_dir: Path) -> None:
    """#32: Quad/Nona-cell Binning vs Remosaic, RYYB/RGBW condition number penalty, X-Trans, DoFP, MSFA."""
    w, h = 920, 470
    parts = svg_header(
        w,
        h,
        "现代特种阵列全家福：Quad Bayer · RYYB 高感代价 · X-Trans · DoFP 偏振与多光谱",
        "所有非传统 CFA 的设计本质，都是在“多抓光子（高 SNR）”、“少出伪彩（抗混叠）”与“色彩/偏振保真度”之间做物理权衡",
    )

    # Panel 1: Quad Bayer
    draw_panel(parts, 24, 62, 426, 194, "1. Quad Bayer (4-cell)：暗光 Binning vs 亮光 Remosaic", "#4f46e5", "#eef2ff", "#4338ca")
    q_grid = [["R", "R", "G", "G"], ["R", "R", "G", "G"], ["G", "G", "B", "B"], ["G", "G", "B", "B"]]
    q_col = {"R": "#ef4444", "G": "#10b981", "B": "#3b82f6"}
    for r in range(4):
        for c in range(4):
            ch = q_grid[r][c]
            parts.append(f'  <rect x="{44 + c*24}" y="{104 + r*24}" width="22" height="22" rx="3" fill="{q_col[ch]}"/>')
            parts.append(f'  <text x="{55 + c*24}" y="{119 + r*24}" text-anchor="middle" font-size="10" font-weight="800" fill="#fff">{ch}</text>')
    parts.append('  <text x="156" y="118" font-size="10.5" font-weight="800" fill="#059669">• 暗光 Binning（4 合 1）：</text>')
    parts.append('  <text x="156" y="136" font-size="9.5" fill="#1e293b">直接化身大像元标准 RGGB，4× 采光</text>')
    parts.append('  <text x="156" y="160" font-size="10.5" font-weight="800" fill="#4338ca">• 亮光 Remosaic（重排全像素）：</text>')
    parts.append('  <text x="156" y="178" font-size="9.5" fill="#1e293b">插值拆成 1×1 RGGB，代价是小块缺异色易糊</text>')
    parts.append('  <text x="156" y="202" font-size="10" font-weight="700" fill="#d97706">• 同框 QBC-HDR：2长+2短零鬼影单帧 HDR</text>')
    parts.append('  <text x="237" y="242" text-anchor="middle" font-size="9.5" fill="#475569">同理演进出手机 108MP Nona-cell (3×3) 与 200MP 16-in-1</text>')

    # Panel 2: RYYB / RGBW + X-Trans
    draw_panel(parts, 470, 62, 426, 194, "2. RYYB / RGBW 高进光阵列的代价 &amp; Fujifilm X-Trans", "#d97706", "#fffbeb", "#b45309")
    parts.append('  <rect x="488" y="96" width="390" height="82" rx="7" fill="#ffffff" stroke="#fcd34d"/>')
    parts.append('  <text x="502" y="116" font-size="10.5" font-weight="800" fill="#b45309">为何不全换成多进 35% 光的 RYYB 或 RGBW？</text>')
    parts.append('  <text x="502" y="135" font-size="9.5" fill="#1e293b">宽带黄(Y≈R+G)或白(W)严重重叠 → 偏离正交性 → 还原出纯绿需靠矩阵相减</text>')
    parts.append('  <text x="502" y="152" font-size="10" font-weight="800" fill="#dc2626">G ≈ Y − R → CCM 条件数暴涨，R 与 Y 的散粒噪声在暗部被矩阵成倍放大为彩噪！</text>')
    parts.append('  <text x="502" y="168" font-size="9.5" fill="#475569">（且窄带 LED 下极易色偏，需深度标定或 AI 色彩模型压噪）</text>')

    parts.append('  <rect x="488" y="188" width="390" height="56" rx="7" fill="#ffffff" stroke="#a7f3d0"/>')
    parts.append('  <text x="502" y="208" font-size="10.5" font-weight="800" fill="#065f46">3. Fujifilm X-Trans（6×6 非周期阵列，每行每列均含 RGB）</text>')
    parts.append('  <text x="502" y="228" font-size="9.5" fill="#1e293b">打散周期混叠峰值，可放心取消 OLPF；代价是无法套用传统 2×2 硬件加速核</text>')

    # Panel 3: DoFP Polarization CFA
    draw_panel(parts, 24, 270, 426, 182, "4. DoFP 片上偏振阵列（单帧解算 S₀, DoLP 与 AoP）", "#0891b2", "#ecfeff", "#0e7490")
    pols = [["90°", "45°"], ["135°", "0°"]]
    for r in range(2):
        for c in range(2):
            px, py = 46 + c * 48, 314 + r * 48
            parts.append(f'  <rect x="{px}" y="{py}" width="44" height="44" rx="5" fill="#cffafe" stroke="#0891b2" stroke-width="1.6"/>')
            parts.append(f'  <text x="{px+22}" y="{py+27}" text-anchor="middle" font-size="12" font-weight="800" fill="#0e7490">{pols[r][c]}</text>')
    parts.append('  <text x="160" y="324" font-size="10.5" font-weight="800" fill="#0e7490">光刻纳米金属线栅于像素上方：</text>')
    parts.append('  <text x="160" y="346" font-size="10" fill="#1e293b">• S₀ = I₀ + I₉₀（总强度）</text>')
    parts.append('  <text x="160" y="366" font-size="10" fill="#1e293b">• S₁ = I₀ − I₉₀,  S₂ = I₄₅ − I₁₃₅</text>')
    parts.append('  <text x="160" y="388" font-size="10" font-weight="700" fill="#4338ca">• DoLP = √(S₁²+S₂²)/S₀（区分反光）</text>')
    parts.append('  <text x="160" y="408" font-size="10" font-weight="700" fill="#4338ca">• AoP = ½ atan2(S₂, S₁)（表面法线）</text>')
    parts.append('  <text x="237" y="436" text-anchor="middle" font-size="9.5" fill="#dc2626">注意：相邻 2×2 空间坐标不同，直接相减会在边缘闹出偏振“拉链伪影”！</text>')

    # Panel 4: Multispectral MSFA
    draw_panel(parts, 470, 270, 426, 182, "5. 快照式片上多光谱阵列 MSFA（4×4 = 16 波段 / 5×5 = 25 波段）", "#7c3aed", "#f5f3ff", "#6d28d9")
    for r in range(4):
        for c in range(4):
            hue = int((r * 4 + c) / 15 * 220)
            col = f"hsl({hue}, 72%, 56%)"
            parts.append(f'  <rect x="{490 + c*24}" y="{314 + r*24}" width="22" height="22" rx="3" fill="{col}" stroke="#ffffff"/>')
    parts.append('  <text x="604" y="326" font-size="10.5" font-weight="800" fill="#6d28d9">破解“同色异谱”物料分选利器：</text>')
    parts.append('  <text x="604" y="348" font-size="10" fill="#1e293b">法布里–珀罗干涉窄带阵提取光谱指纹</text>')
    parts.append('  <text x="604" y="370" font-size="10" font-weight="700" fill="#dc2626">代价 1：单波段分辨率骤降至 1/16 或 1/25</text>')
    parts.append('  <text x="604" y="390" font-size="10" font-weight="700" fill="#dc2626">代价 2：边缘大 CRA 会诱发中心波长蓝移</text>')
    parts.append('  <text x="604" y="410" font-size="9.5" fill="#475569">（常需搭配低 CRA 远心镜头与光谱串扰矩阵）</text>')

    parts.append("</svg>")
    (assets_dir / "04_modern_cfa_and_dofp_msfa.svg").write_text("\n".join(parts), encoding="utf-8")
