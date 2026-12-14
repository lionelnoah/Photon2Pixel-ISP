"""Stage 1 bilingual educational SVGs — Part 1 (Overview & Sections A1–A6, #1–#13)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from stage1_physics import (
    brewster_angle_deg,
    cie1931_xyz_bar,
    fresnel_reflectance,
    photopic_v_lambda,
    planck_spectral_radiance,
)
from svg_helpers import (
    MONO_STACK,
    draw_axes,
    draw_dim_bar,
    draw_panel,
    esc,
    map_x,
    map_y,
    polyline_points,
    svg_header,
)


def gen_00_photon_relay_journey_map(assets_dir: Path) -> None:
    """#1: 8-station 'Photon Relay Baton' full imaging chain schematic."""
    w, h = 940, 470
    parts = svg_header(
        w,
        h,
        "“光子接力棒”全链路全景图：八站如何把物理世界变成 RAW",
        "核心法则：光子在第六站被硅吸收时传播即告终结，场景信息由电子→电压→数字编码接力传递",
    )

    # Top bar: Carrier zones
    parts.append('  <rect x="24" y="62" width="560" height="26" rx="6" fill="#eef2ff" stroke="#6366f1"/>')
    parts.append('  <text x="304" y="79" text-anchor="middle" font-size="11.5" font-weight="800" fill="#4338ca">光学与电磁场段（信息载体：光子流率 · 光谱 · 偏振 · 波前相位）</text>')
    parts.append('  <rect x="594" y="62" width="106" height="26" rx="6" fill="#fef2f2" stroke="#e11d48"/>')
    parts.append('  <text x="647" y="79" text-anchor="middle" font-size="11" font-weight="800" fill="#be123c">🔥 交棒瞬间</text>')
    parts.append('  <rect x="708" y="62" width="208" height="26" rx="6" fill="#ecfdf5" stroke="#059669"/>')
    parts.append('  <text x="812" y="79" text-anchor="middle" font-size="11.5" font-weight="800" fill="#047857">电荷与数字段（电子→电压→DN）</text>')

    stations = [
        ("第一站 · 光源", "能量生光", "电/热/光→光子\n输出 SPD 光谱", "#f59e0b", "#fffbeb", "效率损耗\n频闪/线宽"),
        ("第二站 · 传播", "形成照明", "到达物体表面\n辐照度 E_obj", "#eab308", "#fefce8", "距离衰减\n非目标杂光"),
        ("第三站 · 物体", "调制光谱/方向", "选择反射/荧光\n出射 L_obj(ω)", "#10b981", "#ecfdf5", "镜面眩光\n对比度不足"),
        ("第四站 · 镜头", "空间映射", "入瞳聚光成像\nE_img ∝ 1/N²", "#06b6d4", "#ecfeff", "PSF 模糊\n像差/渐晕"),
        ("第五站 · 滤光", "筛选进硅光子", "IR-cut / OLPF\n微透镜 + CFA", "#3b82f6", "#eff6ff", "CRA 偏色\nIR 污染"),
        ("第六站 · 硅芯", "光子消亡·电子接棒", "hν≥1.12eV 激发\ne⁻/h⁺ 对与收集", "#e11d48", "#fff1f2", "吸收深度串扰\n复合损失"),
        ("第七站 · 读出", "电荷→电压→ADC", "PPD→FD→CDS\nK=q/(C·ΔV)", "#8b5cf6", "#f5f3ff", "kTC / Read 噪声\n满阱 FWC 饱和"),
        ("第八站 · RAW/ISP", "数字编码→重建", "Bayer RAW+元数据\n进入 ISP 管线", "#0f172a", "#f1f5f9", "位序/Stride错\n混叠伪彩"),
    ]

    # Row 1: stations 1-4 (left to right), Row 2: stations 5-8 (left to right)
    cw, ch = 204, 140
    gap_x = 24
    for idx, (st, sub, body, col, bg, loss) in enumerate(stations):
        row = idx // 4
        col_i = idx % 4
        x = 26 + col_i * (cw + gap_x)
        y = 104 + row * 174
        parts.append(f'  <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'  <rect x="{x}" y="{y}" width="{cw}" height="28" rx="10" fill="{col}"/>')
        parts.append(f'  <rect x="{x}" y="{y+16}" width="{cw}" height="12" fill="{col}"/>')
        parts.append(f'  <text x="{x + cw/2}" y="{y+19}" text-anchor="middle" font-size="12" font-weight="800" fill="#ffffff">{esc(st)}</text>')
        parts.append(f'  <text x="{x + cw/2}" y="{y+47}" text-anchor="middle" font-size="11.5" font-weight="800" fill="{col}">{esc(sub)}</text>')
        for li, line in enumerate(body.split("\n")):
            parts.append(f'  <text x="{x + cw/2}" y="{y + 66 + li*16}" text-anchor="middle" font-size="10.5" fill="#1e293b">{esc(line)}</text>')
        parts.append(f'  <rect x="{x+10}" y="{y+94}" width="{cw-20}" height="38" rx="6" fill="#ffffff" stroke="#e2e8f0"/>')
        for li, line in enumerate(loss.split("\n")):
            parts.append(f'  <text x="{x + cw/2}" y="{y + 109 + li*14}" text-anchor="middle" font-size="9.5" font-weight="600" fill="#64748b">⚠ 限制：{esc(line) if li==0 else esc(line)}</text>')

        if col_i < 3:
            ax1 = x + cw + 2
            ax2 = x + cw + gap_x - 3
            ay = y + ch / 2
            parts.append(f'  <line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="#475569" stroke-width="2.2" marker-end="url(#arr-slate)"/>')

    # Connector from station 4 down to station 5
    parts.append('  <path d="M 812 244 L 812 260 L 128 260 L 128 274" fill="none" stroke="#475569" stroke-width="2.2" stroke-dasharray="5 3" marker-end="url(#arr-slate)"/>')
    parts.append('  <rect x="355" y="250" width="230" height="20" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>')
    parts.append('  <text x="470" y="264" text-anchor="middle" font-size="10.5" font-weight="700" fill="#334155">穿过镜头出瞳，进入像素微光学世界 ↓</text>')

    # Bottom summary banner
    parts.append('  <rect x="26" y="428" width="888" height="28" rx="7" fill="#f1f5f9" stroke="#cbd5e1"/>')
    parts.append('  <text x="470" y="446" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">排障铁律：当图像异常（偏色/模糊/噪点/条纹）时，必须逆着接力链追问“信息在哪一站已经丢失”，而非期待下游 ISP 凭空变魔术。</text>')

    parts.append("</svg>")
    (assets_dir / "00_photon_relay_journey_map.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_00_energy_to_light_mechanisms(assets_dir: Path) -> None:
    """#2: 5 physical emission mechanisms & why input electric power != useful photon output."""
    w, h = 920, 450
    parts = svg_header(
        w,
        h,
        "第一站微观机制：五种能量如何跨出“发射光子”这一步？",
        "核心洞察：能源类型（电/热/化/光）不直接决定颜色与相干性，真正决定输出特性的是中间发光物理机制",
    )

    cards = [
        (24, 66, 280, 175, "#4f46e5", "#eef2ff", "1. LED · 电致辐射复合", [
            "外加电流注入电子(e⁻)与空穴(h⁺)",
            "导带→价带辐射复合释放 hν ≈ E_g",
            "⚡ 部分变热（非辐射复合）+ 封装全反射困光",
            "光谱：有限宽度谱带（如红光 ~625 nm）",
        ]),
        (320, 66, 280, 175, "#dc2626", "#fef2f2", "2. 激光 · 泵浦 + 受激辐射", [
            "泵浦先蓄能建立粒子数反转",
            "已有光子诱导复制同相位/偏振/方向光子",
            "谐振腔反馈反复放大特定光学模式",
            "特点：极窄线宽、强相干 → 粗糙面易出散斑",
        ]),
        (616, 66, 280, 175, "#d97706", "#fffbeb", "3. 热辐射 · 热振动连续黑体谱", [
            "灯丝或物体因温度 T 发生热激发辐射",
            "并非孤立两能级跃迁，覆盖极宽连续波长",
            "室温(300 K)峰在 ~9660 nm 长波红外",
            "升温(3000 K+)才进入可见光（红热→白热）",
        ]),
        (24, 256, 428, 172, "#0891b2", "#ecfeff", "4. 荧光转换（Stokes Shift）与白光 LED 秘密", [
            "材料吸收高能短波光子 → 先晶格弛豫损失少量能量 → 再发射新低能长波光子",
            "⚠ 原光子已死！发出的是新光子，总能量必须小于原光子（波长变长）",
            "白光 LED 常用「蓝光芯片 + 黄色荧光粉」混出白光 → 光谱呈双峰而非平坦连续谱",
        ]),
        (468, 256, 428, 172, "#059669", "#ecfdf5", "5. 气体放电与化学发光（+ 为什么灯功率 ≠ 到像素光量）", [
            "放电灯：电场加速电子撞击气体原子激发跃迁，输出尖锐分立谱线（受气压展宽）",
            "化学发光：化学反应产物直接处于激发态跃迁发光（冷光源如荧光棒；火焰混有热颗粒）",
            "💡 功率换算账本：电功率(W) × 电光效率 → 总辐射功率 → 方向/滤波裁剪 → 目标有效光",
        ]),
    ]

    for x, y, pw, ph, col, bg, title, bullets in cards:
        draw_panel(parts, x, y, pw, ph, title, stroke=col, fill=bg, title_color=col)
        # Mini schematic badge inside top-right or middle
        for bi, line in enumerate(bullets):
            yy = y + 48 + bi * 28
            parts.append(f'  <rect x="{x+12}" y="{yy-14}" width="{pw-24}" height="23" rx="5" fill="#ffffff" fill-opacity="0.88" stroke="#e2e8f0"/>')
            parts.append(f'  <text x="{x+20}" y="{yy+1}" font-size="10.5" fill="#1e293b">{esc(line)}</text>')

    parts.append("</svg>")
    (assets_dir / "00_energy_to_light_mechanisms.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_four_light_models(assets_dir: Path) -> None:
    """#3 (Upgraded Bilingual): 2x2 complementary models of light along one imaging chain."""
    w, h = 880, 470
    parts = svg_header(
        w,
        h,
        "光的四种互补物理模型：同一束光在成像链路上的四个侧面",
        "它们不是四种不同的光，而是解决不同工程问题时选用的四副物理学“眼镜”",
    )

    panels = [
        (24, 62, 408, 186, "#4f46e5", "#eef2ff", "1. 几何光学（Geometric Optics · 光往哪里走？）"),
        (448, 62, 408, 186, "#0891b2", "#ecfeff", "2. 波动光学（Wave Optics · 相位 · 衍射 · 偏振）"),
        (24, 264, 408, 186, "#d97706", "#fffbeb", "3. 量子描述（Quantum · 离散光子与散粒起伏）"),
        (448, 264, 408, 186, "#059669", "#ecfdf5", "4. 半导体物理（Semiconductor · 吸光生成电信号）"),
    ]
    for x, y, pw, ph, col, bg, title in panels:
        draw_panel(parts, x, y, pw, ph, title, stroke=col, fill=bg, title_color=col)

    # Panel 1: Ray tracing
    parts.append('  <line x1="58" y1="192" x2="404" y2="192" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    parts.append('  <line x1="82" y1="192" x2="82" y2="118" stroke="#0f172a" stroke-width="2.8"/>')
    parts.append('  <polygon points="82,110 77,120 87,120" fill="#0f172a"/>')
    parts.append('  <text x="82" y="210" text-anchor="middle" font-size="10.5" font-weight="700" fill="#334155">物体 (u)</text>')
    parts.append('  <ellipse cx="222" cy="152" rx="11" ry="50" fill="#c7d2fe" stroke="#4f46e5" stroke-width="2"/>')
    parts.append('  <text x="222" y="218" text-anchor="middle" font-size="10.5" font-weight="700" fill="#4338ca">镜头 (f, D)</text>')
    for py in (118, 152, 184):
        parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="1.6" points="82,118 222,{py} 348,182"/>')
    parts.append('  <line x1="348" y1="106" x2="348" y2="202" stroke="#0f172a" stroke-width="2.4"/>')
    parts.append('  <circle cx="286" cy="152" r="3.5" fill="#e11d48"/>')
    parts.append('  <text x="286" y="143" text-anchor="middle" font-size="10.5" font-weight="800" fill="#e11d48">F\'</text>')
    parts.append('  <text x="348" y="218" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0f172a">像面 (v) · FOV</text>')
    parts.append('  <text x="228" y="238" text-anchor="middle" font-size="10" fill="#4338ca">管：焦距 f、对焦位置 v、视野 FOV 与光圈光锥</text>')

    # Panel 2: Wave optics
    wave_pts = [f"{468 + i * 2.0:.1f},{155 + 24 * math.sin(i * 0.35) * math.exp(-((i - 45) / 36) ** 2):.1f}" for i in range(90)]
    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="2.2" points="{" ".join(wave_pts)}"/>')
    parts.append('  <line x1="674" y1="100" x2="674" y2="140" stroke="#0f172a" stroke-width="4.5"/>')
    parts.append('  <line x1="674" y1="170" x2="674" y2="210" stroke="#0f172a" stroke-width="4.5"/>')
    airy_pts = []
    for i in range(81):
        u_val = (i - 40) * 0.12
        amp = 1.0 if abs(u_val) < 1e-6 else (math.sin(math.pi * u_val) / (math.pi * u_val)) ** 2
        airy_pts.append(f"{815 - amp * 90:.1f},{102 + i * 1.32:.1f}")
    parts.append('  <line x1="815" y1="100" x2="815" y2="210" stroke="#94a3b8"/>')
    parts.append(f'  <polyline fill="none" stroke="#0284c7" stroke-width="2.2" points="{" ".join(airy_pts)}"/>')
    parts.append('  <text x="556" y="216" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0e7490">相位 Δφ 与偏振矢量</text>')
    parts.append('  <text x="758" y="222" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0e7490">Airy 衍射斑 (2.44λN)</text>')
    parts.append('  <text x="652" y="238" text-anchor="middle" font-size="10" fill="#0e7490">管：干涉条纹、小光圈衍射模糊与偏振去反光</text>')

    # Panel 3: Quantum Poisson
    for px, py in [(62, 326), (96, 352), (130, 316), (162, 358), (194, 336)]:
        parts.append(f'  <circle cx="{px}" cy="{py}" r="5.5" fill="#f59e0b" stroke="#b45309" stroke-width="1.2"/>')
        parts.append(f'  <line x1="{px-24}" y1="{py}" x2="{px-8}" y2="{py}" stroke="#f59e0b" stroke-width="1.5" stroke-dasharray="3 2"/>')
    parts.append('  <text x="128" y="398" text-anchor="middle" font-size="10.5" font-weight="700" fill="#92400e">能量颗粒：E_γ = hν = hc/λ₀</text>')
    probs = [0.08, 0.18, 0.30, 0.38, 0.36, 0.25, 0.14, 0.06]
    for i, pval in enumerate(probs):
        bx = 248 + i * 19
        bh = pval * 195
        parts.append(f'  <rect x="{bx}" y="{400-bh:.1f}" width="14" height="{bh:.1f}" rx="2" fill="#f59e0b" opacity="0.88"/>')
    parts.append('  <text x="322" y="420" text-anchor="middle" font-size="10.5" font-weight="700" fill="#92400e">Poisson(μ) → 散粒噪声 √μ</text>')
    parts.append('  <text x="228" y="438" text-anchor="middle" font-size="10" fill="#92400e">管：为何恒定光源下每帧光子计数仍随机涨落</text>')

    # Panel 4: Semiconductor
    parts.append('  <rect x="468" y="308" width="220" height="24" rx="4" fill="#a7f3d0" stroke="#059669"/>')
    parts.append('  <text x="598" y="324" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">导带 Conduction Band (E_c)</text>')
    parts.append('  <rect x="468" y="382" width="220" height="24" rx="4" fill="#d1fae5" stroke="#059669"/>')
    parts.append('  <text x="598" y="398" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">价带 Valence Band (E_v)</text>')
    parts.append('  <line x1="564" y1="380" x2="564" y2="338" stroke="#dc2626" stroke-width="2.2" stroke-dasharray="3 2" marker-end="url(#arr-rose)"/>')
    parts.append('  <text x="574" y="362" font-size="10.5" font-weight="800" fill="#dc2626">hν ≥ 1.12 eV</text>')
    parts.append('  <circle cx="486" cy="320" r="7" fill="#2563eb"/><text x="486" y="323.5" text-anchor="middle" font-size="9" font-weight="700" fill="#fff">e⁻</text>')
    parts.append('  <circle cx="486" cy="394" r="7" fill="#fff" stroke="#dc2626" stroke-width="1.8"/><text x="486" y="397.5" text-anchor="middle" font-size="9" font-weight="700" fill="#dc2626">h⁺</text>')
    parts.append('  <rect x="708" y="308" width="130" height="98" rx="6" fill="#ffffff" stroke="#10b981"/>')
    parts.append('  <text x="773" y="328" text-anchor="middle" font-size="10.5" font-weight="800" fill="#065f46">有效收集 (QE)</text>')
    parts.append('  <text x="773" y="348" text-anchor="middle" font-size="10" fill="#334155">电场漂移 + 扩散</text>')
    parts.append('  <text x="773" y="366" text-anchor="middle" font-size="10" fill="#334155">− 缺陷复合损失</text>')
    parts.append('  <text x="773" y="390" text-anchor="middle" font-size="10.5" font-weight="800" fill="#059669">→ 电荷 Q → RAW</text>')
    parts.append('  <text x="652" y="438" text-anchor="middle" font-size="10" fill="#065f46">管：吸收深度 α(λ)、红外截止与光电二极管收集</text>')

    parts.append("</svg>")
    (assets_dir / "01_four_light_models.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_geometric_optics_concepts(assets_dir: Path) -> None:
    """#4 (Upgraded Bilingual): 3-panel geometric optics visual guide."""
    w, h = 920, 680
    parts = svg_header(
        w,
        h,
        "几何光学深度图解：主平面 H/H'、焦平面 F' vs 像面 v、为何改物距 u 像面会动",
        "澄清三大经典直觉误区：焦距 ≠ 镜筒长度 · F' ≠ 万能清晰像面 · 光圈只调进光锥不改 FOV",
    )

    # Panel A
    draw_panel(parts, 24, 62, 872, 194, "A. 薄透镜（H = H' 合一）vs 多片镜头（H 与 H' 分离于镜筒内）与有效焦距 f（H' → F'）", "#4f46e5", "#f8fafc", "#4338ca")
    ay = 152
    parts.append(f'  <line x1="40" y1="{ay}" x2="415" y2="{ay}" stroke="#94a3b8" stroke-dasharray="5 3"/>')
    parts.append('  <ellipse cx="190" cy="152" rx="8" ry="44" fill="#c7d2fe" stroke="#4f46e5" stroke-width="1.8"/>')
    parts.append('  <line x1="190" y1="100" x2="190" y2="204" stroke="#4338ca" stroke-width="1.4" stroke-dasharray="3 2"/>')
    parts.append('  <text x="190" y="96" text-anchor="middle" font-size="10.5" font-weight="800" fill="#4338ca">H = H\'</text>')
    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="1.8" points="48,120 190,120 315,{ay} 375,174"/>')
    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="1.8" points="48,184 190,184 315,{ay} 375,130"/>')
    parts.append(f'  <circle cx="315" cy="{ay}" r="4" fill="#e11d48"/>')
    parts.append(f'  <text x="315" y="{ay-10}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#dc2626">F\' (∞ 焦点)</text>')
    draw_dim_bar(parts, 190, 315, 222, "#dc2626", "有效焦距 f (H' → F')", 15)
    parts.append('  <text x="115" y="113" text-anchor="middle" font-size="10" font-weight="700" fill="#0e7490">∞ 平行入射光</text>')

    parts.append('  <line x1="435" y1="92" x2="435" y2="244" stroke="#cbd5e1" stroke-dasharray="4 4"/>')

    parts.append(f'  <line x1="455" y1="{ay}" x2="880" y2="{ay}" stroke="#94a3b8" stroke-dasharray="5 3"/>')
    parts.append('  <rect x="555" y="108" width="145" height="88" rx="8" fill="#e2e8f0" fill-opacity="0.55" stroke="#64748b" stroke-width="1.8"/>')
    parts.append('  <text x="627" y="102" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">物理镜筒外壳 (前镜面→后座)</text>')
    parts.append('  <line x1="590" y1="108" x2="590" y2="196" stroke="#4338ca" stroke-width="1.6" stroke-dasharray="3 2"/>')
    parts.append('  <line x1="660" y1="108" x2="660" y2="196" stroke="#4f46e5" stroke-width="1.6" stroke-dasharray="3 2"/>')
    parts.append('  <text x="590" y="209" text-anchor="middle" font-size="10" font-weight="800" fill="#4338ca">物方 H</text>')
    parts.append('  <text x="660" y="209" text-anchor="middle" font-size="10" font-weight="800" fill="#4f46e5">像方 H\'</text>')
    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="1.8" points="465,122 660,122 785,{ay}"/>')
    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="1.8" points="465,182 660,182 785,{ay}"/>')
    parts.append(f'  <circle cx="785" cy="{ay}" r="4" fill="#e11d48"/>')
    parts.append(f'  <text x="785" y="{ay-10}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#dc2626">F\'</text>')
    draw_dim_bar(parts, 465, 555, 224, "#0284c7", "WD (前外壳→物)", 15)
    draw_dim_bar(parts, 660, 785, 224, "#dc2626", "f (H'→F', 非镜筒长)", 15)
    parts.append('  <text x="842" y="142" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">Sensor 放 F\'</text>')
    parts.append('  <text x="842" y="156" text-anchor="middle" font-size="10" font-weight="700" fill="#dc2626">仅 u→∞ 时清晰</text>')

    # Panel B
    draw_panel(parts, 24, 270, 872, 228, "B. 为什么物距 u 越近，清晰像面 v 会被推得越靠后？（透镜折光本领 1/f 恒定 = 1/u + 1/v）", "#d97706", "#fffbeb", "#b45309")
    by, lx, fp_b = 382, 360, 500
    parts.append(f'  <line x1="45" y1="{by}" x2="875" y2="{by}" stroke="#94a3b8" stroke-dasharray="5 3"/>')
    parts.append(f'  <ellipse cx="{lx}" cy="{by}" rx="9" ry="72" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>')
    parts.append(f'  <line x1="{fp_b}" y1="306" x2="{fp_b}" y2="456" stroke="#e11d48" stroke-width="1.6" stroke-dasharray="4 3"/>')
    parts.append(f'  <circle cx="{fp_b}" cy="{by}" r="4.5" fill="#e11d48"/>')
    parts.append(f'  <text x="{fp_b}" y="302" text-anchor="middle" font-size="10.5" font-weight="800" fill="#dc2626">固定焦平面 F\' (v = f)</text>')

    u_far_x, u_near_x, tip_y = 55, 120, 346
    v_far_x = 360 + (140 * 305) / (305 - 140)
    img_far_y = by + 36 * ((v_far_x - lx) / (lx - u_far_x))
    v_near_x = 360 + (140 * 240) / (240 - 140)
    img_near_y = by + 36 * ((v_near_x - lx) / (lx - u_near_x))

    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="2.2" points="48,{tip_y} {lx},{tip_y} {fp_b},{by} {v_near_x:.1f},{img_near_y:.1f} 730,{(by + (36/140)*(730-fp_b)):.1f}"/>')
    parts.append(f'  <line x1="{u_far_x}" y1="{by}" x2="{u_far_x}" y2="{tip_y}" stroke="#475569" stroke-width="2.6"/>')
    parts.append(f'  <text x="{u_far_x+4}" y="{by+16}" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">远物 u</text>')
    parts.append(f'  <polyline fill="none" stroke="#059669" stroke-width="1.8" stroke-dasharray="5 3" points="{u_far_x},{tip_y} {lx},{by} {v_far_x:.1f},{img_far_y:.1f}"/>')
    parts.append(f'  <line x1="{v_far_x:.1f}" y1="326" x2="{v_far_x:.1f}" y2="452" stroke="#059669" stroke-width="2"/>')
    parts.append(f'  <circle cx="{v_far_x:.1f}" cy="{img_far_y:.1f}" r="4" fill="#059669"/>')
    parts.append(f'  <text x="{v_far_x:.1f}" y="468" text-anchor="middle" font-size="10" font-weight="700" fill="#059669">远物像面 v</text>')

    parts.append(f'  <line x1="{u_near_x}" y1="{by}" x2="{u_near_x}" y2="{tip_y}" stroke="#0f172a" stroke-width="2.8"/>')
    parts.append(f'  <text x="{u_near_x}" y="{by+16}" text-anchor="middle" font-size="10" font-weight="700" fill="#0f172a">近物 u</text>')
    parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="2" points="{u_near_x},{tip_y} {lx},{by} {v_near_x:.1f},{img_near_y:.1f}"/>')
    parts.append(f'  <line x1="{v_near_x:.1f}" y1="322" x2="{v_near_x:.1f}" y2="452" stroke="#4f46e5" stroke-width="2.2"/>')
    parts.append(f'  <circle cx="{v_near_x:.1f}" cy="{img_near_y:.1f}" r="4.5" fill="#4f46e5"/>')
    parts.append(f'  <text x="{v_near_x:.1f}" y="316" text-anchor="middle" font-size="10" font-weight="800" fill="#4338ca">近物像面 (更靠后!)</text>')

    parts.append(f'  <line x1="{v_far_x+6:.1f}" y1="340" x2="{v_near_x-8:.1f}" y2="340" stroke="#db2777" stroke-width="2" marker-end="url(#arr-rose)"/>')
    parts.append(f'  <text x="{(v_far_x+v_near_x)/2:.1f}" y="332" text-anchor="middle" font-size="10" font-weight="800" fill="#db2777">后退!</text>')

    parts.append('  <rect x="738" y="308" width="146" height="170" rx="8" fill="#ffffff" stroke="#f59e0b"/>')
    for idx, (txt, col, bold) in enumerate([
        ("几何因果链：", "#b45309", True),
        ("① 平行光线必过固定 F'", "#334155", False),
        ("   其出射斜率恒定不变", "#334155", False),
        ("② 物点靠前时，过镜心", "#334155", False),
        ("   主光线向下倾斜更陡", "#334155", False),
        ("③ 两线斜率更接近，", "#334155", False),
        ("   交点 v 被拖得更靠后!", "#4338ca", True),
        ("→ 拍近物若仍停在 F'", "#dc2626", True),
        ("   必然发生离焦模糊!", "#dc2626", True),
    ]):
        parts.append(f'  <text x="748" y="{328 + idx*17}" font-size="10" font-weight="{"700" if bold else "400"}" fill="{col}">{esc(txt)}</text>')

    # Panel C
    draw_panel(parts, 24, 512, 872, 152, "C. FOV 与光阑职责分离：缩光圈裁窄进光锥（控亮度和景深 ∝ 1/N²），完全不改变几何视野 FOV", "#059669", "#ecfdf5", "#065f46")
    cy = 598
    parts.append(f'  <line x1="45" y1="{cy}" x2="415" y2="{cy}" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    parts.append('  <text x="230" y="554" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">大光圈 (如 f/2.0)：宽敞的边缘光锥</text>')
    parts.append('  <line x1="70" y1="560" x2="70" y2="636" stroke="#0f172a" stroke-width="2.5"/>')
    parts.append('  <line x1="210" y1="556" x2="210" y2="568" stroke="#f59e0b" stroke-width="5"/>')
    parts.append('  <line x1="210" y1="628" x2="210" y2="640" stroke="#f59e0b" stroke-width="5"/>')
    parts.append(f'  <polygon points="70,{cy} 210,568 370,{cy} 210,628" fill="#f59e0b" fill-opacity="0.22" stroke="#f59e0b" stroke-width="1.6"/>')
    parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="1.7" points="70,560 210,{cy} 370,624"/>')
    parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="1.7" points="70,636 210,{cy} 370,572"/>')
    parts.append('  <rect x="370" y="570" width="6" height="56" fill="#059669"/>')

    parts.append(f'  <line x1="485" y1="{cy}" x2="860" y2="{cy}" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    parts.append('  <text x="672" y="554" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">小光圈 (如 f/11)：紫线 FOV 不变，黄锥变窄</text>')
    parts.append('  <line x1="510" y1="560" x2="510" y2="636" stroke="#0f172a" stroke-width="2.5"/>')
    parts.append('  <line x1="650" y1="556" x2="650" y2="588" stroke="#f59e0b" stroke-width="5"/>')
    parts.append('  <line x1="650" y1="608" x2="650" y2="640" stroke="#f59e0b" stroke-width="5"/>')
    parts.append(f'  <polygon points="510,{cy} 650,588 810,{cy} 650,608" fill="#f59e0b" fill-opacity="0.32" stroke="#f59e0b" stroke-width="1.6"/>')
    parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="1.7" points="510,560 650,{cy} 810,624"/>')
    parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="1.7" points="510,636 650,{cy} 810,572"/>')
    parts.append('  <rect x="810" y="570" width="6" height="56" fill="#059669"/>')
    parts.append('  <text x="460" y="654" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">紫线主光线决定视野宽度 W = S_w / |m|（收光圈不改 W）；黄锥决定进光量（∝ 1/N²）与离焦斑大小</text>')

    parts.append("</svg>")
    (assets_dir / "01_geometric_optics_concepts.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_wave_optics_mechanisms(assets_dir: Path) -> None:
    """#5: Wave optics 4-panel diagram (Interference, Diffraction, Polarization, Refraction)."""
    w, h = 920, 480
    parts = svg_header(
        w,
        h,
        "波动光学四大机理：为什么光会干涉条纹、穿孔扩散、只留单向振动以及折弯前行？",
        "核心钥匙：光不是互不干扰的弹珠，而是具有振幅、相位 Δφ 与电场振动方向的电磁波",
    )

    panels = [
        (24, 64, 426, 192, "#0891b2", "#ecfeff", "1. 干涉（Interference）：先叠加电场，再平方得到光强"),
        (470, 64, 426, 192, "#4f46e5", "#eef2ff", "2. 衍射（Diffraction）：有限孔径内子波相干扩散"),
        (24, 270, 426, 190, "#db2777", "#fdf2f8", "3. 偏振（Polarization）：横波振动方向与 Malus 定律"),
        (470, 270, 426, 190, "#059669", "#ecfdf5", "4. 折射（Refraction）：波前转向，但频率与单光子能量不变"),
    ]
    for x, y, pw, ph, col, bg, title in panels:
        draw_panel(parts, x, y, pw, ph, title, stroke=col, fill=bg, title_color=col)

    # Panel 1: Constructive vs Destructive wave addition
    xs1 = np.linspace(0, 2 * math.pi, 60)
    # Top row: in-phase (Δφ=0)
    p1 = " ".join(f"{44 + i * 2.0:.1f},{122 - 14 * math.sin(v):.1f}" for i, v in enumerate(xs1))
    p2 = " ".join(f"{182 + i * 2.0:.1f},{122 - 28 * math.sin(v):.1f}" for i, v in enumerate(xs1))
    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="2" points="{p1}"/>')
    parts.append('  <text x="172" y="126" text-anchor="middle" font-size="13" font-weight="800" fill="#0891b2">→</text>')
    parts.append(f'  <polyline fill="none" stroke="#0369a1" stroke-width="2.4" points="{p2}"/>')
    parts.append('  <text x="315" y="120" font-size="10.5" font-weight="700" fill="#0369a1">同相 Δφ=0：振幅翻倍 → 4× 光强</text>')
    # Bottom row: out-of-phase (Δφ=π)
    q1 = " ".join(f"{44 + i * 2.0:.1f},{190 - 14 * math.sin(v):.1f}" for i, v in enumerate(xs1))
    q2 = " ".join(f"{44 + i * 2.0:.1f},{190 + 14 * math.sin(v):.1f}" for i, v in enumerate(xs1))
    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="2" points="{q1}"/>')
    parts.append(f'  <polyline fill="none" stroke="#f59e0b" stroke-width="2" stroke-dasharray="3 2" points="{q2}"/>')
    parts.append('  <text x="172" y="194" text-anchor="middle" font-size="13" font-weight="800" fill="#dc2626">→</text>')
    parts.append('  <line x1="184" y1="190" x2="300" y2="190" stroke="#dc2626" stroke-width="2.5"/>')
    parts.append('  <text x="315" y="188" font-size="10.5" font-weight="700" fill="#dc2626">反相 Δφ=π：局部抵消为 0（暗纹）</text>')
    parts.append('  <text x="237" y="242" text-anchor="middle" font-size="10" fill="#0e7490">并非能量消灭：暗处能量被重新搬运到了亮条纹处（I = I₁+I₂+2√(I₁I₂)cosΔφ）</text>')

    # Panel 2: Wide aperture vs narrow aperture diffraction
    parts.append('  <text x="580" y="112" text-anchor="middle" font-size="10.5" font-weight="700" fill="#334155">大光圈 / 宽缝 (a 较大)</text>')
    parts.append('  <line x1="560" y1="120" x2="560" y2="132" stroke="#0f172a" stroke-width="4"/>')
    parts.append('  <line x1="560" y1="176" x2="560" y2="188" stroke="#0f172a" stroke-width="4"/>')
    parts.append('  <polygon points="560,132 650,148 650,160 560,176" fill="#6366f1" fill-opacity="0.25"/>')
    parts.append('  <text x="615" y="210" text-anchor="middle" font-size="10" font-weight="700" fill="#4338ca">扩展角 λ/a 小 → 焦斑尖锐</text>')

    parts.append('  <text x="775" y="112" text-anchor="middle" font-size="10.5" font-weight="700" fill="#334155">小光圈 / 窄缝 (a 极小)</text>')
    parts.append('  <line x1="740" y1="120" x2="740" y2="148" stroke="#0f172a" stroke-width="4"/>')
    parts.append('  <line x1="740" y1="160" x2="740" y2="188" stroke="#0f172a" stroke-width="4"/>')
    parts.append('  <polygon points="740,148 845,116 845,192 740,160" fill="#e11d48" fill-opacity="0.22"/>')
    parts.append('  <text x="795" y="210" text-anchor="middle" font-size="10" font-weight="700" fill="#be123c">扩展角 λ/a 大 → 模糊展宽!</text>')
    parts.append('  <text x="683" y="242" text-anchor="middle" font-size="10" fill="#4338ca">并非光子“撞到光圈边缘被弹歪”，而是孔径内波前子波干涉展宽（Airy 斑 = 2.44λN）</text>')

    # Panel 3: Polarization + Malus
    parts.append('  <line x1="48" y1="365" x2="424" y2="365" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    # Unpolarized multi-arrows
    cx0, cy0 = 86, 365
    for ang in (0, 45, 90, 135):
        dx = 22 * math.cos(math.radians(ang))
        dy = 22 * math.sin(math.radians(ang))
        parts.append(f'  <line x1="{cx0-dx:.1f}" y1="{cy0-dy:.1f}" x2="{cx0+dx:.1f}" y2="{cy0+dy:.1f}" stroke="#64748b" stroke-width="2"/>')
    parts.append('  <text x="86" y="410" text-anchor="middle" font-size="10" fill="#475569">自然光 (各方向混合)</text>')
    # Vertical polarizer
    parts.append('  <rect x="165" y="325" width="16" height="80" rx="3" fill="#fbcfe8" stroke="#db2777" stroke-width="1.8"/>')
    parts.append('  <line x1="173" y1="333" x2="173" y2="397" stroke="#db2777" stroke-width="1.8"/>')
    parts.append('  <text x="173" y="418" text-anchor="middle" font-size="9.5" font-weight="700" fill="#be185d">起偏片 (0°)</text>')
    # Vertical polarized
    parts.append('  <line x1="240" y1="338" x2="240" y2="392" stroke="#db2777" stroke-width="2.6"/>')
    parts.append('  <text x="240" y="410" text-anchor="middle" font-size="10" font-weight="700" fill="#be185d">线偏振 (光强减半)</text>')
    # Analyzer at theta
    parts.append('  <rect x="312" y="325" width="16" height="80" rx="3" fill="#e0e7ff" stroke="#4f46e5" stroke-width="1.8"/>')
    parts.append('  <line x1="314" y1="342" x2="326" y2="388" stroke="#4f46e5" stroke-width="1.8"/>')
    parts.append('  <text x="320" y="418" text-anchor="middle" font-size="9.5" font-weight="700" fill="#4338ca">检偏片 (夹角 θ)</text>')
    parts.append('  <text x="392" y="358" text-anchor="middle" font-size="11" font-weight="800" fill="#be185d">I·cos²θ</text>')
    parts.append('  <text x="392" y="376" text-anchor="middle" font-size="9.5" fill="#475569">θ=90° 全消光</text>')
    parts.append('  <text x="237" y="446" text-anchor="middle" font-size="10" fill="#be185d">Malus 定律：工业交叉偏振片可大幅滤除保留特定方向的镜面眩光</text>')

    # Panel 4: Refraction wavefront bending
    parts.append('  <rect x="490" y="365" width="386" height="65" fill="#d1fae5" opacity="0.55"/>')
    parts.append('  <line x1="490" y1="365" x2="876" y2="365" stroke="#059669" stroke-width="2"/>')
    parts.append('  <line x1="650" y1="305" x2="650" y2="430" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    parts.append('  <text x="515" y="352" font-size="10.5" font-weight="700" fill="#334155">空气 n₁ ≈ 1.0 (波速快, λ 较长)</text>')
    parts.append('  <text x="515" y="384" font-size="10.5" font-weight="700" fill="#065f46">玻璃 n₂ ≈ 1.5 (波速变慢, 介质内波长变短)</text>')
    parts.append('  <line x1="572" y1="308" x2="650" y2="365" stroke="#059669" stroke-width="2.4" marker-end="url(#arr-emerald)"/>')
    parts.append('  <line x1="650" y1="365" x2="698" y2="428" stroke="#047857" stroke-width="2.4" marker-end="url(#arr-emerald)"/>')
    parts.append('  <text x="615" y="328" font-size="10.5" font-weight="700" fill="#047857">θ₁</text>')
    parts.append('  <text x="662" y="410" font-size="10.5" font-weight="700" fill="#047857">θ₂ &lt; θ₁</text>')
    parts.append('  <text x="795" y="346" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">Snell: n₁sinθ₁ = n₂sinθ₂</text>')
    parts.append('  <text x="795" y="405" text-anchor="middle" font-size="10" font-weight="700" fill="#dc2626">⚠ 跨介质频率 ν 不变</text>')
    parts.append('  <text x="795" y="421" text-anchor="middle" font-size="9.5" fill="#475569">单光子能量 hν 并不增加！</text>')

    parts.append("</svg>")
    (assets_dir / "01_wave_optics_mechanisms.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_planck_vs_silicon(assets_dir: Path) -> None:
    """#6 (Upgraded Bilingual): Blackbody radiation vs photopic vision vs Si 1.12 eV cutoff (nm scale)."""
    w, h = 860, 440
    px0, py0, pw, ph = 80, 66, 735, 298
    log_lam = np.linspace(math.log10(300.0), math.log10(20000.0), 500)
    lam_nm = np.power(10.0, log_lam)
    lam_m = lam_nm * 1e-9

    parts = svg_header(
        w,
        h,
        "黑体热辐射谱 vs 人眼明视觉 V(λ) 与硅带隙 1.12 eV 探测截止边界",
        "为何 300 K 常温热辐射峰在 ~9660 nm 长波红外，而普通硅传感器在 ~1107 nm 之后即“失明”",
    )

    xmin_l, xmax_l = math.log10(300.0), math.log10(20000.0)
    x_v0 = float(map_x(math.log10(380.0), xmin_l, xmax_l, px0, pw))
    x_v1 = float(map_x(math.log10(780.0), xmin_l, xmax_l, px0, pw))
    x_si = float(map_x(math.log10(1107.0), xmin_l, xmax_l, px0, pw))
    x_lw0 = float(map_x(math.log10(8000.0), xmin_l, xmax_l, px0, pw))
    x_lw1 = float(map_x(math.log10(14000.0), xmin_l, xmax_l, px0, pw))

    parts.append(f'  <rect x="{x_v0:.1f}" y="{py0}" width="{x_v1 - x_v0:.1f}" height="{ph}" fill="#fef3c7" opacity="0.58"/>')
    parts.append(f'  <rect x="{x_v1:.1f}" y="{py0}" width="{x_si - x_v1:.1f}" height="{ph}" fill="#e0f2fe" opacity="0.58"/>')
    parts.append(f'  <rect x="{x_lw0:.1f}" y="{py0}" width="{x_lw1 - x_lw0:.1f}" height="{ph}" fill="#fce7f3" opacity="0.58"/>')
    parts.append(f'  <line x1="{x_si:.1f}" y1="{py0}" x2="{x_si:.1f}" y2="{py0 + ph}" stroke="#0284c7" stroke-width="2" stroke-dasharray="5 4"/>')

    xticks = [(math.log10(v), s) for v, s in [(380, "380"), (780, "780"), (1107, "1107"), (2000, "2000"), (5000, "5000"), (10000, "10000"), (14000, "14000"), (20000, "20000")]]
    yticks = [(0.0, "0.0"), (0.25, "0.25"), (0.5, "0.50"), (0.75, "0.75"), (1.0, "1.00")]
    draw_axes(parts, px0, py0, pw, ph, xmin_l, xmax_l, 0.0, 1.08, xticks, yticks, "波长 λ (nm, 对数坐标)", "归一化光谱辐亮度 / 光视效率")

    xs_px = map_x(log_lam, xmin_l, xmax_l, px0, pw)
    for temp, col in [(5800.0, "#f59e0b"), (3000.0, "#ef4444"), (300.0, "#db2777")]:
        b = planck_spectral_radiance(lam_m, temp)
        b_norm = b / np.max(b)
        ys_px = map_y(b_norm, 0.0, 1.08, py0, ph)
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.5" points="{polyline_points(xs_px, ys_px)}"/>')

    lam_vis_nm = np.linspace(380.0, 780.0, 120)
    v_lam = photopic_v_lambda(lam_vis_nm)
    xs_vis = map_x(np.log10(lam_vis_nm), xmin_l, xmax_l, px0, pw)
    ys_vis = map_y(v_lam, 0.0, 1.08, py0, ph)
    parts.append(f'  <polyline fill="none" stroke="#10b981" stroke-width="2.2" stroke-dasharray="4 2" points="{polyline_points(xs_vis, ys_vis)}"/>')

    parts.append(f'  <text x="{(x_v0 + x_v1)/2:.1f}" y="{py0 + 18}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#92400e">可见光</text>')
    parts.append(f'  <text x="{x_si + 6:.1f}" y="{py0 + 34}" font-size="10.5" font-weight="800" fill="#0369a1">硅截止界 ~1107 nm (1.12 eV)</text>')
    parts.append(f'  <text x="{(x_lw0 + x_lw1)/2:.1f}" y="{py0 + 18}" text-anchor="middle" font-size="10" font-weight="800" fill="#9d174d">LWIR 热像仪窗口</text>')
    parts.append(f'  <text x="{(x_lw0 + x_lw1)/2:.1f}" y="{py0 + 32}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#9d174d">(8000–14000 nm)</text>')

    lx, ly = px0 + 338, py0 + 52
    parts.append(f'  <rect x="{lx}" y="{ly}" width="380" height="96" rx="7" fill="#ffffff" fill-opacity="0.94" stroke="#cbd5e1"/>')
    legend_rows = [
        ("#f59e0b", "5800 K 日光黑体（峰 ~500 nm，正中可见光区）", ""),
        ("#ef4444", "3000 K 白炽灯丝（峰 ~966 nm，大部能量在近红外）", ""),
        ("#db2777", "300 K 常温物体（峰 ~9660 nm，单光子仅 ~0.124 eV）", ""),
        ("#10b981", "人眼明视觉 V(λ)（555 nm 峰值 = 683 lm/W）", "4 2"),
    ]
    for idx, (col, lbl, dash) in enumerate(legend_rows):
        yy = ly + 19 + idx * 21
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <line x1="{lx+12}" y1="{yy-4}" x2="{lx+36}" y2="{yy-4}" stroke="{col}" stroke-width="2.5"{da}/>')
        parts.append(f'  <text x="{lx+44}" y="{yy}" font-size="10.5" fill="#1e293b">{esc(lbl)}</text>')

    parts.append("</svg>")
    (assets_dir / "01_planck_blackbody_vs_si.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_spd_metamerism_luther_ives(assets_dir: Path) -> None:
    """#7: Why CCT cannot determine spectrum + CIE 1931 vs Camera CFA & Luther-Ives condition."""
    w, h = 920, 440
    parts = svg_header(
        w,
        h,
        "同色温不同光谱（Metamerism）与人眼 CIE XYZ vs 相机 CFA 的色彩鸿沟",
        "为何两盏同为 5000 K 的白灯会让物体颜色/缺陷对比度不同？为何相机必须标定 CCM？",
    )

    lam = np.linspace(380.0, 740.0, 220)

    # Left: 3 white spectra normalized to roughly similar CCT ~ 5000-5500 K
    draw_panel(parts, 24, 62, 424, 356, "A. 相同色温(~5000 K)，三种截然不同的 SPD 光谱", "#4f46e5", "#f8fafc", "#4338ca")
    px1, py1, pw1, ph1 = 74, 102, 352, 232
    xticks = [(v, str(v)) for v in [400, 480, 560, 640, 720]]
    yticks = [(0.0, "0.0"), (0.5, "0.5"), (1.0, "1.0")]
    draw_axes(parts, px1, py1, pw1, ph1, 380.0, 740.0, 0.0, 1.12, xticks, yticks, "波长 λ (nm)", "归一化功率密度")
    xs1 = map_x(lam, 380.0, 740.0, px1, pw1)

    spd_day = 0.85 * np.exp(-0.5 * ((lam - 510) / 145) ** 2) + 0.12
    spd_day /= np.max(spd_day)
    spd_wled = 0.98 * np.exp(-0.5 * ((lam - 452) / 14) ** 2) + 0.68 * np.exp(-0.5 * ((lam - 575) / 58) ** 2)
    spd_wled /= np.max(spd_wled)
    spd_rgb = (
        0.92 * np.exp(-0.5 * ((lam - 455) / 12) ** 2)
        + 0.78 * np.exp(-0.5 * ((lam - 528) / 14) ** 2)
        + 0.95 * np.exp(-0.5 * ((lam - 632) / 11) ** 2)
    )
    spd_rgb /= np.max(spd_rgb)

    for arr, col, dash in [(spd_day, "#f59e0b", ""), (spd_wled, "#0891b2", ""), (spd_rgb, "#e11d48", "4 3")]:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.2"{da} points="{polyline_points(xs1, map_y(arr, 0.0, 1.12, py1, ph1))}"/>')

    parts.append('  <text x="86" y="388" font-size="10.5" fill="#b45309" font-weight="700">● 连续日光/黑体（青红段饱满）</text>')
    parts.append('  <text x="260" y="388" font-size="10.5" fill="#0e7490" font-weight="700">● 蓝+荧光粉白光 LED（480 nm 缺谷）</text>')
    parts.append('  <text x="86" y="405" font-size="10.5" fill="#be123c" font-weight="700">-- RGB 三色混光 LED（窄尖峰，中间全空 → 显色陷阱）</text>')

    # Right: CIE 1931 CMF vs Camera CFA & Luther-Ives
    draw_panel(parts, 470, 62, 426, 356, "B. 人眼 CIE CMF vs 相机 CFA：Luther–Ives 偏离迫使引入 CCM", "#059669", "#f8fafc", "#065f46")
    px2, py2, pw2, ph2 = 520, 102, 354, 232
    draw_axes(parts, px2, py2, pw2, ph2, 380.0, 740.0, 0.0, 1.9, xticks, [(0.0, "0.0"), (0.5, "0.5"), (1.0, "1.0"), (1.5, "1.5")], "波长 λ (nm)", "归一化灵敏度")
    xs2 = map_x(lam, 380.0, 740.0, px2, pw2)
    xb, yb, zb = cie1931_xyz_bar(lam)
    for arr, col in [(xb, "#dc2626"), (yb, "#16a34a"), (zb, "#2563eb")]:
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="1.8" stroke-dasharray="4 3" opacity="0.85" points="{polyline_points(xs2, map_y(arr, 0.0, 1.9, py2, ph2))}"/>')
    # Camera physical CFA curves (non-negative, narrower or shifted peaks)
    cam_b = 0.85 * np.exp(-0.5 * ((lam - 460) / 30) ** 2)
    cam_g = 0.90 * np.exp(-0.5 * ((lam - 535) / 36) ** 2)
    cam_r = 0.88 * np.exp(-0.5 * ((lam - 615) / 36) ** 2)
    for arr, col in [(cam_r, "#dc2626"), (cam_g, "#16a34a"), (cam_b, "#2563eb")]:
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.5" points="{polyline_points(xs2, map_y(arr, 0.0, 1.9, py2, ph2))}"/>')

    parts.append('  <text x="530" y="388" font-size="10.5" fill="#1e293b" font-weight="700">虚线：人眼 CIE 1931 x̄/ȳ/z̄（含双峰与负权重需求）</text>')
    parts.append('  <text x="530" y="405" font-size="10.5" fill="#065f46" font-weight="700">实线：相机物理 CFA 必非负 → 需标定 3×3 CCM 最小二乘逼近</text>')

    parts.append("</svg>")
    (assets_dir / "01_spd_metamerism_luther_ives.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_photon_energy_vs_brightness(assets_dir: Path) -> None:
    """#8: Clarify Single Photon Energy vs Photon Count vs Signal Electrons vs RAW DN."""
    w, h = 880, 420
    parts = svg_header(
        w,
        h,
        "破解三大直觉误区：单光子能量 ≠ 光子数量 ≠ 硅电子数 / RAW 亮度",
        "依据附文 A3.2 教学算例：比较 450 nm 蓝光与 650 nm 红光（假设相同有效 QE = 60%，K = 0.2 DN/e⁻，B = 64 DN）",
    )

    # Left card: Fixed Photon Count = 1000 photons
    draw_panel(parts, 26, 66, 404, 326, "情景 A：同样射入 1,000 个光子（蓝光单颗能量更高）", "#4f46e5", "#eef2ff", "#4338ca")
    # Blue vs Red bars
    rows_a = [
        ("单光子能量 E_γ", "2.76 eV (更高)", "1.91 eV", 100, 69, "#3b82f6", "#ef4444"),
        ("收集信号电子 (60% QE)", "600 e⁻", "600 e⁻ (打平!)", 72, 72, "#3b82f6", "#ef4444"),
        ("平均输出 RAW DN", "184 DN", "184 DN (一样亮!)", 74, 74, "#3b82f6", "#ef4444"),
    ]
    for idx, (lbl, txt_b, txt_r, wb, wr, cb, cr) in enumerate(rows_a):
        yy = 114 + idx * 84
        parts.append(f'  <text x="42" y="{yy}" font-size="11.5" font-weight="800" fill="#1e293b">{esc(lbl)}</text>')
        parts.append(f'  <rect x="42" y="{yy+8}" width="{wb*2.1:.0f}" height="20" rx="4" fill="{cb}"/>')
        parts.append(f'  <text x="{48 + wb*2.1:.0f}" y="{yy+22}" font-size="10.5" font-weight="700" fill="{cb}">450nm: {esc(txt_b)}</text>')
        parts.append(f'  <rect x="42" y="{yy+34}" width="{wr*2.1:.0f}" height="20" rx="4" fill="{cr}"/>')
        parts.append(f'  <text x="{48 + wr*2.1:.0f}" y="{yy+48}" font-size="10.5" font-weight="700" fill="{cr}">650nm: {esc(txt_r)}</text>')
    parts.append('  <text x="228" y="378" text-anchor="middle" font-size="10.5" font-weight="700" fill="#4338ca">结论：蓝光多余能量变成晶格热，仍只产生 1 对 e⁻/h⁺！</text>')

    # Right card: Fixed Total Energy = 0.5 fJ
    draw_panel(parts, 450, 66, 404, 326, "情景 B：同样注入 0.5 fJ 总光能（等功率 × 等曝光）", "#059669", "#ecfdf5", "#065f46")
    rows_b = [
        ("兑换到的光子数 U/E_γ", "1,133 γ", "1,636 γ (多 44%!)", 69, 100, "#3b82f6", "#ef4444"),
        ("收集信号电子 (60% QE)", "680 e⁻", "982 e⁻", 69, 100, "#3b82f6", "#ef4444"),
        ("平均输出 RAW DN", "200 DN", "260 DN (红光更亮!)", 77, 100, "#3b82f6", "#ef4444"),
    ]
    for idx, (lbl, txt_b, txt_r, wb, wr, cb, cr) in enumerate(rows_b):
        yy = 114 + idx * 84
        parts.append(f'  <text x="466" y="{yy}" font-size="11.5" font-weight="800" fill="#1e293b">{esc(lbl)}</text>')
        parts.append(f'  <rect x="466" y="{yy+8}" width="{wb*2.0:.0f}" height="20" rx="4" fill="{cb}"/>')
        parts.append(f'  <text x="{472 + wb*2.0:.0f}" y="{yy+22}" font-size="10.5" font-weight="700" fill="{cb}">450nm: {esc(txt_b)}</text>')
        parts.append(f'  <rect x="466" y="{yy+34}" width="{wr*2.0:.0f}" height="20" rx="4" fill="{cr}"/>')
        parts.append(f'  <text x="{472 + wr*2.0:.0f}" y="{yy+48}" font-size="10.5" font-weight="700" fill="{cr}">650nm: {esc(txt_r)}</text>')
    parts.append('  <text x="652" y="378" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">结论：等能量预算下，单个红光子更“便宜”，数量多 44%！</text>')

    parts.append("</svg>")
    (assets_dir / "01_photon_energy_vs_brightness.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_radiometry_and_camera_eq(assets_dir: Path) -> None:
    """#9: Solid angle, Lambertian 1/pi origin, camera equation E_img ~ L*pi/(4N^2), extended vs point distance."""
    w, h = 920, 460
    parts = svg_header(
        w,
        h,
        "辐射度量与相机方程直觉：立体角 Ω、Lambertian 为何除以 π、以及距离悖论",
        "回答两个高频困惑：为什么漫反射辐亮度 L = ρE/π？为什么相机离白墙退后两倍，单像素并不暗 4 倍？",
    )

    # Panel A: Solid angle & Lambertian 1/pi
    draw_panel(parts, 24, 64, 424, 186, "A. 立体角 Ω = A/r² 与漫反射分母 π 的几何由来", "#d97706", "#fffbeb", "#b45309")
    parts.append('  <path d="M 135 215 A 75 75 0 0 1 285 215 Z" fill="#fde68a" fill-opacity="0.55" stroke="#d97706" stroke-width="1.6"/>')
    parts.append('  <line x1="210" y1="215" x2="210" y2="128" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    parts.append('  <line x1="210" y1="215" x2="255" y2="154" stroke="#b45309" stroke-width="2" marker-end="url(#arr-amber)"/>')
    parts.append('  <rect x="195" y="213" width="30" height="6" fill="#0f172a"/>')
    parts.append('  <text x="210" y="233" text-anchor="middle" font-size="10" font-weight="700" fill="#1e293b">微面元 dA</text>')
    parts.append('  <text x="242" y="182" font-size="10.5" font-weight="800" fill="#b45309">θ</text>')
    parts.append('  <text x="348" y="132" text-anchor="middle" font-size="10.5" font-weight="700" fill="#92400e">法线方向最亮</text>')
    parts.append('  <text x="348" y="148" text-anchor="middle" font-size="10" fill="#334155">斜看投影缩成 cosθ</text>')
    parts.append('  <text x="348" y="172" text-anchor="middle" font-size="10.5" font-weight="800" fill="#b45309">∫ cosθ dΩ = π</text>')
    parts.append('  <text x="348" y="190" text-anchor="middle" font-size="10" fill="#334155">不是 2π！整个半球投影</text>')
    parts.append('  <text x="348" y="205" text-anchor="middle" font-size="10" fill="#334155">积分恰等于圆面积 π</text>')
    parts.append('  <text x="348" y="226" text-anchor="middle" font-size="10.5" font-weight="800" fill="#dc2626">→ L = ρE / π</text>')

    # Panel B: Camera irradiance equation
    draw_panel(parts, 470, 64, 426, 186, "B. 相机方程：入瞳光锥决定像面辐照度 E_img ∝ 1/N²", "#0891b2", "#ecfeff", "#0e7490")
    parts.append('  <rect x="498" y="130" width="8" height="66" fill="#475569"/>')
    parts.append('  <text x="502" y="212" text-anchor="middle" font-size="10" font-weight="700" fill="#334155">物面 ΔA_obj</text>')
    parts.append('  <ellipse cx="660" cy="163" rx="10" ry="48" fill="#cffafe" stroke="#0891b2" stroke-width="2"/>')
    parts.append('  <text x="660" y="225" text-anchor="middle" font-size="10" font-weight="700" fill="#0e7490">入瞳 D (光锥半角 α\')</text>')
    parts.append('  <polygon points="506,163 660,122 810,163 660,204" fill="#06b6d4" fill-opacity="0.18" stroke="#0891b2" stroke-width="1.6"/>')
    parts.append('  <rect x="810" y="142" width="7" height="42" fill="#059669"/>')
    parts.append('  <text x="814" y="200" text-anchor="middle" font-size="10" font-weight="700" fill="#065f46">像元 A_pix</text>')
    parts.append('  <text x="683" y="242" text-anchor="middle" font-size="10.5" font-weight="800" fill="#0e7490">E_image,λ ≈ τ_lens · L_obj,λ · π sin²α\' ≈ τ_lens · L_obj,λ · π / (4 N_work²)</text>')

    # Panel C: Distance Paradox (Point Illumination vs Extended Target to Camera)
    draw_panel(parts, 24, 266, 872, 174, "C. 距离规律辨析：为何“灯退后两倍”目标暗 4 倍，而“相机退后两倍”拍白墙却几乎一样亮？", "#4f46e5", "#f8fafc", "#4338ca")
    parts.append('  <rect x="42" y="302" width="405" height="124" rx="8" fill="#fff1f2" stroke="#fda4af"/>')
    parts.append('  <text x="244" y="322" text-anchor="middle" font-size="11.5" font-weight="800" fill="#be123c">情况 1：点光源照明离目标距离 r 翻倍 → 辐照度暴跌至 1/4</text>')
    parts.append('  <circle cx="80" cy="364" r="9" fill="#f59e0b"/>')
    parts.append('  <polygon points="89,364 210,334 210,394" fill="#f59e0b" fill-opacity="0.22" stroke="#f59e0b"/>')
    parts.append('  <line x1="145" y1="348" x2="145" y2="380" stroke="#0f172a" stroke-width="3"/>')
    parts.append('  <line x1="210" y1="334" x2="210" y2="394" stroke="#64748b" stroke-width="2" stroke-dasharray="3 2"/>')
    parts.append('  <text x="318" y="352" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1e293b">同一小块固定物体面积</text>')
    parts.append('  <text x="318" y="370" text-anchor="middle" font-size="10.5" fill="#334155">接住的立体角随 1/r² 缩小</text>')
    parts.append('  <text x="318" y="392" text-anchor="middle" font-size="11" font-weight="800" fill="#be123c">E_obj ≈ (I_e / r²) cosθ_i</text>')

    parts.append('  <rect x="468" y="302" width="410" height="124" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>')
    parts.append('  <text x="673" y="322" text-anchor="middle" font-size="11.5" font-weight="800" fill="#065f46">情况 2：扩展均匀白墙固定打光，相机退后 2 倍 → 单像素亮度几乎不变!</text>')
    parts.append('  <line x1="504" y1="334" x2="504" y2="412" stroke="#059669" stroke-width="4"/>')
    parts.append('  <polygon points="506,356 610,373 506,390" fill="#10b981" fill-opacity="0.28" stroke="#059669"/>')
    parts.append('  <text x="724" y="348" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">精妙的双向抵消：</text>')
    parts.append('  <text x="724" y="368" text-anchor="middle" font-size="10.5" fill="#1e293b">① 物面每点进镜头的立体角 ∝ 1/d² 缩小</text>')
    parts.append('  <text x="724" y="387" text-anchor="middle" font-size="10.5" fill="#1e293b">② 单个像素视野覆盖的墙面面积 ∝ d² 变大</text>')
    parts.append('  <text x="724" y="408" text-anchor="middle" font-size="10.5" font-weight="800" fill="#047857">(1/d²) × d² 抵消 → 固定 F-number 下像面照度恒定！</text>')

    parts.append("</svg>")
    (assets_dir / "01_radiometry_and_camera_eq.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_fresnel_brewster(assets_dir: Path) -> None:
    """#10 (Upgraded Bilingual): Fresnel reflectance & Brewster angle."""
    w, h = 820, 405
    px0, py0, pw, ph = 78, 66, 700, 272
    ang = np.linspace(0.0, 89.5, 300)
    refl = fresnel_reflectance(ang, n1=1.0, n2=1.5)
    tb = brewster_angle_deg(1.0, 1.5)

    parts = svg_header(
        w,
        h,
        "空气–玻璃界面 Fresnel 反射率与 Brewster 角 θ_B ≈ 56.3° 偏振消光原理",
        "为何绕着平滑玻璃/水面旋转偏振镜（CPL），只有在接近 Brewster 斜角时去眩光效果最惊艳？",
    )
    xticks = [(v, f"{v}°") for v in [0, 15, 30, 45, 56.3, 75, 90]]
    yticks = [(0.0, "0.0"), (0.2, "0.2"), (0.4, "0.4"), (0.6, "0.6"), (0.8, "0.8"), (1.0, "1.0")]
    draw_axes(parts, px0, py0, pw, ph, 0.0, 90.0, 0.0, 1.02, xticks, yticks, "入射角 θ₁ (°)", "功率反射率 R")

    xb = float(map_x(tb, 0.0, 90.0, px0, pw))
    yb = float(map_y(0.0, 0.0, 1.02, py0, ph))
    parts.append(f'  <line x1="{xb:.1f}" y1="{py0}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="#10b981" stroke-width="1.8" stroke-dasharray="5 4"/>')
    parts.append(f'  <circle cx="{xb:.1f}" cy="{yb:.1f}" r="5.5" fill="#10b981"/>')
    parts.append(f'  <text x="{xb-10:.1f}" y="{py0+22}" text-anchor="end" font-size="11" font-weight="800" fill="#059669">Brewster 角 θ_B = 56.3° (R_p = 0，反光纯为 s 偏振)</text>')

    xs = map_x(ang, 0.0, 90.0, px0, pw)
    for key, col, dash in [("Rs", "#4f46e5", ""), ("R_unpol", "#64748b", "4 3"), ("Rp", "#db2777", "")]:
        ys = map_y(refl[key], 0.0, 1.02, py0, ph)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.5"{da} points="{polyline_points(xs, ys)}"/>')

    lx, ly = px0 + 26, py0 + 28
    parts.append(f'  <rect x="{lx}" y="{ly}" width="290" height="76" rx="7" fill="#ffffff" fill-opacity="0.94" stroke="#cbd5e1"/>')
    for idx, (col, lbl, dash) in enumerate([
        ("#4f46e5", "R_s（垂直入射面偏振，持续上升）", ""),
        ("#64748b", "R_unpol = (R_s + R_p)/2（自然光反射率）", "4 3"),
        ("#db2777", "R_p（平行入射面偏振，在 θ_B 归零）", ""),
    ]):
        yy = ly + 20 + idx * 21
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <line x1="{lx+10}" y1="{yy-4}" x2="{lx+32}" y2="{yy-4}" stroke="{col}" stroke-width="2.5"{da}/>')
        parts.append(f'  <text x="{lx+40}" y="{yy}" font-size="10.5" fill="#1e293b">{esc(lbl)}</text>')

    parts.append("</svg>")
    (assets_dir / "01_fresnel_brewster.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_brdf_and_lighting_geometry(assets_dir: Path) -> None:
    """#11: BRDF lobes (specular / diffuse / subsurface) + Industrial lighting geometries."""
    w, h = 920, 450
    parts = svg_header(
        w,
        h,
        "第三站表面光学：BRDF 反射波瓣与工业视觉五大打光几何",
        "为何“总反射率高”不代表相机一定拍得亮？答案在光的方向分布 f_r(λ, ω_i, ω_o) 与打光角度配合",
    )

    # Top: 3 BRDF lobes
    draw_panel(parts, 24, 62, 872, 175, "A. 三种典型表面的 BRDF 出射能量方向分布（白光入射均来自左上方 45°）", "#0891b2", "#f8fafc", "#0e7490")
    sub = [
        (42, "1. 镜面反射 (光滑金属/玻璃)", "能量挤在狭窄镜面反射角\n微倾表面即变“全亮或全黑”", "spec"),
        (322, "2. 粗糙漫反射 (近似 Lambertian)", "表面微斜面朝向各异\n向大半个空间均匀铺开散射瓣", "diff"),
        (602, "3. 次表面体散射 (塑料/皮肤/漆面)", "光穿入内部经颗粒多次散射\n从邻近位置冒出，软化锐边对比", "sss"),
    ]
    for sx, stitle, sdesc, kind in sub:
        parts.append(f'  <rect x="{sx}" y="94" width="256" height="132" rx="8" fill="#ffffff" stroke="#cbd5e1"/>')
        parts.append(f'  <text x="{sx+128}" y="112" text-anchor="middle" font-size="11" font-weight="800" fill="#1e293b">{esc(stitle)}</text>')
        surf_y = 180
        parts.append(f'  <line x1="{sx+24}" y1="{surf_y}" x2="{sx+232}" y2="{surf_y}" stroke="#334155" stroke-width="2.5"/>')
        parts.append(f'  <line x1="{sx+62}" y1="126" x2="{sx+124}" y2="{surf_y-2}" stroke="#f59e0b" stroke-width="2.2" marker-end="url(#arr-amber)"/>')
        if kind == "spec":
            parts.append(f'  <path d="M {sx+124} {surf_y} Q {sx+190} 124 {sx+202} 122 Q {sx+184} 142 {sx+124} {surf_y} Z" fill="#06b6d4" fill-opacity="0.35" stroke="#0891b2" stroke-width="1.6"/>')
            parts.append(f'  <line x1="{sx+124}" y1="{surf_y}" x2="{sx+194}" y2="128" stroke="#0891b2" stroke-width="2" marker-end="url(#arr-cyan)"/>')
        elif kind == "diff":
            parts.append(f'  <circle cx="{sx+124}" cy="{surf_y-26}" r="26" fill="#10b981" fill-opacity="0.28" stroke="#059669" stroke-width="1.6"/>')
            for a in (-45, -15, 15, 45):
                dx = 34 * math.sin(math.radians(a))
                dy = 34 * math.cos(math.radians(a))
                parts.append(f'  <line x1="{sx+124}" y1="{surf_y}" x2="{sx+124+dx:.1f}" y2="{surf_y-dy:.1f}" stroke="#059669" stroke-width="1.3"/>')
        else:
            parts.append(f'  <ellipse cx="{sx+124}" cy="{surf_y+9}" rx="40" ry="12" fill="#ec4899" fill-opacity="0.25" stroke="#db2777" stroke-dasharray="3 2"/>')
            parts.append(f'  <circle cx="{sx+102}" cy="{surf_y-22}" r="20" fill="#ec4899" fill-opacity="0.20" stroke="#db2777"/>')
            parts.append(f'  <circle cx="{sx+146}" cy="{surf_y-22}" r="20" fill="#ec4899" fill-opacity="0.20" stroke="#db2777"/>')
        for li, line in enumerate(sdesc.split("\n")):
            parts.append(f'  <text x="{sx+128}" y="{198 + li*14}" text-anchor="middle" font-size="9.5" fill="#475569">{esc(line)}</text>')

    # Bottom: Industrial 4 classic lighting geometries
    draw_panel(parts, 24, 250, 872, 182, "B. 利用 BRDF 方向性“把划伤照出来”：四大工业照明几何", "#4f46e5", "#f8fafc", "#4338ca")
    lights = [
        (40, "1. 同轴明场 (Brightfield)", "平整面镜面反光直射镜头 → 亮\n倾斜划伤把光弹走 → 暗缺陷", "#4f46e5"),
        (256, "2. 低角度暗场 (Darkfield)", "平整面反光掠过镜头旁 → 黑背景\n划伤凸起边缘把光散射入镜 → 极亮!", "#059669"),
        (472, "3. 背光照明 (Backlight)", "镜头正对均匀面光源\n工件阻挡/吸收 → 极高对比轮廓", "#d97706"),
        (688, "4. 无影穹顶 (Dome Diffuse)", "半球漫射从全方向均匀照亮曲面\n抹平刺眼金属高光，保留印刷纹理", "#0891b2"),
    ]
    for lx, ltitle, ldesc, col in lights:
        parts.append(f'  <rect x="{lx}" y="284" width="194" height="134" rx="8" fill="#ffffff" stroke="{col}" stroke-width="1.5"/>')
        parts.append(f'  <text x="{lx+97}" y="303" text-anchor="middle" font-size="10.5" font-weight="800" fill="{col}">{esc(ltitle)}</text>')
        # Mini icon schematic
        parts.append(f'  <rect x="{lx+79}" y="312" width="36" height="14" rx="3" fill="#1e293b"/>')
        parts.append(f'  <text x="{lx+97}" y="322" text-anchor="middle" font-size="8.5" fill="#fff">镜头</text>')
        parts.append(f'  <line x1="{lx+30}" y1="366" x2="{lx+164}" y2="366" stroke="#475569" stroke-width="2.5"/>')
        if "明场" in ltitle:
            parts.append(f'  <line x1="{lx+97}" y1="328" x2="{lx+97}" y2="364" stroke="#f59e0b" stroke-width="2" stroke-dasharray="3 2"/>')
        elif "暗场" in ltitle:
            parts.append(f'  <line x1="{lx+26}" y1="352" x2="{lx+97}" y2="364" stroke="#f59e0b" stroke-width="2" marker-end="url(#arr-amber)"/>')
            parts.append(f'  <line x1="{lx+97}" y1="364" x2="{lx+97}" y2="328" stroke="#059669" stroke-width="2" marker-end="url(#arr-emerald)"/>')
        elif "背光" in ltitle:
            parts.append(f'  <rect x="{lx+42}" y="374" width="110" height="8" rx="3" fill="#fbbf24"/>')
            parts.append(f'  <rect x="{lx+76}" y="358" width="42" height="8" fill="#0f172a"/>')
        else:
            parts.append(f'  <path d="M {lx+44} 365 A 53 32 0 0 1 {lx+150} 365" fill="none" stroke="#0891b2" stroke-width="3"/>')
        for li, line in enumerate(ldesc.split("\n")):
            parts.append(f'  <text x="{lx+97}" y="{390 + li*15}" text-anchor="middle" font-size="9.5" fill="#334155">{esc(line)}</text>')

    parts.append("</svg>")
    (assets_dir / "01_brdf_and_lighting_geometry.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_dof_aberrations_telecentric(assets_dir: Path) -> None:
    """#12: DoF/CoC & hyperfocal, 7 optical aberrations, and Telecentric vs Entocentric lens."""
    w, h = 920, 560
    parts = svg_header(
        w,
        h,
        "第四站光学高阶图解：景深 DoF/CoC、七类经典像差与远心镜头消透视",
        "为何“收光圈拉景深”会撞上衍射墙？为何普通镜头拍不同高度零件会“近大远小”失准？",
    )

    # Panel A: DoF and Circle of Confusion
    draw_panel(parts, 24, 62, 872, 148, "A. 景深（DoF）物理本质：只要传感器上的几何离焦斑 ≤ 容许弥散圆直径 c（如 1–2 个像元），画面仍可算“清晰”", "#059669", "#ecfdf5", "#065f46")
    parts.append('  <line x1="48" y1="146" x2="860" y2="146" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    # Near limit, focus plane, far limit
    parts.append('  <circle cx="96" cy="146" r="4.5" fill="#d97706"/><text x="96" y="128" text-anchor="middle" font-size="10" font-weight="700" fill="#b45309">近景深 u_near</text>')
    parts.append('  <circle cx="195" cy="146" r="5" fill="#059669"/><text x="195" y="124" text-anchor="middle" font-size="10.5" font-weight="800" fill="#065f46">合焦面 u</text>')
    parts.append('  <circle cx="315" cy="146" r="4.5" fill="#d97706"/><text x="315" y="128" text-anchor="middle" font-size="10" font-weight="700" fill="#b45309">远景深 u_far</text>')
    draw_dim_bar(parts, 96, 315, 178, "#059669", "DoF ≈ 2 N c / m²（微距高倍率 |m| 下景深急剧缩窄！）", 16)
    parts.append('  <ellipse cx="450" cy="146" rx="9" ry="44" fill="#d1fae5" stroke="#059669" stroke-width="2"/>')
    parts.append('  <polygon points="450,104 710,146 450,188" fill="#10b981" fill-opacity="0.16" stroke="#059669"/>')
    parts.append('  <line x1="710" y1="108" x2="710" y2="184" stroke="#0f172a" stroke-width="2.5"/>')
    parts.append('  <text x="710" y="102" text-anchor="middle" font-size="10" font-weight="800" fill="#0f172a">Sensor</text>')
    parts.append('  <rect x="738" y="102" width="144" height="90" rx="6" fill="#ffffff" stroke="#10b981"/>')
    parts.append('  <text x="748" y="122" font-size="10" font-weight="800" fill="#065f46">联合矛盾：</text>')
    parts.append('  <text x="748" y="139" font-size="9.5" fill="#334155">收小光圈(N↑) → 景深变大</text>')
    parts.append('  <text x="748" y="155" font-size="9.5" fill="#dc2626">但 Airy斑 2.44λN 也变大!</text>')
    parts.append('  <text x="748" y="171" font-size="9.5" fill="#dc2626">当 d_Airy &gt; c 时，焦内</text>')
    parts.append('  <text x="748" y="185" font-size="9.5" fill="#dc2626">全图整体被衍射糊掉</text>')

    # Panel B: Aberrations
    draw_panel(parts, 24, 224, 872, 148, "B. 五大单色初级像差 + 两类跨波长色差（为何光圈能修球差/彗差，却修不掉倍率色差 TCA？）", "#db2777", "#fdf2f8", "#be185d")
    abers = [
        ("球差 Spherical", "边缘折光太狠\n全屏柔焦 · 收光圈√"),
        ("彗差 Coma", "边缘呈彗星拖尾\n收光圈明显改善 √"),
        ("像散 Astigmatism", "S/T 焦面劈叉\n同心圆vs辐射线异糊"),
        ("场曲 Field Curv.", "焦面是碗状曲面\n中心锐时四角糊"),
        ("畸变 Distortion", "放大率随半径变\n桶形/枕形弯曲"),
        ("轴向色差 LCA", "RGB 沿光轴前后分离\n焦前后紫绿晕 √"),
        ("倍率色差 TCA", "边缘 RGB 放大率不同\n黑白边出红青镶边 ✗"),
    ]
    for idx, (at, ad) in enumerate(abers):
        ax = 36 + idx * 122
        parts.append(f'  <rect x="{ax}" y="256" width="114" height="104" rx="7" fill="#ffffff" stroke="#f9a8d4"/>')
        parts.append(f'  <text x="{ax+57}" y="274" text-anchor="middle" font-size="10" font-weight="800" fill="#be185d">{esc(at)}</text>')
        # Tiny visual glyph
        gx, gy = ax + 57, 302
        if idx == 0:
            parts.append(f'  <circle cx="{gx}" cy="{gy}" r="11" fill="#ec4899" fill-opacity="0.25" stroke="#db2777"/>')
            parts.append(f'  <circle cx="{gx}" cy="{gy}" r="4" fill="#be185d"/>')
        elif idx == 1:
            parts.append(f'  <polygon points="{gx-12},{gy} {gx+12},{gy-9} {gx+12},{gy+9}" fill="#ec4899" fill-opacity="0.45"/>')
        elif idx == 2:
            parts.append(f'  <ellipse cx="{gx}" cy="{gy}" rx="14" ry="5" fill="#ec4899" fill-opacity="0.4" stroke="#db2777"/>')
        elif idx == 3:
            parts.append(f'  <path d="M {gx-18} {gy+8} Q {gx} {gy-12} {gx+18} {gy+8}" fill="none" stroke="#db2777" stroke-width="2.2"/>')
        elif idx == 4:
            parts.append(f'  <rect x="{gx-12}" y="{gy-10}" width="24" height="20" rx="5" fill="none" stroke="#db2777" stroke-width="2"/>')
        elif idx == 5:
            parts.append(f'  <circle cx="{gx}" cy="{gy}" r="11" fill="none" stroke="#8b5cf6" stroke-width="3"/>')
            parts.append(f'  <circle cx="{gx}" cy="{gy}" r="5" fill="#10b981"/>')
        else:
            parts.append(f'  <line x1="{gx-12}" y1="{gy-8}" x2="{gx-12}" y2="{gy+8}" stroke="#dc2626" stroke-width="3"/>')
            parts.append(f'  <line x1="{gx-8}" y1="{gy-8}" x2="{gx-8}" y2="{gy+8}" stroke="#0f172a" stroke-width="4"/>')
            parts.append(f'  <line x1="{gx-3}" y1="{gy-8}" x2="{gx-3}" y2="{gy+8}" stroke="#06b6d4" stroke-width="3"/>')
        for li, line in enumerate(ad.split("\n")):
            parts.append(f'  <text x="{ax+57}" y="{336 + li*14}" text-anchor="middle" font-size="9" fill="#334155">{esc(line)}</text>')

    # Panel C: Telecentric vs Entocentric
    draw_panel(parts, 24, 386, 872, 156, "C. 精密视觉测量的杀手锏：普通透视镜头（高度差近大远小）vs 物方远心镜头（光阑锁在像方焦面 F'）", "#4f46e5", "#eef2ff", "#4338ca")
    # Left C: Entocentric
    parts.append('  <rect x="40" y="418" width="404" height="112" rx="7" fill="#ffffff" stroke="#c7d2fe"/>')
    parts.append('  <text x="242" y="436" text-anchor="middle" font-size="10.5" font-weight="800" fill="#dc2626">普通透视镜头：主光线呈辐射扇形，物近一截像高猛增！</text>')
    parts.append('  <line x1="78" y1="448" x2="78" y2="516" stroke="#94a3b8" stroke-width="3"/>')
    parts.append('  <line x1="128" y1="448" x2="128" y2="516" stroke="#0f172a" stroke-width="3"/>')
    parts.append('  <ellipse cx="260" cy="482" rx="7" ry="34" fill="#c7d2fe" stroke="#4f46e5"/>')
    parts.append('  <polyline fill="none" stroke="#94a3b8" stroke-width="1.5" points="78,448 260,482 396,506"/>')
    parts.append('  <polyline fill="none" stroke="#dc2626" stroke-width="1.8" points="128,448 260,482 396,518"/>')
    parts.append('  <line x1="396" y1="444" x2="396" y2="522" stroke="#0f172a" stroke-width="2.5"/>')
    parts.append('  <text x="348" y="458" font-size="9.5" font-weight="700" fill="#dc2626">高度 Δu → 尺寸误差!</text>')

    # Right C: Telecentric
    parts.append('  <rect x="464" y="418" width="414" height="112" rx="7" fill="#ffffff" stroke="#6ee7b7"/>')
    parts.append('  <text x="671" y="436" text-anchor="middle" font-size="10.5" font-weight="800" fill="#059669">物方远心镜头：光阑置于像方焦面 F\'，所有主光线平行光轴！</text>')
    parts.append('  <line x1="496" y1="454" x2="496" y2="510" stroke="#94a3b8" stroke-width="3"/>')
    parts.append('  <line x1="546" y1="454" x2="546" y2="510" stroke="#0f172a" stroke-width="3"/>')
    parts.append('  <ellipse cx="645" cy="482" rx="8" ry="38" fill="#d1fae5" stroke="#059669"/>')
    # Aperture stop at focal plane F' (x=735)
    parts.append('  <line x1="735" y1="444" x2="735" y2="473" stroke="#f59e0b" stroke-width="4.5"/>')
    parts.append('  <line x1="735" y1="491" x2="735" y2="520" stroke="#f59e0b" stroke-width="4.5"/>')
    parts.append('  <text x="735" y="442" text-anchor="middle" font-size="9" font-weight="700" fill="#b45309">光阑在 F\'</text>')
    parts.append('  <polyline fill="none" stroke="#059669" stroke-width="2" points="496,454 645,454 735,482 830,510"/>')
    parts.append('  <polyline fill="none" stroke="#059669" stroke-width="2" points="496,510 645,510 735,482 830,454"/>')
    parts.append('  <line x1="830" y1="444" x2="830" y2="522" stroke="#0f172a" stroke-width="2.5"/>')
    parts.append('  <text x="580" y="524" text-anchor="middle" font-size="9.5" font-weight="700" fill="#059669">物体前后移动，成像尺寸纹丝不动！(代价：镜径≥FOV)</text>')

    parts.append("</svg>")
    (assets_dir / "01_dof_aberrations_telecentric.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_psf_to_otf_mtf_intuition(assets_dir: Path) -> None:
    """#13: Visual bridge from spatial PSF convolution -> contrast decay -> OTF/MTF & S/T orientation."""
    w, h = 920, 440
    parts = svg_header(
        w,
        h,
        "从点扩散函数 PSF 到调制传递函数 MTF 的直观翻译",
        "核心直觉：镜头给每个物点“画一个多大的模糊墨点（PSF）”，决定了细密黑白条纹能保留多少对比度（MTF）",
    )

    # Left: Spatial convolution intuition
    draw_panel(parts, 24, 64, 434, 354, "A. 空间域直观：用 PSF 墨点去“抹”正弦黑白条纹", "#4f46e5", "#f8fafc", "#4338ca")
    # Crisp PSF vs Wide PSF
    parts.append('  <text x="42" y="106" font-size="11" font-weight="800" fill="#059669">① 小光斑（紧致 PSF）卷积低频宽条纹 → 黑白依然分明</text>')
    xs_s = np.linspace(0, 4 * math.pi, 100)
    pts_hi = " ".join(f"{48 + i*3.8:.1f},{144 - 22*math.sin(v):.1f}" for i, v in enumerate(xs_s))
    parts.append('  <line x1="48" y1="144" x2="430" y2="144" stroke="#cbd5e1" stroke-dasharray="3 2"/>')
    parts.append(f'  <polyline fill="none" stroke="#059669" stroke-width="2.4" points="{pts_hi}"/>')
    parts.append('  <text x="415" y="128" text-anchor="end" font-size="10.5" font-weight="800" fill="#059669">C_img ≈ 0.90 (MTF 高)</text>')

    parts.append('  <text x="42" y="196" font-size="11" font-weight="800" fill="#e11d48">② 大光斑（胖 PSF）卷积高频密条纹 → 亮峰被涂进暗谷！</text>')
    xs_f = np.linspace(0, 14 * math.pi, 140)
    pts_orig = " ".join(f"{48 + i*2.7:.1f},{238 - 22*math.sin(v):.1f}" for i, v in enumerate(xs_f))
    pts_blur = " ".join(f"{48 + i*2.7:.1f},{238 - 6*math.sin(v):.1f}" for i, v in enumerate(xs_f))
    parts.append(f'  <polyline fill="none" stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="3 2" points="{pts_orig}"/>')
    parts.append(f'  <polyline fill="none" stroke="#e11d48" stroke-width="2.4" points="{pts_blur}"/>')
    parts.append('  <text x="430" y="218" text-anchor="end" font-size="10" font-weight="800" fill="#e11d48">灰线=原图 C=1.0｜红线=模糊后 C=0.27</text>')

    parts.append('  <rect x="42" y="280" width="398" height="122" rx="8" fill="#ffffff" stroke="#c7d2fe"/>')
    parts.append('  <text x="241" y="302" text-anchor="middle" font-size="11" font-weight="800" fill="#4338ca">空间卷积 = 频域乘法：OTF(ν) = ℱ{PSF} / ℱ{PSF}(0)</text>')
    parts.append('  <text x="58" y="324" font-size="10.5" fill="#1e293b">• 调制度 C = (I_max − I_min) / (I_max + I_min)</text>')
    parts.append('  <text x="58" y="344" font-size="10.5" fill="#1e293b">• MTF(ν) = |OTF(ν)| = C_image(ν) / C_object(ν)</text>')
    parts.append('  <text x="58" y="364" font-size="10.5" fill="#dc2626">• 注意：OTF 还含相位！严重离焦可令相位反转 180°</text>')
    parts.append('  <text x="58" y="384" font-size="10.5" fill="#475569">  （白条变黑条的“伪分辨率”，不能只盯 MTF 幅度）</text>')

    # Right: Reading MTF curves + Sagittal vs Tangential
    draw_panel(parts, 476, 64, 420, 354, "B. 如何读懂镜头 MTF 曲线（含子午 T vs 弧矢 S 方向）", "#0891b2", "#f8fafc", "#0e7490")
    px2, py2, pw2, ph2 = 526, 102, 344, 178
    draw_axes(parts, px2, py2, pw2, ph2, 0.0, 1.0, 0.0, 1.05, [(0.0, "0 中心"), (0.5, "0.5 像高"), (1.0, "1.0 边角")], [(0.0, "0.0"), (0.5, "0.5"), (1.0, "1.0")], "像高（从中心到四角）", "MTF (对比度保留率)")
    rs = np.linspace(0, 1, 60)
    xs2 = map_x(rs, 0, 1, px2, pw2)
    # 10 lp/mm S/T
    y_10 = 0.94 - 0.14 * rs**2
    y_30s = 0.78 - 0.28 * rs**2
    y_30t = 0.78 - 0.46 * rs**2
    parts.append(f'  <polyline fill="none" stroke="#059669" stroke-width="2.2" points="{polyline_points(xs2, map_y(y_10, 0, 1.05, py2, ph2))}"/>')
    parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="2.2" points="{polyline_points(xs2, map_y(y_30s, 0, 1.05, py2, ph2))}"/>')
    parts.append(f'  <polyline fill="none" stroke="#4f46e5" stroke-width="2.2" stroke-dasharray="5 3" points="{polyline_points(xs2, map_y(y_30t, 0, 1.05, py2, ph2))}"/>')
    parts.append('  <text x="538" y="122" font-size="10" font-weight="700" fill="#059669">10 lp/mm（低频反差）</text>')
    parts.append('  <text x="538" y="164" font-size="10" font-weight="700" fill="#4338ca">30 lp/mm S 实线 / T 虚线（像散导致分离）</text>')

    # S vs T mini diagram at bottom right
    parts.append('  <rect x="492" y="324" width="388" height="82" rx="8" fill="#ffffff" stroke="#bae6fd"/>')
    parts.append('  <circle cx="546" cy="365" r="28" fill="none" stroke="#cbd5e1" stroke-width="1.5"/>')
    parts.append('  <circle cx="546" cy="365" r="2.5" fill="#0f172a"/>')
    # Sagittal line (radial) and Tangential line (perpendicular at corner)
    parts.append('  <line x1="546" y1="365" x2="572" y2="345" stroke="#4f46e5" stroke-width="2.5"/>')
    parts.append('  <line x1="560" y1="335" x2="578" y2="358" stroke="#e11d48" stroke-width="2.5"/>')
    parts.append('  <text x="596" y="346" font-size="10" font-weight="700" fill="#4338ca">S 弧矢（Sagittal）：沿车轮辐条射向中心</text>')
    parts.append('  <text x="596" y="366" font-size="10" font-weight="700" fill="#be123c">T 子午（Tangential）：垂直半径沿轮圈切向</text>')
    parts.append('  <text x="596" y="386" font-size="9.5" fill="#475569">看图必查 4 要素：单位(像方/物方)、视场、方向、光圈</text>')

    parts.append("</svg>")
    (assets_dir / "01_psf_to_otf_mtf_intuition.svg").write_text("\n".join(parts), encoding="utf-8")
