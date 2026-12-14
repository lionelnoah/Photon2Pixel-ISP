"""Stage 1 bilingual educational SVGs — Part 2 (Sections A7–A13 & Attachment 01, #14–#20)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from stage1_physics import (
    cra_shading_profile,
    silicon_absorption_depth_um,
    silicon_qe_curves,
    system_pre_mtf,
)
from svg_helpers import (
    draw_axes,
    draw_panel,
    esc,
    map_x,
    map_y,
    polyline_points,
    svg_header,
)


def gen_01_cra_shading(assets_dir: Path) -> None:
    """#14 (Upgraded Bilingual): CRA mismatch -> Luma Shading and Color Shading."""
    w, h = 880, 420
    r = np.linspace(0.0, 1.0, 150)
    prof = cra_shading_profile(r, max_lens_cra_deg=34.0, max_sensor_cra_deg=26.0, half_fov_deg=36.0)

    parts = svg_header(
        w,
        h,
        "主光线角度 CRA 失配：亮度暗角（Luma Shading）与视场偏色（Color Shading）",
        "为何全局统一的三通道白平衡（AWB）无法修好“中心偏绿、四角偏洋红”？必须做二维网格 LSC 标定",
    )

    xticks = [(0.0, "0.0 (中心)"), (0.5, "0.5 (半像高)"), (1.0, "1.0 (四角)")]
    px1, py1, pw1, ph1 = 74, 68, 340, 272
    yticks1 = [(0.0, "0.0"), (0.25, "0.25"), (0.5, "0.50"), (0.75, "0.75"), (1.0, "1.00")]
    draw_axes(parts, px1, py1, pw1, ph1, 0.0, 1.0, 0.0, 1.05, xticks, yticks1, "归一化像高 (中心 → 边角)", "相对照度 Relative Illumination")
    xs1 = map_x(r, 0.0, 1.0, px1, pw1)
    for key, col, dash in [("cos4_rolloff", "#64748b", "4 3"), ("B_rel", "#2563eb", ""), ("G_rel", "#16a34a", ""), ("R_rel", "#dc2626", "")]:
        ys = map_y(prof[key], 0.0, 1.05, py1, ph1)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.4"{da} points="{polyline_points(xs1, ys)}"/>')
    parts.append(f'  <text x="{px1+12}" y="{py1+248}" font-size="10.5" fill="#475569">虚线：光学 cos⁴θ 理论滚降 ｜ 实线：R/G/B 实际衰减</text>')

    px2, py2, pw2, ph2 = 500, 68, 345, 272
    yticks2 = [(0.75, "0.75"), (0.90, "0.90"), (1.0, "1.00"), (1.10, "1.10")]
    draw_axes(parts, px2, py2, pw2, ph2, 0.0, 1.0, 0.72, 1.15, xticks, yticks2, "归一化像高 (中心 → 边角)", "通道相对绿通道比值")
    xs2 = map_x(r, 0.0, 1.0, px2, pw2)
    y_one = float(map_y(1.0, 0.72, 1.15, py2, ph2))
    parts.append(f'  <line x1="{px2}" y1="{y_one:.1f}" x2="{px2+pw2}" y2="{y_one:.1f}" stroke="#16a34a" stroke-width="1.5" stroke-dasharray="4 3"/>')
    parts.append(f'  <polyline fill="none" stroke="#dc2626" stroke-width="2.6" points="{polyline_points(xs2, map_y(prof["R_over_G"], 0.72, 1.15, py2, ph2))}"/>')
    parts.append(f'  <polyline fill="none" stroke="#2563eb" stroke-width="2.6" points="{polyline_points(xs2, map_y(prof["B_over_G"], 0.72, 1.15, py2, ph2))}"/>')
    parts.append(f'  <text x="{px2+14}" y="{py2+24}" font-size="10.5" fill="#dc2626" font-weight="700">红线 R/G：随 CRA 偏移而变化（红光穿透深易串扰）</text>')
    parts.append(f'  <text x="{px2+14}" y="{py2+43}" font-size="10.5" fill="#2563eb" font-weight="700">蓝线 B/G：不同颜色滚降曲线分离 → 需 2D LSC 校正</text>')

    parts.append("</svg>")
    (assets_dir / "01_cra_luma_color_shading.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_optical_stack_olpf_ir(assets_dir: Path) -> None:
    """#15: Sensor optical stack, birefringent OLPF o/e split, and IR contamination mixing."""
    w, h = 920, 450
    parts = svg_header(
        w,
        h,
        "第五站微光学安检门：保护玻璃 · IR-cut · 双折射 OLPF · 微透镜与 Bayer CFA",
        "光子在真正撞进硅晶格之前，必须依次穿过五道物理关卡；每一层都会筛选、偏移或损失光子",
    )

    # Left panel: Optical Stack + OLPF split
    draw_panel(parts, 24, 62, 540, 366, "A. 传感器前光学堆栈解剖（含四点双折射晶体 OLPF 抗混叠原理）", "#0891b2", "#f8fafc", "#0e7490")
    layers = [
        (76, 102, 440, 26, "#e2e8f0", "#64748b", "1. 保护玻璃 Cover Glass（防尘密封，未镀增透膜每面反射 ~4%）"),
        (76, 140, 440, 28, "#bae6fd", "#0284c7", "2. IR-cut 红外截止滤片（干涉膜对斜入射 CRA 发生透射蓝移）"),
        (76, 180, 440, 42, "#fde68a", "#d97706", "3. 双折射 OLPF（石英/铌酸锂把 1 束光劈成 o 光 + e 光 4 个微斑）"),
        (76, 234, 440, 28, "#c7d2fe", "#4f46e5", "4. 片上微透镜阵列 Microlens（聚拢斜光线，边缘需内偏 Microlens Shift）"),
        (76, 274, 440, 28, "#fbcfe8", "#db2777", "5. Bayer CFA 滤色片（R/G/B 染料吸收非目标色光，每像元仅测 1 通道）"),
        (76, 314, 440, 44, "#d1fae5", "#059669", "6. 硅光电二极管阵列（光子生命终点站：产生并收集电子–空穴对）"),
    ]
    for lx, ly, lw, lh, bg, st, lbl in layers:
        parts.append(f'  <rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="5" fill="{bg}" stroke="{st}" stroke-width="1.5"/>')
        parts.append(f'  <text x="{lx + lw/2}" y="{ly + lh/2 + 4}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0f172a">{esc(lbl)}</text>')

    # Rays splitting inside OLPF
    parts.append('  <line x1="56" y1="86" x2="56" y2="352" stroke="#0891b2" stroke-width="2.5" marker-end="url(#arr-cyan)"/>')
    parts.append('  <text x="48" y="218" text-anchor="middle" font-size="10" font-weight="800" fill="#0e7490" transform="rotate(-90 48 218)">光束逐层筛选进入硅</text>')
    parts.append('  <text x="296" y="388" text-anchor="middle" font-size="10.5" font-weight="700" fill="#b45309">OLPF 传递函数 |cos(πΔν)| 在 Nyquist 处恰好归零去摩尔纹，代价是微幅软化锐度</text>')
    parts.append('  <text x="296" y="408" text-anchor="middle" font-size="10" fill="#475569">（现代极小像元手机或工业黑白测量机常刻意取消 OLPF，改靠光学衍射 + AI 算法抗混叠）</text>')

    # Right panel: IR Contamination mechanism
    draw_panel(parts, 582, 62, 314, 366, "B. IR 污染如何毁掉可见光颜色与对比度？", "#e11d48", "#fff1f2", "#be123c")
    parts.append('  <rect x="602" y="102" width="274" height="92" rx="8" fill="#ffffff" stroke="#fda4af"/>')
    parts.append('  <text x="739" y="122" text-anchor="middle" font-size="11" font-weight="800" fill="#be123c">硅像素是“色盲电荷桶”！</text>')
    parts.append('  <text x="614" y="142" font-size="10.5" fill="#1e293b">• 可见光贡献：100 e⁻ (携带色彩与纹理)</text>')
    parts.append('  <text x="614" y="160" font-size="10.5" fill="#be123c">• 漏入的近红外：+80 e⁻ (无任何波长标签!)</text>')
    parts.append('  <text x="614" y="180" font-size="10.5" font-weight="800" fill="#0f172a">• 像素只读出合计 180 e⁻（分不清谁是谁）</text>')

    parts.append('  <rect x="602" y="208" width="274" height="114" rx="8" fill="#ffffff" stroke="#fda4af"/>')
    parts.append('  <text x="739" y="228" text-anchor="middle" font-size="11" font-weight="800" fill="#be123c">为何软件白平衡/减常数值救不回？</text>')
    parts.append('  <text x="614" y="248" font-size="10" fill="#334155">1. R/G/B 染料在 &gt;780 nm 往往共同透红光与红外</text>')
    parts.append('  <text x="614" y="266" font-size="10" fill="#334155">2. 不同布料/油墨在近红外反射率迥异，整图统一</text>')
    parts.append('  <text x="614" y="282" font-size="10" fill="#334155">   减 80 或调 AWB 只能顾一个灰卡，其余物体全偏色</text>')
    parts.append('  <text x="614" y="302" font-size="10" font-weight="700" fill="#dc2626">3. 均匀 IR 背景拉低对比度 C = A_V / (μ_V + μ_IR)</text>')
    parts.append('  <text x="614" y="317" font-size="10" font-weight="700" fill="#dc2626">   且增加散粒噪声 √(μ_V+μ_IR) 占用 FWC！</text>')

    parts.append('  <rect x="602" y="336" width="274" height="72" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>')
    parts.append('  <text x="739" y="357" text-anchor="middle" font-size="10.5" font-weight="800" fill="#065f46">选型必查：光密度 OD = −log₁₀(T)</text>')
    parts.append('  <text x="739" y="376" text-anchor="middle" font-size="10" fill="#1e293b">OD 3 → 透过千分之一；强太阳/IR 补光下</text>')
    parts.append('  <text x="739" y="393" text-anchor="middle" font-size="10" fill="#1e293b">若仅 OD 2（1%漏光）仍足以毁掉暗场色准！</text>')

    parts.append("</svg>")
    (assets_dir / "01_optical_stack_olpf_ir.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_qe_and_absorption(assets_dir: Path) -> None:
    """#16 (Upgraded Bilingual): Silicon 1/e absorption depth vs Bayer external QE with/without IR-cut."""
    w, h = 880, 425
    lam = np.linspace(400.0, 1050.0, 260)
    depth = silicon_absorption_depth_um(lam)
    qe_ir = silicon_qe_curves(lam, with_ir_cut=True)
    qe_no_ir = silicon_qe_curves(lam, with_ir_cut=False)

    parts = svg_header(
        w,
        h,
        "硅中的吸收深度 ℓ_abs(λ) 与带/不带 IR-cut 的 Bayer 有效量子效率 QE",
        "蓝光在表层 0.4 μm 即被“抓住”，近红外则穿透数十微米引发深层扩散串扰与像素减薄敏感",
    )

    px1, py1, pw1, ph1 = 76, 68, 336, 282
    xticks = [(v, str(v)) for v in [400, 550, 700, 850, 1000]]
    yticks1 = [(-1.0, "0.1"), (0.0, "1"), (1.0, "10"), (2.0, "100"), (3.0, "1000")]
    draw_axes(parts, px1, py1, pw1, ph1, 400.0, 1050.0, -1.2, 3.2, xticks, yticks1, "波长 λ (nm)", "硅中 1/e 吸收深度 (μm, 对数)")
    xs1 = map_x(lam, 400.0, 1050.0, px1, pw1)
    ys1 = map_y(np.log10(depth), -1.2, 3.2, py1, ph1)
    parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="2.6" points="{polyline_points(xs1, ys1)}"/>')
    parts.append(f'  <text x="{px1+14}" y="{py1+24}" font-size="10.5" fill="#4338ca" font-weight="800">450 nm 蓝光: ~0.4 μm (浅表吸收)</text>')
    parts.append(f'  <text x="{px1+14}" y="{py1+42}" font-size="10.5" fill="#dc2626" font-weight="800">850 nm 近红外: ~18 μm (易穿入邻像素)</text>')

    px2, py2, pw2, ph2 = 502, 68, 348, 282
    yticks2 = [(0.0, "0%"), (0.25, "25%"), (0.5, "50%"), (0.75, "75%"), (1.0, "100%")]
    draw_axes(parts, px2, py2, pw2, ph2, 400.0, 1050.0, 0.0, 1.0, xticks, yticks2, "波长 λ (nm)", "有效量子效率 Effective QE")
    xs2 = map_x(lam, 400.0, 1050.0, px2, pw2)
    for key, col in [("B", "#2563eb"), ("G", "#16a34a"), ("R", "#dc2626")]:
        ys_cut = map_y(qe_ir[key], 0.0, 1.0, py2, ph2)
        ys_raw = map_y(qe_no_ir[key], 0.0, 1.0, py2, ph2)
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="1.6" stroke-dasharray="4 3" opacity="0.65" points="{polyline_points(xs2, ys_raw)}"/>')
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.5" points="{polyline_points(xs2, ys_cut)}"/>')
    parts.append(f'  <text x="{px2+165}" y="{py2+22}" font-size="10.5" font-weight="700" fill="#475569">实线：加 IR-cut（正常可见光色彩）</text>')
    parts.append(f'  <text x="{px2+165}" y="{py2+40}" font-size="10.5" font-weight="700" fill="#dc2626">虚线：去 IR-cut（RGB 齐聚近红外渗漏）</text>')

    parts.append("</svg>")
    (assets_dir / "01_qe_and_absorption_depth.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_silicon_bandgap_carrier_transport(assets_dir: Path) -> None:
    """#17: Silicon indirect bandgap (E-k with phonon!) + carrier absorption depth & drift/diffusion/recombination."""
    w, h = 920, 450
    parts = svg_header(
        w,
        h,
        "第六站核心物理：硅的“间接带隙（需声子踹一脚）”与载流子生死竞速",
        "在此光子把接力棒彻底交给电子–空穴对：吸收深度、耗尽区漂移、扩散串扰与复合损耗共同决定 QE",
    )

    # Left: Indirect bandgap E-k diagram
    draw_panel(parts, 24, 62, 360, 366, "A. 硅为什么在 1107 nm 边沿吸收如此缓慢？", "#4f46e5", "#eef2ff", "#4338ca")
    parts.append('  <rect x="40" y="96" width="328" height="222" rx="8" fill="#ffffff" stroke="#c7d2fe"/>')
    # E-k axes
    parts.append('  <line x1="76" y1="292" x2="340" y2="292" stroke="#64748b" stroke-width="1.5" marker-end="url(#arr-slate)"/>')
    parts.append('  <line x1="76" y1="292" x2="76" y2="112" stroke="#64748b" stroke-width="1.5" marker-end="url(#arr-slate)"/>')
    parts.append('  <text x="64" y="124" font-size="10" font-weight="700" fill="#334155">能量 E</text>')
    parts.append('  <text x="315" y="308" text-anchor="middle" font-size="10" font-weight="700" fill="#334155">晶体动量 k</text>')
    # Valence band peak at k=0 (x=135, y=245)
    parts.append('  <path d="M 88 282 Q 135 215 182 282" fill="none" stroke="#059669" stroke-width="2.6"/>')
    parts.append('  <text x="135" y="290" text-anchor="middle" font-size="9.5" font-weight="700" fill="#059669">价带顶 (k=0)</text>')
    # Conduction band minimum shifted to k_X (x=275, y=168)
    parts.append('  <path d="M 218 128 Q 275 205 332 128" fill="none" stroke="#4f46e5" stroke-width="2.6"/>')
    parts.append('  <path d="M 96 122 Q 135 152 174 122" fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="3 2"/>')
    parts.append('  <text x="275" y="122" text-anchor="middle" font-size="9.5" font-weight="700" fill="#4338ca">导带底 (偏离 k=0)</text>')
    # Photon vertical jump + Phonon horizontal kick
    parts.append('  <line x1="135" y1="244" x2="135" y2="178" stroke="#f59e0b" stroke-width="2.4" stroke-dasharray="4 2" marker-end="url(#arr-amber)"/>')
    parts.append('  <line x1="138" y1="172" x2="268" y2="172" stroke="#e11d48" stroke-width="2.4" marker-end="url(#arr-rose)"/>')
    parts.append('  <text x="144" y="210" font-size="10" font-weight="800" fill="#d97706">光子 hν≥1.12eV</text>')
    parts.append('  <text x="144" y="224" font-size="9.5" fill="#d97706">(能量够，但动量几乎为0)</text>')
    parts.append('  <text x="206" y="162" text-anchor="middle" font-size="10" font-weight="800" fill="#e11d48">+ 晶格声子（凑动量!）</text>')
    parts.append('  <circle cx="135" cy="246" r="5" fill="#fff" stroke="#dc2626" stroke-width="2"/><text x="122" y="249" font-size="9" font-weight="700" fill="#dc2626">h⁺</text>')
    parts.append('  <circle cx="275" cy="172" r="5.5" fill="#2563eb"/><text x="290" y="176" font-size="9" font-weight="700" fill="#2563eb">e⁻</text>')

    parts.append('  <text x="204" y="344" text-anchor="middle" font-size="10.5" font-weight="700" fill="#4338ca">间接带隙需要“光子 + 声子”三体同时碰头</text>')
    parts.append('  <text x="204" y="364" text-anchor="middle" font-size="10" fill="#334155">• 靠近 1.12 eV 的近红外跃迁概率低，光能穿过很深</text>')
    parts.append('  <text x="204" y="382" text-anchor="middle" font-size="10" fill="#334155">• 蓝光光子(&gt;2.7 eV)可直接触发高能允许跃迁，表层全吸收</text>')
    parts.append('  <text x="204" y="400" text-anchor="middle" font-size="10" fill="#dc2626">• 高出带隙的多余能量通过弛豫变为热，仍只产 1 对 e⁻/h⁺</text>')

    # Right: Silicon cross section showing photon depth & carrier fate
    draw_panel(parts, 400, 62, 496, 366, "B. 硅像素剖面：不同波长的吸收位置与载流子收集/损失三条出路", "#059669", "#ecfdf5", "#065f46")
    # Silicon block regions
    parts.append('  <rect x="424" y="128" width="448" height="26" fill="#e2e8f0" stroke="#94a3b8"/>')
    parts.append('  <text x="648" y="145" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">表层界面 Si-SiO₂（高缺陷态：极短波蓝紫外易在此复合损失）</text>')
    parts.append('  <rect x="424" y="154" width="448" height="106" fill="#d1fae5" stroke="#10b981"/>')
    parts.append('  <text x="862" y="172" text-anchor="end" font-size="10" font-weight="800" fill="#065f46">光电二极管耗尽区 (强内建电场 E)</text>')
    parts.append('  <rect x="424" y="260" width="448" height="92" fill="#f1f5f9" stroke="#64748b"/>')
    parts.append('  <text x="862" y="278" text-anchor="end" font-size="10" font-weight="700" fill="#475569">深层弱场中性衬底 (主要靠慢速随机扩散 L_D)</text>')
    # Neighbor pixel separator line
    parts.append('  <line x1="654" y1="128" x2="654" y2="352" stroke="#0f172a" stroke-width="2" stroke-dasharray="5 3"/>')
    parts.append('  <text x="539" y="114" text-anchor="middle" font-size="11" font-weight="800" fill="#0f172a">目标像素 A</text>')
    parts.append('  <text x="769" y="114" text-anchor="middle" font-size="11" font-weight="800" fill="#64748b">相邻像素 B</text>')

    # Blue photon shallow (450 nm)
    parts.append('  <line x1="470" y1="98" x2="470" y2="162" stroke="#2563eb" stroke-width="2.4" marker-end="url(#arr-indigo)"/>')
    parts.append('  <text x="470" y="92" text-anchor="middle" font-size="10" font-weight="800" fill="#2563eb">450nm 蓝光</text>')
    parts.append('  <circle cx="470" cy="172" r="5" fill="#2563eb"/><text x="484" y="176" font-size="9.5" fill="#1e40af">表层快速漂移收集</text>')

    # Green photon mid (530 nm)
    parts.append('  <line x1="556" y1="98" x2="556" y2="208" stroke="#16a34a" stroke-width="2.4" marker-end="url(#arr-emerald)"/>')
    parts.append('  <text x="556" y="92" text-anchor="middle" font-size="10" font-weight="800" fill="#16a34a">530nm 绿光</text>')
    parts.append('  <circle cx="556" cy="218" r="5" fill="#16a34a"/><text x="568" y="222" font-size="9.5" fill="#065f46">电场顺畅分选收集</text>')

    # Red / NIR deep (850 nm) diffusing into neighbor pixel B!
    parts.append('  <line x1="628" y1="98" x2="628" y2="306" stroke="#dc2626" stroke-width="2.4" marker-end="url(#arr-rose)"/>')
    parts.append('  <text x="630" y="92" text-anchor="middle" font-size="10" font-weight="800" fill="#dc2626">850nm NIR</text>')
    parts.append('  <path d="M 628 312 Q 665 322 695 292 T 736 226" fill="none" stroke="#dc2626" stroke-width="2" stroke-dasharray="3 2" marker-end="url(#arr-rose)"/>')
    parts.append('  <text x="744" y="218" font-size="9.5" font-weight="800" fill="#dc2626">扩散漂进邻像素 → 电学串扰!</text>')

    # Recombination marker
    parts.append('  <text x="540" y="330" text-anchor="middle" font-size="10" font-weight="700" fill="#b45309">✕ 途中遇陷阱/空穴复合 → P_survive = e^(-t_c/τ_life) 损失！</text>')

    parts.append('  <text x="648" y="378" text-anchor="middle" font-size="10.5" font-weight="800" fill="#065f46">外部 QE 公式本质：η_ext = T_光学入硅 × 吸收概率(1−e^-αd) × 位置收集存活率 P_collect</text>')
    parts.append('  <text x="648" y="400" text-anchor="middle" font-size="10" fill="#475569">💡 重要区分：收集率指“产生后能否活到节点”；外部 QE 含“进硅前损失”，绝不能重复乘透过率！</text>')

    parts.append("</svg>")
    (assets_dir / "01_silicon_bandgap_carrier_transport.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_pixel_sampling_sinc_aliasing(assets_dir: Path) -> None:
    """#18: Shot noise bucket vs digital gain + Pixel area integration (sinc) & Nyquist aliasing folding."""
    w, h = 920, 450
    parts = svg_header(
        w,
        h,
        "噪声本质与空间采样物理：为什么增益救不了微光，为什么像素面积先积分再采样？",
        "左侧：信号如接水滴，增益只是放大刻度尺；右侧：像元先做矩形均值（sinc 滚降），再离散取样（Nyquist 混叠）",
    )

    # Left panel: Exposure vs Digital Gain
    draw_panel(parts, 24, 62, 420, 366, "A. 为什么“数字增益提亮”≠“延长曝光多收光子”？", "#d97706", "#fffbeb", "#b45309")
    parts.append('  <rect x="42" y="102" width="184" height="156" rx="8" fill="#ffffff" stroke="#fcd34d"/>')
    parts.append('  <text x="134" y="122" text-anchor="middle" font-size="11" font-weight="800" fill="#b45309">短曝 100 e⁻ × 4× 数字增益</text>')
    parts.append('  <text x="134" y="142" text-anchor="middle" font-size="10" fill="#334155">散粒 σ = √100 = 10 e⁻ (10%)</text>')
    parts.append('  <text x="134" y="159" text-anchor="middle" font-size="10" fill="#334155">加上读出噪声 σ_r = 3 e⁻</text>')
    parts.append('  <rect x="64" y="176" width="140" height="22" rx="4" fill="#fef3c7" stroke="#d97706"/>')
    parts.append('  <rect x="64" y="176" width="84" height="22" rx="4" fill="#f59e0b"/>')
    parts.append('  <text x="134" y="218" text-anchor="middle" font-size="10.5" font-weight="800" fill="#dc2626">SNR ≈ 9.58（连信号带噪点</text>')
    parts.append('  <text x="134" y="234" text-anchor="middle" font-size="10.5" font-weight="800" fill="#dc2626">一起×4，画面只是亮且糙）</text>')

    parts.append('  <rect x="242" y="102" width="184" height="156" rx="8" fill="#ffffff" stroke="#6ee7b7"/>')
    parts.append('  <text x="334" y="122" text-anchor="middle" font-size="11" font-weight="800" fill="#065f46">真实 4× 延长曝光 (400 e⁻)</text>')
    parts.append('  <text x="334" y="142" text-anchor="middle" font-size="10" fill="#334155">信号涨 4 倍，σ = √400 = 20 e⁻</text>')
    parts.append('  <text x="334" y="159" text-anchor="middle" font-size="10" fill="#334155">读出噪声仍仅 3 e⁻ (相对更微弱)</text>')
    parts.append('  <rect x="264" y="176" width="140" height="22" rx="4" fill="#d1fae5" stroke="#059669"/>')
    parts.append('  <rect x="264" y="176" width="124" height="22" rx="4" fill="#10b981"/>')
    parts.append('  <text x="334" y="218" text-anchor="middle" font-size="10.5" font-weight="800" fill="#059669">SNR ≈ 19.78（相对噪声减半!）</text>')
    parts.append('  <text x="334" y="234" text-anchor="middle" font-size="10.5" font-weight="800" fill="#059669">真实细节终于浮出噪声海面</text>')

    parts.append('  <rect x="42" y="274" width="384" height="136" rx="8" fill="#ffffff" stroke="#f59e0b"/>')
    parts.append('  <text x="234" y="296" text-anchor="middle" font-size="11" font-weight="800" fill="#92400e">五类噪声时间–空间分解（总电子方差相加）：</text>')
    parts.append('  <text x="56" y="318" font-size="10" fill="#1e293b">1. 光生散粒噪声 σ_shot = √μ_e（泊松统计，光线本身不可消）</text>')
    parts.append('  <text x="56" y="336" font-size="10" fill="#1e293b">2. 读出噪声 σ_r（极暗区瓶颈）+ 量化噪声 Δ_e / √12</text>')
    parts.append('  <text x="56" y="354" font-size="10" fill="#1e293b">3. 暗电流散粒 √μ_d（随曝光/温度指数增长）</text>')
    parts.append('  <text x="56" y="372" font-size="10" fill="#dc2626">4. 空域固定不均匀 DSNU/PRNU（单帧空间标准差无法剔除）</text>')
    parts.append('  <text x="56" y="394" font-size="10" font-weight="700" fill="#065f46">→ SNR = μ_e / √(μ_e + μ_d + σ_r² + σ_q²)</text>')

    # Right panel: Pixel integration sinc + Nyquist aliasing
    draw_panel(parts, 460, 62, 436, 366, "B. 像元两步曲：① 面积矩形积分 (sinc) → ② 离散采样 (Nyquist 混叠)", "#4f46e5", "#f8fafc", "#4338ca")
    # Step 1: Pixel aperture sinc curve
    parts.append('  <text x="478" y="104" font-size="10.5" font-weight="800" fill="#4338ca">① 像元不是无限小的针尖，而是宽度 a 的“收集方框”：</text>')
    parts.append('  <text x="478" y="122" font-size="10" fill="#334155">对像素内部明暗直接求平均 → 频域乘以 |sinc(a·ν)|，在 Nyquist 处天生跌至 2/π ≈ 0.637！</text>')

    # Step 2: Sine wave above Nyquist folding into low-frequency alias!
    parts.append('  <rect x="478" y="140" width="400" height="156" rx="8" fill="#ffffff" stroke="#c7d2fe"/>')
    parts.append('  <text x="678" y="159" text-anchor="middle" font-size="10.5" font-weight="800" fill="#e11d48">② 车轮倒转效应：当真实高频条纹超过 Nyquist (1/(2p))</text>')
    xs_w = np.linspace(0, 1, 240)
    # High frequency wave (e.g. 9.2 cycles across width) vs sampled points (8 pixels) -> slow beat!
    pts_hi = " ".join(f"{498 + t*360:.1f},{218 - 32*math.cos(2*math.pi*7.2*t):.1f}" for t in xs_w)
    parts.append(f'  <polyline fill="none" stroke="#94a3b8" stroke-width="1.5" points="{pts_hi}"/>')
    samp_t = np.linspace(0, 1, 9)
    pts_al = " ".join(f"{498 + t*360:.1f},{218 - 32*math.cos(2*math.pi*7.2*t):.1f}" for t in samp_t)
    parts.append(f'  <polyline fill="none" stroke="#e11d48" stroke-width="2.4" stroke-dasharray="5 3" points="{pts_al}"/>')
    for t in samp_t:
        px = 498 + t * 360
        py = 218 - 32 * math.cos(2 * math.pi * 7.2 * t)
        parts.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="#4f46e5" stroke="#ffffff" stroke-width="1.2"/>')
    parts.append('  <text x="678" y="274" text-anchor="middle" font-size="10" fill="#475569">灰实线=真实密条纹 ｜ 蓝点=离散像元采样 ｜ 红虚线=凭空变出的假低频摩尔纹！</text>')

    parts.append('  <rect x="478" y="310" width="400" height="100" rx="8" fill="#eef2ff" stroke="#818cf8"/>')
    parts.append('  <text x="678" y="330" text-anchor="middle" font-size="10.5" font-weight="800" fill="#4338ca">物方采样尺与“有效分辨率”三问</text>')
    parts.append('  <text x="492" y="350" font-size="10" fill="#1e293b">• 物方采样间距 p_obj = p / |m|；物方 Nyquist = |m| / (2p)</text>')
    parts.append('  <text x="492" y="368" font-size="10" fill="#1e293b">• 即使恰好在 Nyquist，若条纹相位落在像素交界零点也会对比消失</text>')
    parts.append('  <text x="492" y="386" font-size="10" font-weight="700" fill="#059669">• “像素覆盖 10 μm”≠“可分辨 10 μm 缺陷”：需联立 MTF、采样与 CNR！</text>')

    parts.append("</svg>")
    (assets_dir / "01_pixel_sampling_sinc_aliasing.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_psf_mtf_system(assets_dir: Path) -> None:
    """#19 (Upgraded Bilingual): Cascaded pre-sampling system MTF curves."""
    w, h = 840, 420
    px0, py0, pw, ph = 78, 66, 720, 282
    nu = np.linspace(0.0, 260.0, 300)
    curves = system_pre_mtf(
        nu,
        wavelength_mm=0.00055,
        working_f_number=4.0,
        pixel_aperture_mm=0.00345,
        motion_blur_mm=0.00345,
        olpf_split_mm=0.00345,
    )
    nyq = 1.0 / (2.0 * 0.00345)

    parts = svg_header(
        w,
        h,
        "整机预采样级联 MTF：衍射 (f/4) × 像元积分 (3.45 μm) × 运动模糊 × OLPF",
        "总传递函数是各线性环节 OTF 的逐频相乘；任意一环塌陷都会拖垮最终细节对比度",
    )
    xticks = [(v, str(v)) for v in [0, 50, 100, 145, 200, 250]]
    yticks = [(0.0, "0.0"), (0.2, "0.2"), (0.4, "0.4"), (0.6, "0.6"), (0.8, "0.8"), (1.0, "1.0")]
    draw_axes(parts, px0, py0, pw, ph, 0.0, 260.0, 0.0, 1.05, xticks, yticks, "像面空间频率 ν (lp/mm)", "调制传递函数 MTF")

    x_nyq = float(map_x(nyq, 0.0, 260.0, px0, pw))
    parts.append(f'  <line x1="{x_nyq:.1f}" y1="{py0}" x2="{x_nyq:.1f}" y2="{py0 + ph}" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="6 4"/>')
    parts.append(f'  <text x="{x_nyq + 6:.1f}" y="{py0 + 18}" font-size="11" font-weight="800" fill="#dc2626">Nyquist ~145 lp/mm</text>')

    xs = map_x(nu, 0.0, 260.0, px0, pw)
    legend = [
        ("lens", "#4f46e5", "镜头衍射极限 MTF (f/4, 550 nm)", ""),
        ("pixel", "#0891b2", "像元矩形面积积分 |sinc(a·ν)| (3.45 μm)", ""),
        ("olpf", "#d97706", "双折射 OLPF |cos(πΔν)| (Nyquist 归零)", "4 3"),
        ("total", "#0f172a", "系统级联总 MTF (含 1 像素曝光运动)", ""),
    ]
    for key, col, _, dash in legend:
        ys = map_y(curves[key], 0.0, 1.05, py0, ph)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        sw = "2.8" if key == "total" else "2.1"
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="{sw}"{da} points="{polyline_points(xs, ys)}"/>')

    lx, ly = px0 + 400, py0 + 34
    parts.append(f'  <rect x="{lx}" y="{ly}" width="310" height="96" rx="7" fill="#ffffff" fill-opacity="0.94" stroke="#cbd5e1"/>')
    for idx, (_, col, lbl, dash) in enumerate(legend):
        yy = ly + 20 + idx * 21
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <line x1="{lx+12}" y1="{yy-4}" x2="{lx+34}" y2="{yy-4}" stroke="{col}" stroke-width="2.5"{da}/>')
        parts.append(f'  <text x="{lx+42}" y="{yy}" font-size="10.5" fill="#1e293b">{esc(lbl)}</text>')

    parts.append("</svg>")
    (assets_dir / "01_psf_mtf_system.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_thermal_vs_nir_imaging(assets_dir: Path) -> None:
    """#20 (Attachment 01): Microbolometer LWIR Thermal vs Silicon NIR + 3 Filter Combinations."""
    w, h = 920, 440
    parts = svg_header(
        w,
        h,
        "都是“红外”，为何普通硅相机拍不到室温体温？热像仪 vs 近红外对比",
        "核心差异：拆掉 IR-cut 只释放 700–1100 nm 近红外，绝不会让普通玻璃与硅晶圆响应 8000–14000 nm 热辐射",
    )

    # Top left: Silicon NIR camera
    draw_panel(parts, 24, 62, 424, 180, "A. 近红外成像（700–1100 nm · 普通硅 CMOS）", "#0891b2", "#ecfeff", "#0e7490")
    steps_nir = [
        ("主动 850/940nm\n补光或日光反射", "#f59e0b"),
        ("普通光学玻璃\n可正常透过近红外", "#0891b2"),
        ("单光子能量 &gt; 1.12eV\n硅直接生 e⁻/h⁺ 对", "#059669"),
        ("反映材质近红外反射率\n亮 ≠ 更热！", "#4f46e5"),
    ]
    for i, (txt, col) in enumerate(steps_nir):
        bx = 36 + i * 102
        parts.append(f'  <rect x="{bx}" y="102" width="90" height="72" rx="7" fill="#ffffff" stroke="{col}" stroke-width="1.6"/>')
        for li, line in enumerate(txt.split("\n")):
            parts.append(f'  <text x="{bx+45}" y="{132 + li*16}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#1e293b">{line}</text>')
        if i < 3:
            parts.append(f'  <line x1="{bx+90}" y1="138" x2="{bx+101}" y2="138" stroke="#475569" stroke-width="1.8" marker-end="url(#arr-slate)"/>')
    parts.append('  <text x="236" y="220" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0e7490">常见用途：夜间监控夜视、门禁人脸、工业异物透射分选</text>')

    # Top right: Uncooled Microbolometer Thermal Camera
    draw_panel(parts, 468, 62, 428, 180, "B. 室温热成像（8000–14000 nm · 非制冷微测辐射热计）", "#e11d48", "#fff1f2", "#be123c")
    steps_th = [
        ("300 K 物体自发\n9660 nm 热辐射", "#e11d48"),
        ("锗 / 硫系红外镜头\n(普通玻璃会全挡!)", "#db2777"),
        ("热敏像元吸热温升\n改变薄膜电阻 ΔR", "#d97706"),
        ("需扣发射率 ε 与\n环境反射再估温", "#7c3aed"),
    ]
    for i, (txt, col) in enumerate(steps_th):
        bx = 480 + i * 102
        parts.append(f'  <rect x="{bx}" y="102" width="90" height="72" rx="7" fill="#ffffff" stroke="{col}" stroke-width="1.6"/>')
        for li, line in enumerate(txt.split("\n")):
            parts.append(f'  <text x="{bx+45}" y="{132 + li*16}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#1e293b">{line}</text>')
        if i < 3:
            parts.append(f'  <line x1="{bx+90}" y1="138" x2="{bx+101}" y2="138" stroke="#475569" stroke-width="1.8" marker-end="url(#arr-slate)"/>')
    parts.append('  <text x="682" y="220" text-anchor="middle" font-size="10.5" font-weight="700" fill="#be123c">⚠ 红外亮 ≠ 温度一定高：抛光低发射率金属会像镜子一样反射周围环境热辐射！</text>')

    # Bottom: 3 Filter Stack Combinations
    draw_panel(parts, 24, 256, 872, 166, "C. 滤镜搭配的物理真相：滤片只能“做减法筛选”，永远不能扩展硅自身的物理带隙响应", "#4f46e5", "#f8fafc", "#4338ca")
    combos = [
        (40, "搭配 1：原装彩色相机 (内置 IR-cut)", "只放行 400–675 nm 可见光\n→ 色彩准确；仅极强红外遥控器偶见微弱渗漏", "#059669"),
        (322, "搭配 2：原装相机 + 外置 IR-pass (如 720nm)", "外置滤镜砍可见光，内置 IR-cut 砍近红外\n→ 两侧互相封杀！仅剩过渡带微弱残光，需极长曝光", "#d97706"),
        (604, "搭配 3：拆掉 IR-cut + 装 850nm 带通/IR-pass", "彻底放开硅本有的 700–1050 nm 近红外窗口\n→ 高效拍近红外反射；但仍看不了室温 10000 nm 热辐射！", "#4f46e5"),
    ]
    for cx, ct, cd, col in combos:
        parts.append(f'  <rect x="{cx}" y="292" width="268" height="114" rx="8" fill="#ffffff" stroke="{col}" stroke-width="1.6"/>')
        parts.append(f'  <text x="{cx+134}" y="314" text-anchor="middle" font-size="10.5" font-weight="800" fill="{col}">{esc(ct)}</text>')
        for li, line in enumerate(cd.split("\n")):
            parts.append(f'  <text x="{cx+134}" y="{344 + li*20}" text-anchor="middle" font-size="10" fill="#1e293b">{esc(line)}</text>')

    parts.append("</svg>")
    (assets_dir / "01_thermal_vs_nir_imaging.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_em_spectrum_imaging_map(assets_dir: Path) -> None:
    """#33 (Attachment 01): Full electromagnetic spectrum imaging mechanisms & examples (<10 nm to >10^9 nm)."""
    w, h = 940, 560
    parts = svg_header(
        w,
        h,
        "全电磁波谱成像全景图：从 < 10 nm 到 > 10⁹ nm（统一 nm 标尺）",
        "波长跨越 10+ 数量级，单光子能量从电离辐射一路降至微电子伏，彻底改写了聚焦光学与探测机理",
    )

    # Top spectrum ruler band
    draw_panel(parts, 24, 62, 892, 92, "", "#cbd5e1", "#f8fafc", "#1e293b")
    bands = [
        ("伽马射线", "< 0.01 nm", "> 124 keV", "#6d28d9", "#ede9fe"),
        ("X 射线", "0.01–10 nm", "0.124–124 keV", "#4f46e5", "#e0e7ff"),
        ("紫外 EUV/UV", "10–380 nm", "3.26–124 eV", "#7c3aed", "#f3e8ff"),
        ("可见光", "380–780 nm", "1.59–3.26 eV", "#059669", "#d1fae5"),
        ("近红外 NIR", "780–1100 nm", "1.13–1.59 eV", "#0891b2", "#cffafe"),
        ("短波红外 SWIR", "1100–3000 nm", "0.41–1.13 eV", "#0284c7", "#e0f2fe"),
        ("中/长波红外", "3000–14000 nm", "0.089–0.41 eV", "#dc2626", "#fee2e2"),
        ("太赫兹 THz", "10⁵–10⁷ nm", "0.124–12.4 meV", "#d97706", "#fef3c7"),
        ("微波/毫米波", "10⁶–10⁹ nm", "1.24 μeV–1.24 meV", "#b45309", "#ffedd5"),
        ("射电波 ≥1 m", "> 10⁹ nm", "< 1.24 μeV", "#475569", "#f1f5f9"),
    ]
    bx0 = 32
    bw = 87.6
    for idx, (name, wl, ev, col, bg) in enumerate(bands):
        x = bx0 + idx * bw
        parts.append(f'  <rect x="{x:.1f}" y="72" width="{bw - 3:.1f}" height="56" rx="6" fill="{bg}" stroke="{col}" stroke-width="1.4"/>')
        parts.append(f'  <text x="{x + (bw - 3)/2:.1f}" y="90" text-anchor="middle" font-size="9.5" font-weight="800" fill="{col}">{esc(name)}</text>')
        parts.append(f'  <text x="{x + (bw - 3)/2:.1f}" y="105" text-anchor="middle" font-size="8.5" font-weight="700" fill="#0f172a">{esc(wl)}</text>')
        parts.append(f'  <text x="{x + (bw - 3)/2:.1f}" y="119" text-anchor="middle" font-size="8" fill="#475569">{esc(ev)}</text>')

    # Key boundary callouts along bottom of top band
    parts.append('  <text x="163" y="145" text-anchor="middle" font-size="9.5" font-weight="700" fill="#5b21b6">◄ 电离辐射区 (&lt; 100 nm) · 难以普通折射聚焦 ►</text>')
    parts.append('  <text x="415" y="145" text-anchor="middle" font-size="9.5" font-weight="800" fill="#047857">人眼窄窗 380–780 nm ｜ 硅截止 1107 nm</text>')
    parts.append('  <text x="775" y="145" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b45309">◄ 宏观波动/天线采相位区 (&gt; 10⁵ nm) ►</text>')

    # 8 mechanism cards (2 rows x 4 cols)
    cards = [
        (
            "1. 伽马射线 (< 0.01 nm)", "#6d28d9", "#faf5ff",
            [
                "聚焦：无折射透镜 · 铅准直器/符合线",
                "探测：LYSO/NaI 闪烁体+SiPM · CdZnTe",
                "机理：核衰变示踪与康普顿散射",
                "实例：PET/CT 肿瘤显像 · 厚钢探伤",
            ],
        ),
        (
            "2. X 射线 (0.01–10 nm)", "#4f46e5", "#eef2ff",
            [
                "聚焦：透射锥束投影 · 掠入射反射",
                "探测：CsI 闪烁平板 / a-Se 直接转换",
                "机理：光电吸收衰减 (∝ Z³λ³)",
                "实例：医用 CT · PCB/BGA 焊球检测",
            ],
        ),
        (
            "3. 紫外光 (10–380 nm)", "#7c3aed", "#f5f3ff",
            [
                "聚焦：Mo/Si 布拉格镜(13.5nm) · 石英",
                "探测：减薄 UV-CMOS · GaN/SiC 日盲",
                "机理：表层光电激发 · 荧光激发",
                "实例：13.5nm EUV 光刻 · 电晕放电",
            ],
        ),
        (
            "4. 可见光 (380–780 nm)", "#059669", "#ecfdf5",
            [
                "聚焦：普通硅酸盐多片玻璃镜头",
                "探测：硅带间光电 (≥1.12 eV) + CFA",
                "机理：太阳峰与表面反射率差异",
                "实例：消费摄影 · ADAS · 工业外观质检",
            ],
        ),
        (
            "5. 红外全家族 (780–10⁶ nm)", "#dc2626", "#fff1f2",
            [
                "聚焦：玻璃(NIR/SWIR) · Ge/ZnSe(LWIR)",
                "探测：硅(≤1107nm) · InGaAs · 微测热计",
                "机理：主动反射透视 vs 9660nm 自发辐射",
                "实例：850/940nm夜视 · 硅片透视 · 测温",
            ],
        ),
        (
            "6. 太赫兹 (10⁵–10⁷ nm)", "#d97706", "#fffbeb",
            [
                "聚焦：高阻硅/PTFE 透镜 · 抛物面镜",
                "探测：THz-TDS 光电导天线 · 微测热计",
                "机理：穿透衣物塑料 · 水强吸收 · 采相位",
                "实例：人体无辐射安检 · 古画分层检测",
            ],
        ),
        (
            "7. 微波/毫米波 (10⁶–10⁹ nm)", "#0891b2", "#ecfeff",
            [
                "聚焦：相控阵 MIMO · 合成孔径 SAR",
                "探测：天线感应电流直接 I/Q 采振幅相位",
                "机理：主动发射回波测距 · 多普勒测速",
                "实例：77GHz(~3.9×10⁶nm)车雷 · 穿云SAR",
            ],
        ),
        (
            "8. 射电波 (> 10⁹ nm, ≥1 m)", "#334155", "#f8fafc",
            [
                "聚焦：抛物面干涉阵 · 梯度磁场编码",
                "探测：超外差接收机 + VLBI / 傅里叶重建",
                "机理：相干长基线干涉 / 质子核自旋共振",
                "实例：FAST/黑洞 VLBI · 医用 MRI 脑成像",
            ],
        ),
    ]

    cw, ch = 214, 174
    for idx, (title, col, bg, bullets) in enumerate(cards):
        row = idx // 4
        col_i = idx % 4
        x = 24 + col_i * 226
        y = 166 + row * 188
        draw_panel(parts, x, y, cw, ch, title, stroke=col, fill=bg, title_color=col)
        for bi, line in enumerate(bullets):
            yy = y + 48 + bi * 31
            parts.append(f'  <rect x="{x + 10}" y="{yy - 16}" width="{cw - 20}" height="24" rx="5" fill="#ffffff" stroke="#e2e8f0"/>')
            parts.append(f'  <text x="{x + 17}" y="{yy}" font-size="9.5" fill="#1e293b">{esc(line)}</text>')

    parts.append("</svg>")
    (assets_dir / "01_em_spectrum_imaging_map.svg").write_text("\n".join(parts), encoding="utf-8")
