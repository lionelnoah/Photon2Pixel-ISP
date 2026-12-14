/* 24 compact inline interactive micro-labs mounted inside docs/reader.html */
(function (global) {
  "use strict";
  const P = global.P2P;

  const WIDGET_META = {
    "main-relay-chain": { title: "⚡ 原位微交互 · 光子接力八站全链路实时账本", lab: "labs.html#lab2:budget" },
    "main-photon-budget": { title: "⚡ 原位微交互 · 等能量下蓝光 vs 红光接力计数", lab: "labs.html#lab1:energy_cnt" },
    "main-optics-focus": { title: "⚡ 原位微交互 · 拉近物体 u，清晰像面 v 为何向后退？", lab: "labs.html#lab0:moving_v" },
    "main-gain-vs-exp": { title: "⚡ 原位微交互 · 数字增益提亮 vs 真延长曝光实拍对比", lab: "labs.html#lab5:exp_gain" },
    "app-four-models": { title: "⚡ 原位微交互 · 同一束光的四种物理视角切换", lab: "labs.html#lab0" },
    "app-geo-raybench": { title: "⚡ 原位微交互 · 主平面 H/H' · F' vs v · WD vs u 迷你光路台", lab: "labs.html#lab0:focal_vs_img" },
    "app-wave-optics": { title: "⚡ 原位微交互 · 相位叠加干涉 I ∝ |E₁+E₂|² 与狭缝衍射展宽", lab: "labs.html#lab0:wave_int" },
    "app-quantum-poisson": { title: "⚡ 原位微交互 · Poisson 统计起伏与连拍 10 帧波动实测", lab: "labs.html#lab0:quantum" },
    "app-luther-ives": { title: "⚡ 原位微交互 · 同温异谱 (5000K) 与 Luther–Ives CCM 代价", lab: "labs.html#lab1:metamerism" },
    "app-energy-brightness": { title: "⚡ 原位微交互 · 固定光子数 vs 固定总能量（450/550/650 nm）", lab: "labs.html#lab1:energy_cnt" },
    "app-distance-paradox": { title: "⚡ 原位微交互 · 点光源 1/r² 衰减 vs 扩展白墙距离不变性", lab: "labs.html#lab2:paradox" },
    "app-brdf-brewster": { title: "⚡ 原位微交互 · Fresnel 反射、Brewster 角 (56.3°) 与明暗场", lab: "labs.html#lab7:dofp" },
    "app-dof-telecentric": { title: "⚡ 原位微交互 · 景深 CoC 冲突与远心镜头消高度透视误差", lab: "labs.html#lab0:dof_tele" },
    "app-psf-mtf": { title: "⚡ 原位微交互 · 离焦斑变胖如何实时拖垮正弦条纹 MTF", lab: "labs.html#lab2:psf_mtf" },
    "app-cra-ir": { title: "⚡ 原位微交互 · CRA 失配四角偏色与 IR 污染对比度稀释", lab: "labs.html#lab3:cra" },
    "app-si-depth": { title: "⚡ 原位微交互 · 波长入硅吸收深度 ℓ_abs 与电学串扰", lab: "labs.html#lab3:si_depth" },
    "app-pixel-sinc": { title: "⚡ 原位微交互 · 越过 Nyquist 的车轮倒转混叠与 OLPF 抑制", lab: "labs.html#lab5:sampling_nyq" },
    "app-a12-chain": { title: "⚡ 原位微交互 · A12.4–A12.6 四段链条与弱纹理 CNR 判据", lab: "labs.html#lab5:cnr_task" },
    "att01-wien-filter": { title: "⚡ 原位微交互 · 黑体温度 T vs 硅 1.12 eV 与三类滤镜组合", lab: "labs.html#lab3:thermal_nir" },
    "att02-4t-cds": { title: "⚡ 原位微交互 · 4T PPD 势阱四步 True CDS 消除 kTC 噪声", lab: "labs.html#lab4:ppd_cds" },
    "att02-ptc-mini": { title: "⚡ 原位微交互 · 单帧 PRNU 污染 vs 双帧差分 EMVA PTC", lab: "labs.html#lab4:ptc" },
    "att03-stride-mipi": { title: "⚡ 原位微交互 · RAW 字节序/Stride 错裂模拟与 MIPI 位打包", lab: "labs.html#lab6:decode_trap" },
    "att03-blc-pwl": { title: "⚡ 原位微交互 · BLC 零截断正偏尖峰 & PWL 斜率平方噪放", lab: "labs.html#lab6:blc_pwl" },
    "att04-cfa-ryyb": { title: "⚡ 原位微交互 · 奇偶裁剪偏色灾难与 RGGB vs RYYB 彩噪", lab: "labs.html#lab7:cfa_phase" },
  };

  function buildCardShell(hostEl, id) {
    const meta = WIDGET_META[id] || { title: `⚡ 交互实验 (${id})`, lab: "labs.html" };
    hostEl.className = "inline-lab-card";
    hostEl.innerHTML = `
      <div class="il-head">
        <span class="il-badge">${meta.title}</span>
        <div class="il-actions">
          <button type="button" class="btn btn-xs il-toggle" onclick="ReaderWidgets.toggle('${id}', this)">收起</button>
          <a class="btn btn-xs" href="${meta.lab}">在完整实验室中打开 →</a>
        </div>
      </div>
      <div class="il-body" id="ilb_${id}"></div>`;
    return document.getElementById(`ilb_${id}`);
  }

  function toggle(id, btn) {
    const body = document.getElementById(`ilb_${id}`);
    if (!body) return;
    const hidden = body.style.display === "none";
    body.style.display = hidden ? "" : "none";
    btn.textContent = hidden ? "收起" : "展开实验";
  }

  function renderWidget(id, body) {
    /* 1. main-relay-chain */
    if (id === "main-relay-chain") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>目标照度 E_obj <span id="rw1eV">1.0 W/m²</span></label><input id="rw1e" type="range" min="0.2" max="5" step="0.2" value="1.0"></div>
          <div class="ctrl"><label>光圈 f/# <span id="rw1nV">f/4.0</span></label><input id="rw1n" type="range" min="1.4" max="11" step="0.2" value="4.0"></div>
          <div class="ctrl"><label>曝光时间 t <span id="rw1tV">10 ms</span></label><input id="rw1t" type="range" min="1" max="40" step="1" value="10"></div>
          <div class="ctrl"><label>数字增益 <span id="rw1gV">1.0×</span></label><input id="rw1g" type="range" min="1" max="8" step="0.5" value="1"></div>
        </div>
        <div class="kpi-strip" id="rw1o"></div>`;
      const upd = () => {
        const e = Number(document.getElementById("rw1e").value);
        const fn = Number(document.getElementById("rw1n").value);
        const t = Number(document.getElementById("rw1t").value);
        const g = Number(document.getElementById("rw1g").value);
        document.getElementById("rw1eV").textContent = `${e.toFixed(1)} W/m²`;
        document.getElementById("rw1nV").textContent = `f/${fn.toFixed(1)}`;
        document.getElementById("rw1tV").textContent = `${t} ms`;
        document.getElementById("rw1gV").textContent = `${g.toFixed(1)}×`;
        const eImg = 0.8 * (0.6 / Math.PI) * e * (Math.PI / (4 * fn * fn));
        const nGam = (eImg * (3.45e-6) ** 2 * (t * 1e-3)) / (P.photonEnergyEv(550) * P.Q_ELECTRON);
        const muE = 0.6 * nGam;
        const dn = Math.min(4095, 64 + 0.2 * muE * g);
        const snr = muE / Math.sqrt(muE + 9);
        document.getElementById("rw1o").innerHTML = `
          <div class="kpi">光子流接力: <b>${nGam.toFixed(0)} γ</b></div>
          <div class="kpi">硅交棒产生电子: <b>${muE.toFixed(0)} e⁻</b> ${muE > 10000 ? '<span style="color:#dc2626">(满阱饱和!)</span>' : ""}</div>
          <div class="kpi">真实时间 SNR: <b>${snr.toFixed(1)}</b></div>
          <div class="kpi">RAW 输出 (12-bit): <b>${dn.toFixed(0)} DN</b> ${dn >= 4095 ? '<span style="color:#dc2626">(ADC削顶)</span>' : ""}</div>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 2. main-photon-budget / 10. app-energy-brightness */
    else if (id === "main-photon-budget" || id === "app-energy-brightness") {
      const pfx = id === "main-photon-budget" ? "rw2a" : "rw2b";
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>比较方式</label><select id="${pfx}M"><option value="energy" selected>等总辐射光能 0.5 fJ（不同光子数）</option><option value="photons">等期望光子数 1,000 γ（单光子能量不同）</option></select></div>
        </div>
        <svg id="${pfx}Svg" class="plot" viewBox="0 0 640 135" style="margin-top:8px;"></svg>`;
      const upd = () => {
        const m = document.getElementById(`${pfx}M`).value;
        const cnts = m === "photons" ? [1000, 1000, 1000] : [1133, 1385, 1636];
        const cols = ["#2563eb", "#16a34a", "#dc2626"];
        const lbls = ["450nm 蓝光 (2.76 eV)", "550nm 绿光 (2.25 eV)", "650nm 红光 (1.91 eV)"];
        const rows = cnts.map((c, i) => {
          const w = (c / 1700) * 280;
          const dn = Math.round(64 + 0.2 * 0.6 * c);
          return `<text x="14" y="${30 + i * 38}" font-size="11.5" font-weight="700" fill="${cols[i]}">${lbls[i]}</text>
            <rect x="170" y="${15 + i * 38}" width="${w.toFixed(1)}" height="20" rx="4" fill="${cols[i]}" opacity="0.85"/>
            <text x="${(178 + w).toFixed(1)}" y="${30 + i * 38}" font-size="11" font-weight="700" fill="#0f172a">${c} 光子 → ${Math.round(c * 0.6)} e⁻ → ${dn} DN</text>`;
        }).join("");
        document.getElementById(`${pfx}Svg`).innerHTML = `<rect x="2" y="2" width="636" height="131" rx="6" fill="#f8fafc" stroke="#cbd5e1"/>${rows}`;
      };
      document.getElementById(`${pfx}M`).addEventListener("change", upd);
      upd();
    }

    /* 3. main-optics-focus / 6. app-geo-raybench */
    else if (id === "main-optics-focus" || id === "app-geo-raybench") {
      const pfx = id === "main-optics-focus" ? "rw3a" : "rw3b";
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>焦距 f <span id="${pfx}fV">40 mm</span></label><input id="${pfx}f" type="range" min="20" max="70" step="2" value="40"></div>
          <div class="ctrl"><label>物距 u <span id="${pfx}uV">120 mm</span></label><input id="${pfx}u" type="range" min="60" max="500" step="5" value="120"></div>
          <div class="ctrl"><label>模式</label><select id="${pfx}s"><option value="auto">Sensor 追随像面 v</option><option value="focal">锁死在 F'（近处必糊）</option></select></div>
        </div>
        <svg id="${pfx}Svg" class="plot" viewBox="0 0 640 150" style="margin-top:8px;"></svg>`;
      const upd = () => {
        const f = Number(document.getElementById(`${pfx}f`).value);
        const u = Number(document.getElementById(`${pfx}u`).value);
        const lockF = document.getElementById(`${pfx}s`).value === "focal";
        document.getElementById(`${pfx}fV`).textContent = `${f} mm`;
        document.getElementById(`${pfx}uV`).textContent = u >= 490 ? "≈ ∞" : `${u} mm`;
        const v = u <= f + 1 ? 300 : (f * u) / (u - f);
        const lx = 260, ay = 78, sc = 1.6;
        const fpX = lx + f * sc;
        const vX = Math.min(605, lx + v * sc);
        const sensX = lockF ? fpX : vX;
        const objX = Math.max(32, lx - Math.min(220, u * 0.8));
        document.getElementById(`${pfx}Svg`).innerHTML = `
          <rect x="2" y="2" width="636" height="146" rx="6" fill="#f8fafc" stroke="#cbd5e1"/>
          <line x1="20" y1="${ay}" x2="620" y2="${ay}" stroke="#94a3b8" stroke-dasharray="4 3"/>
          <ellipse cx="${lx}" cy="${ay}" rx="7" ry="48" fill="#e0e7ff" stroke="#4f46e5" stroke-width="2"/>
          <line x1="${objX}" y1="${ay}" x2="${objX}" y2="44" stroke="#0f172a" stroke-width="3"/>
          <line x1="${fpX.toFixed(1)}" y1="24" x2="${fpX.toFixed(1)}" y2="128" stroke="#ef4444" stroke-dasharray="4 3"/>
          <text x="${fpX.toFixed(1)}" y="19" text-anchor="middle" font-size="10" font-weight="800" fill="#dc2626">F' (v=f)</text>
          <polyline fill="none" stroke="#e11d48" stroke-width="1.8" points="${objX},44 ${lx},44 ${fpX.toFixed(1)},${ay} ${vX.toFixed(1)},${(ay + (34 * (vX - fpX)) / Math.max(8, fpX - lx)).toFixed(1)}"/>
          <polyline fill="none" stroke="#ea580c" stroke-width="1.8" points="${objX},44 ${lx},${ay} ${vX.toFixed(1)},${(ay + ((vX - lx) * 34) / (lx - objX)).toFixed(1)}"/>
          <rect x="${(sensX - 3).toFixed(1)}" y="34" width="6" height="88" fill="#10b981"/>
          <text x="${vX.toFixed(1)}" y="140" text-anchor="middle" font-size="10.5" font-weight="800" fill="#059669">共轭像面 v=${v.toFixed(1)}mm (比 F' 退后 +${(v - f).toFixed(1)}mm)</text>`;
      };
      body.querySelectorAll("input,select").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 4. main-gain-vs-exp */
    else if (id === "main-gain-vs-exp") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>短曝电子 μ_e <span id="rw4mV">60 e⁻</span></label><input id="rw4m" type="range" min="20" max="200" step="10" value="60"></div>
          <div class="ctrl"><label>提亮倍率 <span id="rw4gV">4.0×</span></label><input id="rw4g" type="range" min="1" max="8" step="0.5" value="4"></div>
        </div>
        <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:8px;">
          <canvas id="rw4c" width="220" height="90"></canvas>
          <div class="kpi-strip" id="rw4o" style="margin:0;border:0;padding:0;"></div>
        </div>`;
      const upd = () => {
        const mu = Number(document.getElementById("rw4m").value), mul = Number(document.getElementById("rw4g").value);
        document.getElementById("rw4mV").textContent = `${mu} e⁻`; document.getElementById("rw4gV").textContent = `${mul.toFixed(1)}×`;
        const c = document.getElementById("rw4c"), ctx = c.getContext("2d"), img = ctx.createImageData(220, 90), rng = P.mulberry32(7);
        const sc = 155 / Math.max(1, mu * mul * 1.2);
        for (let y = 0; y < 90; y++) for (let x = 0; x < 220; x++) {
          const idx = (y * 220 + x) * 4;
          if (Math.abs(x - 110) < 1) { img.data[idx] = 99; img.data[idx + 1] = 102; img.data[idx + 2] = 241; img.data[idx + 3] = 255; continue; }
          const mod = 1 + 0.14 * Math.sin(0.26 * x);
          const e = x < 110 ? (P.poissonApprox(mu * mod, rng) + 3 * P.randn(rng)) * mul : P.poissonApprox(mu * mul * mod, rng) + 3 * P.randn(rng);
          const u = P.clamp(Math.round(e * sc), 0, 255);
          img.data[idx] = u; img.data[idx + 1] = u; img.data[idx + 2] = u; img.data[idx + 3] = 255;
        }
        ctx.putImageData(img, 0, 0);
        const s1 = mu / Math.sqrt(mu + 9), s2 = (mu * mul) / Math.sqrt(mu * mul + 9);
        document.getElementById("rw4o").innerHTML = `<div class="kpi">左(增益): SNR <b>${s1.toFixed(1)}</b></div><div class="kpi">右(真曝光): SNR <b>${s2.toFixed(1)}</b></div>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 5. app-four-models */
    else if (id === "app-four-models") {
      body.innerHTML = `
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
          <button class="btn btn-xs" data-v="geo">1. 几何(路径)</button>
          <button class="btn btn-xs" data-v="wave">2. 波动(衍射)</button>
          <button class="btn btn-xs" data-v="quant">3. 量子(散粒)</button>
          <button class="btn btn-xs" data-v="semi">4. 半导体(吸收)</button>
        </div>
        <div class="kpi" id="rw5o" style="line-height:1.6;"></div>`;
      const desc = {
        geo: "<b>几何视角</b>：像把尺子量角度和距离——告诉我们焦距 f、像面 v 在哪儿以及视野 FOV 有多宽。",
        wave: "<b>波动视角</b>：把光看作电磁波——解释了为什么小光圈会按 2.44λN 糊出 Airy 斑、为何偏振片能消反光。",
        quant: "<b>量子视角</b>：光以一颗颗能量 hν 交割——平均 100 颗光子时仍有 ±10 颗随机散粒抖动。",
        semi: "<b>半导体视角</b>：光子必须跨过硅 1.12 eV 带隙（λ ≤ 1107 nm）并被耗尽区电场及时拉走才成信号。"
      };
      const setV = (k) => { document.getElementById("rw5o").innerHTML = desc[k]; };
      body.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => setV(b.dataset.v)));
      setV("geo");
    }

    /* 7. app-wave-optics */
    else if (id === "app-wave-optics") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>两光束相位差 Δφ <span id="rw7pV">0°</span></label><input id="rw7p" type="range" min="0" max="360" step="15" value="0"></div>
          <div class="ctrl"><label>狭缝宽度 a <span id="rw7aV">10 μm</span></label><input id="rw7a" type="range" min="3" max="25" step="1" value="10"></div>
        </div>
        <svg id="rw7Svg" class="plot" viewBox="0 0 640 130" style="margin-top:8px;"></svg>`;
      const upd = () => {
        const phi = Number(document.getElementById("rw7p").value), a = Number(document.getElementById("rw7a").value);
        document.getElementById("rw7pV").textContent = `${phi}°`; document.getElementById("rw7aV").textContent = `${a} μm`;
        const rad = (phi * Math.PI) / 180;
        const inten = 0.5 * (1 + Math.cos(rad));
        const ptsW = [], ptsD = [];
        for (let i = 0; i <= 60; i++) {
          const th = (i / 60) * 2 * Math.PI;
          ptsW.push(`${(20 + i * 3.8).toFixed(1)},${(66 - 18 * (Math.sin(th) + Math.sin(th + rad))).toFixed(1)}`);
          const u = ((i - 30) * 0.14) * (10 / a);
          const d = Math.abs(u) < 1e-6 ? 1 : (Math.sin(Math.PI * u) / (Math.PI * u)) ** 2;
          ptsD.push(`${(340 + i * 4.5).toFixed(1)},${(104 - d * 78).toFixed(1)}`);
        }
        document.getElementById("rw7Svg").innerHTML = `
          <rect x="4" y="4" width="310" height="122" rx="6" fill="#0f172a"/><polyline fill="none" stroke="#38bdf8" stroke-width="2.4" points="${ptsW.join(" ")}"/>
          <text x="159" y="116" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">干涉光强 = ${(inten * 100).toFixed(0)}% (Δφ=${phi}°)</text>
          <rect x="326" y="4" width="310" height="122" rx="6" fill="#f8fafc" stroke="#cbd5e1"/><polyline fill="none" stroke="#4f46e5" stroke-width="2.4" points="${ptsD.join(" ")}"/>
          <text x="481" y="118" text-anchor="middle" font-size="11" font-weight="700" fill="#4338ca">狭缝 a=${a}μm → 衍射展宽角 ∝ λ/a</text>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 8. app-quantum-poisson */
    else if (id === "app-quantum-poisson") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>期望光子数 μ_γ <span id="rw8mV">25 γ</span></label><input id="rw8m" type="range" min="4" max="200" step="2" value="25"></div>
          <div class="ctrl" style="display:flex;align-items:flex-end;"><button type="button" class="btn" id="rw8b">🎲 连拍 8 帧实测光子数</button></div>
        </div>
        <div class="kpi-strip" id="rw8o"></div>`;
      let seed = 101;
      const upd = () => {
        const mu = Number(document.getElementById("rw8m").value);
        document.getElementById("rw8mV").textContent = `${mu} γ`;
        const rng = P.mulberry32(seed);
        const shots = Array.from({ length: 8 }, () => P.poissonApprox(mu, rng));
        document.getElementById("rw8o").innerHTML = `
          <div class="kpi">理论 σ_shot = √μ: <b>${Math.sqrt(mu).toFixed(2)} γ</b> (相对波动 <b>${(100 / Math.sqrt(mu)).toFixed(1)}%</b>)</div>
          <div class="kpi">8 帧实测计数: <b>[${shots.join(", ")}]</b></div>`;
      };
      document.getElementById("rw8m").addEventListener("input", upd);
      document.getElementById("rw8b").addEventListener("click", () => { seed += 13; upd(); });
      upd();
    }

    /* 9. app-luther-ives */
    else if (id === "app-luther-ives") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>同为 5000K 白灯类型</label><select id="rw9s"><option value="blackbody">连续日光/黑体</option><option value="wled" selected>蓝光+荧光粉白光 LED</option><option value="rgb">RGB 三峰混光 LED</option></select></div>
          <div class="ctrl"><label>CFA 通道重叠宽 σ <span id="rw9wV">36 nm</span></label><input id="rw9w" type="range" min="18" max="60" step="2" value="36"></div>
        </div>
        <div class="kpi-strip" id="rw9o"></div>`;
      const upd = () => {
        const s = document.getElementById("rw9s").value, ov = Number(document.getElementById("rw9w").value);
        document.getElementById("rw9wV").textContent = `${ov} nm`;
        let r = 0, g = 0, b = 0, bd = 0;
        for (let l = 400; l <= 700; l += 10) {
          const sp = P.lightSourceSpd(s, l);
          const refl = 0.08 + 0.8 / (1 + Math.exp(-(l - 585) / 14));
          const def = refl + 0.35 * Math.exp(-0.5 * ((l - 485) / 15) ** 2);
          r += sp * refl * Math.exp(-0.5 * ((l - 610) / ov) ** 2);
          g += sp * refl * Math.exp(-0.5 * ((l - 535) / ov) ** 2);
          b += sp * refl * Math.exp(-0.5 * ((l - 460) / ov) ** 2);
          bd += sp * def * Math.exp(-0.5 * ((l - 460) / ov) ** 2);
        }
        const diff = (Math.abs(bd - b) / Math.max(1e-4, b)) * 100;
        const kappa = (1.6 + (ov / 26) ** 2.2).toFixed(1);
        document.getElementById("rw9o").innerHTML = `
          <div class="kpi">RAW 红绿蓝比: <b>${(r / g).toFixed(2)} : 1.00 : ${(b / g).toFixed(2)}</b></div>
          <div class="kpi">485nm 缺陷 B 通道反差: <b>${diff.toFixed(1)}%</b></div>
          <div class="kpi">CCM 条件数 (噪声放大): <b>${kappa}×</b></div>`;
      };
      body.querySelectorAll("input,select").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 11. app-distance-paradox */
    else if (id === "app-distance-paradox") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>移动对象</label><select id="rw11t"><option value="ext" selected>固定照明，把相机离大白墙拉远 d 倍</option><option value="pt">固定相机，把点光源离物体拉远 r 倍</option></select></div>
          <div class="ctrl"><label>距离倍率 <span id="rw11dV">2.0×</span></label><input id="rw11d" type="range" min="0.5" max="4.0" step="0.5" value="2.0"></div>
        </div>
        <div class="kpi-strip" id="rw11o"></div>`;
      const upd = () => {
        const t = document.getElementById("rw11t").value, d = Number(document.getElementById("rw11d").value);
        document.getElementById("rw11dV").textContent = `${d.toFixed(1)}×`;
        document.getElementById("rw11o").innerHTML = t === "pt"
          ? `<div class="kpi">目标照度比例: <b style="color:#dc2626;">${(100 / (d * d)).toFixed(1)}% (严格按 1/r² 暴跌!)</b></div>`
          : `<div class="kpi">单点立体角: <b>${(100 / (d * d)).toFixed(1)}%</b></div><div class="kpi">单像元覆盖墙面积: <b>${(d * d).toFixed(2)}×</b></div><div class="kpi">最终单像元照度: <b style="color:#059669;">100% (双向抵消不变!)</b></div>`;
      };
      body.querySelectorAll("input,select").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 12. app-brdf-brewster */
    else if (id === "app-brdf-brewster") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>表面入射角 θ₁ <span id="rw12aV">56°</span></label><input id="rw12a" type="range" min="0" max="85" step="1" value="56"></div>
        </div>
        <div class="kpi-strip" id="rw12o"></div>`;
      const upd = () => {
        const a = Number(document.getElementById("rw12a").value), fr = P.fresnel(a, 1.0, 1.5);
        document.getElementById("rw12aV").textContent = `${a}°`;
        document.getElementById("rw12o").innerHTML = `
          <div class="kpi">R_s (s偏振): <b>${(fr.rs * 100).toFixed(1)}%</b></div>
          <div class="kpi">R_p (p偏振): <b>${(fr.rp * 100).toFixed(2)}%</b> ${Math.abs(a - 56.3) < 1.5 ? '<b style="color:#059669">(Brewster 消光点!)</b>' : ""}</div>
          <div class="kpi">反光偏振度 DoLP: <b>${fr.dolp.toFixed(3)}</b></div>`;
      };
      document.getElementById("rw12a").addEventListener("input", upd);
      upd();
    }

    /* 13. app-dof-telecentric */
    else if (id === "app-dof-telecentric") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>工作光圈 f/# <span id="rw13nV">f/4.0</span></label><input id="rw13n" type="range" min="1.4" max="22" step="0.2" value="4.0"></div>
          <div class="ctrl"><label>工件高度波动 Δu <span id="rw13duV">10 mm</span></label><input id="rw13du" type="range" min="0" max="25" step="1" value="10"></div>
        </div>
        <div class="kpi-strip" id="rw13o"></div>`;
      const upd = () => {
        const fn = Number(document.getElementById("rw13n").value), du = Number(document.getElementById("rw13du").value);
        document.getElementById("rw13nV").textContent = `f/${fn.toFixed(1)}`; document.getElementById("rw13duV").textContent = `${du} mm`;
        const dof = P.dofCalc(50, fn, 300, 0.01), airy = 2.44 * 0.55 * fn;
        const errPct = (du / (300 - 50)) * 100;
        document.getElementById("rw13o").innerHTML = `
          <div class="kpi">50mm镜头景深(u=300,c=10μm): <b>${dof.dof.toFixed(1)} mm</b></div>
          <div class="kpi">Airy 衍射斑: <b>${airy.toFixed(1)} μm</b> ${airy > 10 ? '<span style="color:#dc2626">(已超越 c=10μm，全屏变糊!)</span>' : ""}</div>
          <div class="kpi">普通镜头尺寸误差: <b style="color:#dc2626">${errPct.toFixed(1)}%</b> ｜ 物方远心: <b style="color:#059669">≈ 0.0%</b></div>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 14. app-psf-mtf */
    else if (id === "app-psf-mtf") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>光圈 f/# <span id="rw14nV">f/4.0</span></label><input id="rw14n" type="range" min="2" max="16" step="0.5" value="4.0"></div>
          <div class="ctrl"><label>离焦斑直径 <span id="rw14dV">2.0 μm</span></label><input id="rw14d" type="range" min="0" max="10" step="0.5" value="2.0"></div>
        </div>
        <svg id="rw14Svg" class="plot" viewBox="0 0 600 135" style="margin-top:8px;"></svg>`;
      const upd = () => {
        const fn = Number(document.getElementById("rw14n").value), def = Number(document.getElementById("rw14d").value);
        document.getElementById("rw14nV").textContent = `f/${fn.toFixed(1)}`; document.getElementById("rw14dV").textContent = `${def.toFixed(1)} μm`;
        const pts = []; let mtf100 = 0;
        for (let i = 0; i <= 80; i++) {
          const nu = (i / 80) * 200;
          const m = P.diffractionMtf(nu, 0.00055, fn) * Math.exp(-2 * ((Math.PI * 0.25 * def * 1e-3 * nu) ** 2));
          if (Math.abs(nu - 100) < 2) mtf100 = m;
          pts.push(`${(40 + (nu / 200) * 520).toFixed(1)},${(110 - m * 88).toFixed(1)}`);
        }
        document.getElementById("rw14Svg").innerHTML = `<rect x="40" y="18" width="520" height="92" fill="#f8fafc" stroke="#94a3b8"/>
          <polyline fill="none" stroke="#4f46e5" stroke-width="2.6" points="${pts.join(" ")}"/>
          <text x="300" y="128" text-anchor="middle" font-size="11" font-weight="700" fill="#1e293b">0→200 lp/mm ｜ 100 lp/mm 处对比度保留率 MTF = ${(mtf100 * 100).toFixed(1)}%</text>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 15. app-cra-ir */
    else if (id === "app-cra-ir") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>CRA 失配角 Δ <span id="rw15cV">10°</span></label><input id="rw15c" type="range" min="0" max="20" step="1" value="10"></div>
          <div class="ctrl"><label>非目标 IR 背景 μ_IR <span id="rw15iV">800 e⁻</span></label><input id="rw15i" type="range" min="0" max="2000" step="100" value="800"></div>
        </div>
        <div class="kpi-strip" id="rw15o"></div>`;
      const upd = () => {
        const dc = Number(document.getElementById("rw15c").value), ir = Number(document.getElementById("rw15i").value);
        document.getElementById("rw15cV").textContent = `${dc}°`; document.getElementById("rw15iV").textContent = `${ir} e⁻`;
        const rgEdge = (Math.exp(-0.0048 * dc * dc) * (1 + 0.006 * dc)) / Math.exp(-0.0032 * dc * dc);
        const cMixed = 100 / (1000 + ir);
        document.getElementById("rw15o").innerHTML = `
          <div class="kpi">边缘 R/G 相对中心偏色比: <b>${rgEdge.toFixed(2)}×</b></div>
          <div class="kpi">可见光有效对比度 (μ_V=1000, A_V=100): <b>${(cMixed * 100).toFixed(2)}%</b> (纯可见 10.0%)</div>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 16. app-si-depth */
    else if (id === "app-si-depth") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>光子波长 λ <span id="rw16lV">550 nm</span></label><input id="rw16l" type="range" min="400" max="1200" step="25" value="550"></div>
        </div>
        <div class="kpi-strip" id="rw16o"></div>`;
      const upd = () => {
        const l = Number(document.getElementById("rw16l").value), d = P.siliconAbsDepthUm(l), ev = P.photonEnergyEv(l);
        document.getElementById("rw16lV").textContent = `${l} nm`;
        document.getElementById("rw16o").innerHTML = `
          <div class="kpi">单光子能量: <b>${ev.toFixed(2)} eV</b></div>
          <div class="kpi">硅 1/e 吸收深度: <b>${l > 1107 ? "无法带间吸收 (&gt;1107 nm 穿透)" : d.toFixed(2) + " μm"}</b></div>
          <div class="kpi">命运提示: <b>${l < 460 ? "表层极浅吸收 (注意界面复合)" : (l <= 700 ? "耗尽区高效收集" : (l <= 1107 ? "深层扩散，易跨像素电学串扰" : "需要 InGaAs/热像仪"))}</b></div>`;
      };
      document.getElementById("rw16l").addEventListener("input", upd);
      upd();
    }

    /* 17. app-pixel-sinc */
    else if (id === "app-pixel-sinc") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>条纹频率 / Nyquist <span id="rw17fV">1.20×</span></label><input id="rw17f" type="range" min="0.2" max="1.7" step="0.05" value="1.20"></div>
          <div class="ctrl" style="display:flex;align-items:center;"><label><input id="rw17o" type="checkbox"> 装上双折射 OLPF</label></div>
        </div>
        <div class="kpi-strip" id="rw17out"></div>`;
      const upd = () => {
        const fr = Number(document.getElementById("rw17f").value), olpf = document.getElementById("rw17o").checked;
        document.getElementById("rw17fV").textContent = `${fr.toFixed(2)}× Nyq`;
        const mPix = Math.abs(P.sinc(fr * 0.5)) * (olpf ? Math.abs(Math.cos(Math.PI * fr * 0.5)) : 1);
        document.getElementById("rw17out").innerHTML = `
          <div class="kpi">像元积分后剩余调制: <b>${(mPix * 100).toFixed(1)}%</b></div>
          <div class="kpi">采样状态: <b style="color:${fr > 1 ? "#dc2626" : "#059669"}">${fr > 1 ? `⚠ 折叠成 ${Math.abs(2 - fr).toFixed(2)}× 低频假条纹` : "✓ Nyquist 界内忠实还原"}</b></div>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 18. app-a12-chain */
    else if (id === "app-a12-chain") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>平均信号电子 μ_e <span id="rw18eV">400 e⁻</span></label><input id="rw18e" type="range" min="50" max="2000" step="50" value="400"></div>
          <div class="ctrl"><label>预采样总 MTF <span id="rw18mV">0.31</span></label><input id="rw18m" type="range" min="0.05" max="0.85" step="0.02" value="0.31"></div>
        </div>
        <div class="kpi-strip" id="rw18o"></div>`;
      const upd = () => {
        const mu = Number(document.getElementById("rw18e").value), mtf = Number(document.getElementById("rw18m").value);
        document.getElementById("rw18eV").textContent = `${mu} e⁻`; document.getElementById("rw18mV").textContent = mtf.toFixed(2);
        const amp = mu * 0.2 * mtf, noise = Math.sqrt(mu + 9), ratio = amp / noise;
        document.getElementById("rw18o").innerHTML = `
          <div class="kpi">20%纹理衰减后调制: <b>${amp.toFixed(1)} e⁻</b></div>
          <div class="kpi">单像元噪声 RMS (σ_r=3): <b>${noise.toFixed(1)} e⁻</b></div>
          <div class="kpi">调制/噪声比: <b style="color:${ratio < 1 ? "#dc2626" : "#059669"}">${ratio.toFixed(2)}× ${ratio < 1 ? "(被噪声淹没!)" : "(清晰可检)"}</b></div>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 19. att01-wien-filter */
    else if (id === "att01-wien-filter") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>黑体温度 T <span id="rw19tV">300 K (27°C)</span></label><input id="rw19t" type="range" min="250" max="6000" step="50" value="300"></div>
          <div class="ctrl"><label>滤镜搭配方案</label><select id="rw19f"><option value="1">1. 原装彩色机 (内置 IR-cut)</option><option value="2">2. 原装 + 外置 IR-pass (两边互相封杀!)</option><option value="3">3. 拆 IR-cut + 850nm 带通 (纯近红外)</option></select></div>
        </div>
        <div class="kpi-strip" id="rw19o"></div>`;
      const upd = () => {
        const T = Number(document.getElementById("rw19t").value), f = document.getElementById("rw19f").value;
        document.getElementById("rw19tV").textContent = `${T} K (${T - 273}°C)`;
        const pkNm = 2897772 / T, ev = 1239.84 / pkNm;
        const fTxt = f === "1" ? "400–675 nm 可见光" : (f === "2" ? "⚠ 仅微弱过渡泄漏" : "850 nm 近红外反射（仍看不到室温热辐射!）");
        document.getElementById("rw19o").innerHTML = `
          <div class="kpi">Wien 辐射峰 λ_max: <b>${pkNm.toFixed(0)} nm (${ev.toFixed(3)} eV)</b></div>
          <div class="kpi">普通硅相机能看见热发光？: <b>${pkNm <= 1107 ? "✅ 是" : "❌ 否 (&lt;1.12 eV)"}</b></div>
          <div class="kpi">滤镜通带结果: <b>${fTxt}</b></div>`;
      };
      body.querySelectorAll("input,select").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 20. att02-4t-cds */
    else if (id === "att02-4t-cds") {
      body.innerHTML = `
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px;">
          <button class="btn btn-xs" data-s="1">① PPD 积分 800e⁻</button>
          <button class="btn btn-xs" data-s="2">② 复位 FD 并采 V_rst (含随机 +26e⁻ kTC)</button>
          <button class="btn btn-xs" data-s="3">③ 开 TG 把 800e⁻ 倒入 FD (合计 826e⁻)</button>
          <button class="btn btn-xs" data-s="4">④ 采 V_sig 并差分 → 完美消掉 kTC！</button>
        </div>
        <div class="kpi" id="rw20o"></div>`;
      const msgs = {
        1: "<b>步骤 ①：</b> 曝光期间光生电子存在 PPD 势阱内（800 e⁻），TG 转移栅关闭，与 FD 互不干扰。",
        2: "<b>步骤 ②：</b> 读出前先断开 RST 复位管，在 FD 电容上留下随机 kTC 热偏置（假设本次恰为 +26 e⁻），立即采样记住底数 <b>V_rst = 26 e⁻</b>。",
        3: "<b>步骤 ③：</b> 在几微秒后拉高 TG 闸门，将 PPD 内 800 e⁻ 全部推入同一个 FD 节点，此时 FD 上总等效电压对应 <b>26 + 800 = 826 e⁻</b>。",
        4: "<b>步骤 ④ True CDS 奇迹：</b> 立即采样 <b>V_sig = 826 e⁻</b> 并做模拟差分 <b>V_sig − V_rst = 826 − 26 = 精确 800 e⁻</b>！随机 kTC 噪声被当场减零。"
      };
      const setS = (s) => { document.getElementById("rw20o").innerHTML = msgs[s]; };
      body.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => setS(Number(b.dataset.s))));
      setS(4);
    }

    /* 21. att02-ptc-mini */
    else if (id === "att02-ptc-mini") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>PRNU 不均匀性 <span id="rw21pV">1.5%</span></label><input id="rw21p" type="range" min="0" max="3" step="0.5" value="1.5"></div>
          <div class="ctrl" style="display:flex;align-items:center;"><label><input id="rw21d" type="checkbox" checked> 开启 EMVA 双帧差分消 PRNU</label></div>
        </div>
        <div class="kpi-strip" id="rw21o"></div>`;
      const upd = () => {
        const prnu = Number(document.getElementById("rw21p").value) / 100, diff = document.getElementById("rw21d").checked;
        document.getElementById("rw21pV").textContent = `${(prnu * 100).toFixed(1)}%`;
        const sigDiff = Math.sqrt(8000 + 9), sigSingle = Math.sqrt(8000 + 9 + (8000 * prnu) ** 2);
        document.getElementById("rw21o").innerHTML = `
          <div class="kpi">在 μ_e=8,000 e⁻ 处测得噪声: <b>${(diff ? sigDiff : sigSingle).toFixed(1)} e⁻</b> (真散粒≈89.4 e⁻)</div>
          <div class="kpi">PTC 斜率表现: <b style="color:${diff ? "#059669" : "#dc2626"}">${diff ? "✓ 标准斜率 1/2，精确反演 K" : "⚠ 被 PRNU 抬成斜率 1，反演 K 严重虚高!"}</b></div>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 22. att03-stride-mipi */
    else if (id === "att03-stride-mipi") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>解码错误类型</label><select id="rw22t"><option value="ok">✓ 正确对齐</option><option value="msb">✗ 错把 LSB 当 MSB 右移 6 位</option><option value="stride" selected>✗ 漏算 Stride 行尾填充</option></select></div>
        </div>
        <div style="display:flex;gap:12px;align-items:center;margin-top:8px;">
          <canvas id="rw22c" width="120" height="80"></canvas>
          <div class="kpi" id="rw22o"></div>
        </div>`;
      const upd = () => {
        const t = document.getElementById("rw22t").value, c = document.getElementById("rw22c"), ctx = c.getContext("2d"), img = ctx.createImageData(120, 80);
        for (let y = 0; y < 80; y++) for (let x = 0; x < 120; x++) {
          const sx = t === "stride" ? (x + y * 5) % 120 : x;
          const v = sx > 45 && sx < 75 && y > 15 && y < 65 ? 230 : 45;
          const u = t === "msb" ? v >> 4 : v;
          const idx = (y * 120 + x) * 4;
          img.data[idx] = u; img.data[idx + 1] = u; img.data[idx + 2] = u; img.data[idx + 3] = 255;
        }
        ctx.putImageData(img, 0, 0);
        document.getElementById("rw22o").innerHTML = t === "ok" ? "矩形白块垂直对齐" : (t === "msb" ? "⚠ 亮度瞬间暴跌 64× 几近全黑!" : "⚠ 矩形逐行斜裂错位 + 色彩相位漂移!");
      };
      document.getElementById("rw22t").addEventListener("change", upd);
      upd();
    }

    /* 23. att03-blc-pwl */
    else if (id === "att03-blc-pwl") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>读出噪声 σ_r <span id="rw23rV">3.0 DN</span></label><input id="rw23r" type="range" min="1" max="8" step="0.5" value="3.0"></div>
          <div class="ctrl"><label>PWL 高光压缩比 <span id="rw23pV">1/32×</span></label><input id="rw23p" type="range" min="4" max="64" step="4" value="32"></div>
        </div>
        <div class="kpi-strip" id="rw23o"></div>`;
      const upd = () => {
        const rn = Number(document.getElementById("rw23r").value), r = Number(document.getElementById("rw23p").value);
        document.getElementById("rw23rV").textContent = `${rn.toFixed(1)} DN`; document.getElementById("rw23pV").textContent = `1/${r}×`;
        const bias = (rn / Math.sqrt(2 * Math.PI)).toFixed(2);
        document.getElementById("rw23o").innerHTML = `
          <div class="kpi">有符号纯黑均值: <b style="color:#059669">0.00 DN</b></div>
          <div class="kpi">过早 max(0,x-B) 截断偏置: <b style="color:#dc2626">+${bias} DN (暗部发绿/紫元凶!)</b></div>
          <div class="kpi">高光段 PWL 反压扩噪声方差放大: <b>${r * r}×</b></div>`;
      };
      body.querySelectorAll("input").forEach((el) => el.addEventListener("input", upd));
      upd();
    }

    /* 24. att04-cfa-ryyb */
    else if (id === "att04-cfa-ryyb") {
      body.innerHTML = `
        <div class="widget-grid">
          <div class="ctrl"><label>起始坐标偏移</label><select id="rw24s"><option value="0,0">偶数对齐 → RGGB</option><option value="1,0">x₀ 奇数 → GRBG (偏绿/洋红!)</option><option value="0,1">y₀ 奇数 → GBRG</option><option value="1,1">x₀,y₀ 均奇 → BGGR (红蓝互换!)</option></select></div>
          <div class="ctrl"><label>阵列对比</label><select id="rw24t"><option value="rggb">标准 RGGB (CCM 条件数低)</option><option value="ryyb">RYYB (多进 ~35% 光，但暗部彩噪被放大!)</option></select></div>
        </div>
        <div class="kpi-strip" id="rw24o"></div>`;
      const upd = () => {
        const [x0, y0] = document.getElementById("rw24s").value.split(",").map(Number);
        const res = P.cfaPhaseAfterTransform("RGGB", x0 === 1, y0 === 1, "none");
        const ryyb = document.getElementById("rw24t").value === "ryyb";
        document.getElementById("rw24o").innerHTML = `
          <div class="kpi">实际 CFA 相位: <b style="color:${res.name === "RGGB" ? "#059669" : "#dc2626"}">${res.name}</b></div>
          <div class="kpi">${ryyb ? "RYYB 解算 G ≈ Y − R：亮度进光 +35%，但 CCM 减法放大暗部彩噪约 2–3×" : "RGGB：光谱正交性好，暗部彩噪低且白平衡稳定"}</div>`;
      };
      body.querySelectorAll("select").forEach((el) => el.addEventListener("change", upd));
      upd();
    }
  }

  function mountAll(container) {
    const anchors = Array.from(container.querySelectorAll(".inline-lab-anchor[data-widget]"));
    if (!anchors.length) return;
    const mountOne = (el) => {
      if (el.dataset.mounted === "1") return;
      el.dataset.mounted = "1";
      const id = el.dataset.widget;
      const body = buildCardShell(el, id);
      renderWidget(id, body);
    };
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver((entries) => {
        entries.forEach((en) => {
          if (en.isIntersecting) {
            mountOne(en.target);
            io.unobserve(en.target);
          }
        });
      }, { rootMargin: "320px" });
      anchors.forEach((el) => io.observe(el));
    } else {
      anchors.forEach(mountOne);
    }
  }

  global.ReaderWidgets = { mountAll, toggle };
})(window);
