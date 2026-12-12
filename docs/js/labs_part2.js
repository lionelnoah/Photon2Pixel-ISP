/* Stage 1 Virtual Labs — Part 2: Lab 04 (CMOS/CDS/PTC), Lab 05 (Noise/Sampling/CNR), Lab 06 (RAW/MIPI/BLC/PWL/DPC), Lab 07 (Bayer/FFT/RYYB/DoFP) */
(function (global) {
  "use strict";
  const P = global.P2P;

  /* ==================== LAB 04 (4T PPD CDS, Shutter, DCG/LOFIC, EMVA PTC) ==================== */
  let lab4Concept = "ptc";
  let cdsStep = 4;
  function setLab4Concept(k) {
    lab4Concept = k;
    document.querySelectorAll("#lab4 .concept-pill").forEach((b) => b.classList.toggle("active", b.dataset.concept === k));
    runLab4();
  }
  function setCdsStep(s) {
    cdsStep = s;
    runLab4();
  }

  function runLab4() {
    const kTrue = Number(document.getElementById("l4K").value);
    const rnTrue = Number(document.getElementById("l4Rn").value);
    const fwc = Number(document.getElementById("l4Fwc").value);
    const prnu = Number(document.getElementById("l4Prnu").value) / 100;
    const tempC = Number(document.getElementById("l4TempC").value);
    const flkExpMs = Number(document.getElementById("l4FlkExp").value);
    const dcgMode = document.getElementById("l4Dcg").value;

    document.getElementById("l4KVal").textContent = `${kTrue.toFixed(2)} DN/e⁻`;
    document.getElementById("l4RnVal").textContent = `${rnTrue.toFixed(1)} e⁻`;
    document.getElementById("l4FwcVal").textContent = `${fwc} e⁻`;
    document.getElementById("l4PrnuVal").textContent = `${(prnu * 100).toFixed(1)}%`;
    document.getElementById("l4TempCVal").textContent = `${tempC} °C`;
    document.getElementById("l4FlkExpVal").textContent = `${flkExpMs.toFixed(1)} ms`;

    // Dark current Arrhenius factor (~doubles every 7 C from 25 C)
    const darkMul = Math.pow(2, (tempC - 25) / 7);
    const darkRate = 1.5 * darkMul;

    const rng = P.mulberry32(2026);
    const nPix = 2000;
    const prnuMap = Array.from({ length: nPix }, () => 1 + prnu * P.randn(rng));
    const levels = [];
    for (let i = 0; i < 22; i++) levels.push(Math.pow(10, 0.7 + (i / 21) * (Math.log10(fwc * 1.2) - 0.7)));

    const mus = [], sigDiff = [], sigSingle = [];
    for (const muE of levels) {
      let sumA = 0, sumB = 0, sumSqA = 0, sumDiff = 0, sumDiffSq = 0;
      for (let i = 0; i < nPix; i++) {
        const lam = muE * prnuMap[i];
        const ea = Math.min(fwc, P.poissonApprox(lam, rng));
        const eb = Math.min(fwc, P.poissonApprox(lam, rng));
        const a = kTrue * (ea + rnTrue * P.randn(rng));
        const b = kTrue * (eb + rnTrue * P.randn(rng));
        sumA += a; sumB += b; sumSqA += a * a;
        const d = a - b; sumDiff += d; sumDiffSq += d * d;
      }
      const m = (0.5 * (sumA + sumB)) / nPix;
      const mA = sumA / nPix;
      const vSingle = Math.max(1e-6, sumSqA / nPix - mA * mA);
      const vDiff = Math.max(1e-6, 0.5 * (sumDiffSq / nPix - (sumDiff / nPix) ** 2));
      mus.push(Math.max(1, m)); sigSingle.push(Math.sqrt(vSingle)); sigDiff.push(Math.sqrt(vDiff));
    }

    let peakIdx = 0;
    for (let i = 1; i < sigDiff.length; i++) if (sigDiff[i] > sigDiff[peakIdx]) peakIdx = i;
    const satDn = mus[peakIdx];
    let sx = 0, sy = 0, sxx = 0, sxy = 0, cnt = 0;
    for (let i = 0; i <= peakIdx; i++) {
      if (mus[i] >= 0.05 * satDn && mus[i] <= 0.7 * satDn) {
        const x = mus[i], y = sigDiff[i] ** 2;
        sx += x; sy += y; sxx += x * x; sxy += x * y; cnt++;
      }
    }
    const kRec = cnt >= 2 ? (cnt * sxy - sx * sy) / Math.max(1e-9, cnt * sxx - sx * sx) : kTrue;
    const rnERec = sigDiff[0] / Math.max(kRec, 1e-6);
    const satERec = satDn / Math.max(kRec, 1e-6);
    const effDR = dcgMode === "idcg" ? 20 * Math.log10((fwc * 4) / Math.max(0.5, rnERec * 0.4)) : 20 * Math.log10(Math.max(1, satERec / Math.max(0.1, rnERec)));

    const noteTxt = {
      ppd_cds: `<b>1. 4T PPD 与 True CDS</b>：点击下方步骤按钮查看第 ${cdsStep} 步，看微秒级两次采样如何把每次复位留下的 ~28 e⁻ 随机 kTC 噪声减到零！`,
      shutter: `<b>2. 卷帘快门 100 Hz 闪烁条带</b>：当前曝光 ${flkExpMs.toFixed(1)} ms（提示：调到 10.0 ms 或 20.0 ms 整周期，条带立刻物理消失！）。`,
      dcg: `<b>3. DCG / LOFIC 单帧宽动态</b>：当前模式 ${dcgMode.toUpperCase()}（HCG 暗光压低读出噪声，LCG/LOFIC 并联大电容防止高光溢出），估算系统 DR ≈ <b>${effDR.toFixed(1)} dB</b>。`,
      ptc: `<b>4. EMVA 1288 PTC 与温度漂移</b>：双帧差分消除了 ${(prnu * 100).toFixed(1)}% PRNU（红虚线斜率 1 污染），反演 K=${kRec.toFixed(3)}；芯片结温 ${tempC}°C 下暗电流倍率约 <b>${darkMul.toFixed(1)}×</b>（${darkRate.toFixed(1)} e⁻/s）。`
    };
    document.getElementById("l4ConceptNote").innerHTML = noteTxt[lab4Concept] || noteTxt.ptc;
    document.getElementById("l4Kpi").innerHTML = `
      <div class="kpi">反演系统增益 K: <b>${kRec.toFixed(3)}</b> (真值 ${kTrue.toFixed(2)})</div>
      <div class="kpi">反演读出噪声 σ_r: <b>${rnERec.toFixed(2)} e⁻</b></div>
      <div class="kpi">可用饱和容量: <b>${satERec.toFixed(0)} e⁻</b></div>
      <div class="kpi">温漂暗电流 (${tempC}°C): <b>${darkRate.toFixed(1)} e⁻/s (${darkMul.toFixed(1)}×)</b></div>
      <div class="kpi">动态范围 DR: <b>${effDR.toFixed(1)} dB</b></div>`;

    // 4T PPD Stepper SVG
    const cdsSvg = document.getElementById("l4CdsSvg");
    const stepTitles = [
      "",
      "① 积分期：PPD 势阱装满 N_e=800 e⁻，TG 闸门紧闭",
      "② 复位 FD 并采样基准 V_rst：随机留下 +26 e⁻ kTC 偏置",
      "③ 打开 TG：800 e⁻ 全部倒入 FD，FD 合计 826 e⁻ 等效压降",
      "④ 采样 V_sig 并差分：V_sig(826) − V_rst(26) = 精确 800 e⁻！"
    ];
    const ppdFill = cdsStep <= 2 ? 42 : 0;
    const fdKtc = cdsStep >= 2 ? 12 : 0;
    const fdSig = cdsStep >= 3 ? 42 : 0;
    cdsSvg.innerHTML = `
      <rect x="12" y="10" width="380" height="170" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
      <text x="202" y="30" text-anchor="middle" font-size="11" font-weight="800" fill="#4338ca">${stepTitles[cdsStep]}</text>
      <rect x="46" y="48" width="110" height="90" rx="5" fill="#ecfdf5" stroke="#059669"/>
      <text x="101" y="152" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">PPD 势阱</text>
      ${ppdFill ? `<rect x="52" y="${134 - ppdFill}" width="98" height="${ppdFill}" fill="#3b82f6" opacity="0.8"/><text x="101" y="118" text-anchor="middle" font-size="10" font-weight="800" fill="#fff">800 e⁻</text>` : ""}
      <rect x="170" y="${cdsStep === 3 ? 116 : 78}" width="44" height="18" rx="4" fill="#f59e0b"/>
      <text x="192" y="${cdsStep === 3 ? 128 : 90}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#fff">${cdsStep === 3 ? "TG 开" : "TG 关"}</text>
      <rect x="228" y="48" width="128" height="90" rx="5" fill="#eef2ff" stroke="#4f46e5"/>
      <text x="292" y="152" text-anchor="middle" font-size="10.5" font-weight="700" fill="#4338ca">FD 浮置扩散节点</text>
      ${fdKtc ? `<rect x="234" y="${134 - fdKtc}" width="116" height="${fdKtc}" fill="#fb7185"/><text x="292" y="131" text-anchor="middle" font-size="9" font-weight="800" fill="#fff">随机 kTC (+26)</text>` : ""}
      ${fdSig ? `<rect x="234" y="${134 - fdKtc - fdSig}" width="116" height="${fdSig}" fill="#3b82f6" opacity="0.85"/><text x="292" y="106" text-anchor="middle" font-size="10" font-weight="800" fill="#fff">+800 e⁻ 光生电荷</text>` : ""}
      <text x="202" y="170" text-anchor="middle" font-size="10" font-weight="700" fill="${cdsStep === 4 ? "#059669" : "#475569"}">${cdsStep === 4 ? "✓ True CDS 差分输出：26 e⁻ kTC 噪声被完美减除！" : "依次点击下方 1→2→3→4 体验消噪瞬间"}</text>`;

    // Rolling Shutter Flicker Canvas
    const fc = document.getElementById("l4FlickerCanvas"), fctx = fc.getContext("2d");
    const fImg = fctx.createImageData(200, 140);
    const tRow = 71.4e-6, tExp = flkExpMs * 1e-3, omega = 2 * Math.PI * 100;
    for (let y = 0; y < 140; y++) {
      const ts = y * tRow;
      const avg = 1 + 0.55 * ((Math.cos(omega * ts) - Math.cos(omega * (ts + tExp))) / (omega * tExp));
      const u = P.clamp(Math.round(avg * 170), 0, 255);
      for (let x = 0; x < 200; x++) {
        const idx = (y * 200 + x) * 4;
        fImg.data[idx] = u; fImg.data[idx + 1] = u; fImg.data[idx + 2] = Math.min(255, u + 12); fImg.data[idx + 3] = 255;
      }
    }
    fctx.putImageData(fImg, 0, 0);

    // EMVA 1288 PTC SVG
    const svg = document.getElementById("l4PtcSvg");
    const px0 = 60, py0 = 18, pw = 660, ph = 215, lxMin = 0, lxMax = 4.0, lyMin = -0.5, lyMax = 2.6;
    const mapX = (lx) => px0 + ((lx - lxMin) / (lxMax - lxMin)) * pw;
    const mapY = (ly) => py0 + ph - ((ly - lyMin) / (lyMax - lyMin)) * ph;
    const ptsD = mus.map((m, i) => `${mapX(Math.log10(m)).toFixed(1)},${mapY(Math.log10(sigDiff[i])).toFixed(1)}`);
    const ptsS = mus.map((m, i) => `${mapX(Math.log10(m)).toFixed(1)},${mapY(Math.log10(sigSingle[i])).toFixed(1)}`);
    svg.innerHTML = `
      <rect x="${px0}" y="${py0}" width="${pw}" height="${ph}" fill="#f8fafc" stroke="#94a3b8"/>
      <polyline fill="none" stroke="#ef4444" stroke-width="2" stroke-dasharray="5 4" points="${ptsS.join(" ")}"/>
      <polyline fill="none" stroke="#0891b2" stroke-width="2.6" points="${ptsD.join(" ")}"/>
      ${mus.map((m, i) => `<circle cx="${mapX(Math.log10(m)).toFixed(1)}" cy="${mapY(Math.log10(sigDiff[i])).toFixed(1)}" r="3.2" fill="#0f172a"/>`).join("")}
      <text x="${px0 + pw / 2}" y="${py0 + ph + 26}" text-anchor="middle" font-size="11.5" fill="#1e293b">log₁₀(净均值 μ_DN) ｜ 青实线=双帧差分(斜率1/2) ｜ 红虚线=单帧(被 PRNU 污染为斜率 1)</text>`;
  }

  /* ==================== LAB 05 (Noise, Exposure vs Gain, Pixel sinc & Nyquist Aliasing, CNR) ==================== */
  let lab5Concept = "exp_gain";
  function setLab5Concept(k) {
    lab5Concept = k;
    document.querySelectorAll("#lab5 .concept-pill").forEach((b) => b.classList.toggle("active", b.dataset.concept === k));
    runLab5();
  }

  function runLab5() {
    const mu = Number(document.getElementById("l5Mu").value);
    const mul = Number(document.getElementById("l5Mul").value);
    const rn = Number(document.getElementById("l5Rn").value);
    const freqRatio = Number(document.getElementById("l5FreqRatio").value);
    const useOlpf = document.getElementById("l5Olpf").checked;
    const objContrast = Number(document.getElementById("l5Contrast").value) / 100;

    document.getElementById("l5MuVal").textContent = `${mu} e⁻`;
    document.getElementById("l5MulVal").textContent = `${mul.toFixed(1)}×`;
    document.getElementById("l5RnVal").textContent = `${rn.toFixed(1)} e⁻`;
    document.getElementById("l5FreqRatioVal").textContent = `${freqRatio.toFixed(2)}× Nyq`;
    document.getElementById("l5ContrastVal").textContent = `${(objContrast * 100).toFixed(0)}%`;

    const snrShort = mu / Math.sqrt(mu + rn * rn);
    const muLong = mu * mul;
    const snrLong = muLong / Math.sqrt(muLong + rn * rn);

    // Pre-sampling modulation at freqRatio * Nyq (where nu_nyq = 0.5 cycles/px)
    const nuNorm = freqRatio * 0.5; // cycles per pixel
    const mPix = Math.abs(P.sinc(nuNorm)); // at Nyq (0.5), sinc(0.5) = 2/pi = 0.637!
    const mOlpf = useOlpf ? Math.abs(Math.cos(Math.PI * nuNorm)) : 1.0;
    const mTot = mPix * mOlpf * 0.72; // assuming lens MTF 0.72
    const ampDetail = muLong * objContrast * mTot;
    const totNoise = Math.sqrt(muLong + rn * rn);
    const modToNoise = ampDetail / totNoise;
    const aliasFreq = freqRatio > 1.0 ? Math.abs(2.0 - freqRatio) : freqRatio;

    const noteTxt = {
      exp_gain: `<b>1. 数字增益 vs 延长曝光</b>：左半短曝 ${mu} e⁻ 经 ${mul}× 数字增益后，SNR 仍仅 <b>${snrShort.toFixed(1)}</b>；右半真延长曝光 (${muLong.toFixed(0)} e⁻) 将 SNR 提至 <b>${snrLong.toFixed(1)}</b>！`,
      sampling_nyq: `<b>2. 像元 sinc 积分与 Nyquist 混叠</b>：当前条纹频率为 <b>${freqRatio.toFixed(2)}× Nyquist</b>（像元 sinc 衰减=${mPix.toFixed(2)}）。${freqRatio > 1.0 ? `<span style="color:#dc2626;">⚠ 超越 Nyquist！离散采样点连出假的低频摩尔纹（等效 ${aliasFreq.toFixed(2)}× Nyq）！</span>` : "仍在 Nyquist 界内，可忠实还原频率。"}`,
      cnr_task: `<b>3. 弱纹理能否被可靠看见？（A12.6）</b>：原 ${(objContrast * 100).toFixed(0)}% 对比度经光学与像元积分降至 ${(objContrast * mTot * 100).toFixed(1)}%，调制幅度 <b>${ampDetail.toFixed(1)} e⁻</b> vs 总噪声 ${totNoise.toFixed(1)} e⁻（调制/噪声比 = <b>${modToNoise.toFixed(2)}</b>）。`
    };
    document.getElementById("l5ConceptNote").innerHTML = noteTxt[lab5Concept] || noteTxt.exp_gain;
    document.getElementById("l5Kpi").innerHTML = `
      <div class="kpi">短曝+增益 SNR: <b>${snrShort.toFixed(1)}</b> ｜ 真延曝 SNR: <b>${snrLong.toFixed(1)}</b></div>
      <div class="kpi">像元 sinc 衰减: <b>${mPix.toFixed(3)}</b> ${Math.abs(freqRatio - 1) < 0.05 ? "(Nyq 处 ≈ 2/π)" : ""}</div>
      <div class="kpi">调制幅度 / 噪声: <b>${ampDetail.toFixed(1)} / ${totNoise.toFixed(1)} e⁻ (${modToNoise.toFixed(2)}×)</b></div>`;

    // Noise Comparison Canvas
    const c1 = document.getElementById("l5NoiseCanvas"), ctx1 = c1.getContext("2d");
    const img1 = ctx1.createImageData(220, 150);
    const rng = P.mulberry32(42);
    const dispScale = 155 / Math.max(muLong * 1.25, 1);
    for (let y = 0; y < 150; y++) {
      for (let x = 0; x < 220; x++) {
        const idx = (y * 220 + x) * 4;
        if (Math.abs(x - 110) < 1) {
          img1.data[idx] = 99; img1.data[idx + 1] = 102; img1.data[idx + 2] = 241; img1.data[idx + 3] = 255; continue;
        }
        const mod = 1 + objContrast * mTot * Math.sin(0.28 * x);
        const e = x < 110
          ? (P.poissonApprox(mu * mod, rng) + rn * P.randn(rng)) * mul
          : P.poissonApprox(muLong * mod, rng) + rn * P.randn(rng);
        const u = P.clamp(Math.round(e * dispScale), 0, 255);
        img1.data[idx] = u; img1.data[idx + 1] = u; img1.data[idx + 2] = u; img1.data[idx + 3] = 255;
      }
    }
    ctx1.putImageData(img1, 0, 0);

    // Nyquist Aliasing Wheel-Reversal SVG
    const aSvg = document.getElementById("l5AliasSvg");
    const W = 480, H = 175, ox = 25, ow = 430, midY = 90;
    const nCyc = freqRatio * 6; // 12 pixels across plot -> Nyquist is 6 cycles!
    const contPts = [];
    for (let i = 0; i <= 240; i++) {
      const t = i / 240;
      const val = Math.cos(2 * Math.PI * nCyc * t) * (useOlpf ? Math.max(0.05, Math.abs(Math.cos(Math.PI * nuNorm))) : 1.0);
      contPts.push(`${(ox + t * ow).toFixed(1)},${(midY - val * 45).toFixed(1)}`);
    }
    const sampPts = [];
    const sampDots = [];
    for (let px = 0; px <= 12; px++) {
      const t = px / 12;
      const val = mPix * (useOlpf ? Math.abs(Math.cos(Math.PI * nuNorm)) : 1.0) * Math.cos(2 * Math.PI * nCyc * t);
      const sx = ox + t * ow, sy = midY - val * 45;
      sampPts.push(`${sx.toFixed(1)},${sy.toFixed(1)}`);
      sampDots.push(`<circle cx="${sx.toFixed(1)}" cy="${sy.toFixed(1)}" r="4.5" fill="#4f46e5" stroke="#fff" stroke-width="1.2"/>`);
    }
    aSvg.innerHTML = `
      <rect x="${ox}" y="18" width="${ow}" height="135" fill="#f8fafc" stroke="#cbd5e1"/>
      <polyline fill="none" stroke="#94a3b8" stroke-width="1.4" points="${contPts.join(" ")}"/>
      <polyline fill="none" stroke="${freqRatio > 1 ? "#e11d48" : "#059669"}" stroke-width="2.4" stroke-dasharray="${freqRatio > 1 ? "5 3" : ""}" points="${sampPts.join(" ")}"/>
      ${sampDots.join("")}
      <text x="240" y="168" text-anchor="middle" font-size="11" font-weight="700" fill="${freqRatio > 1 ? "#e11d48" : "#059669"}">${freqRatio > 1 ? "混叠报警：蓝点采样出低频假红线（超 Nyquist 折叠）！" : "正常采样：采样波与原信号周期一致"}</text>`;
  }

  /* ==================== LAB 06 (RAW Decode Traps, MIPI, BLC/PWL, DPC) ==================== */
  let lab6Concept = "decode_trap";
  function setLab6Concept(k) {
    lab6Concept = k;
    document.querySelectorAll("#lab6 .concept-pill").forEach((b) => b.classList.toggle("active", b.dataset.concept === k));
    runLab6();
  }

  function runLab6() {
    const trap = document.getElementById("l6Trap").value;
    const sig = Number(document.getElementById("l6Sig").value);
    const rn = Number(document.getElementById("l6Rn").value);
    const ratio = Number(document.getElementById("l6Pwl").value);
    const dpcMode = document.getElementById("l6DpcMode").value;
    const p0 = P.clamp(Number(document.getElementById("l6P0").value) || 0, 0, 1023);
    const p1 = P.clamp(Number(document.getElementById("l6P1").value) || 0, 0, 1023);
    const p2 = P.clamp(Number(document.getElementById("l6P2").value) || 0, 0, 1023);
    const p3 = P.clamp(Number(document.getElementById("l6P3").value) || 0, 0, 1023);

    document.getElementById("l6SigVal").textContent = `${sig.toFixed(1)} e⁻`;
    document.getElementById("l6RnVal").textContent = `${rn.toFixed(1)} DN`;
    document.getElementById("l6PwlVal").textContent = `1/${ratio}×`;

    // Render Raw Decode Accident Canvas (140x140)
    const dc = document.getElementById("l6DecodeCanvas"), dctx = dc.getContext("2d");
    const dImg = dctx.createImageData(140, 140);
    for (let y = 0; y < 140; y++) {
      for (let x = 0; x < 140; x++) {
        // Original clean vertical bar + circle pattern in 10-bit [0..1023]
        const sx = trap === "stride" ? (x + y * 5) % 140 : x;
        const dist = Math.hypot(sx - 70, y - 70);
        let v10 = dist < 35 ? 850 : (sx > 18 && sx < 32 ? 920 : 240);
        let disp;
        if (trap === "ok") disp = v10 >> 2;
        else if (trap === "msb_wrong") disp = (v10 >> 6) << 0; // mis-right-shifted by 6!
        else if (trap === "endian") {
          const lo = v10 & 0xff, hi = (v10 >> 8) & 0xff;
          const swapped = (lo << 8) | hi;
          disp = Math.min(255, swapped >> 6);
        } else {
          disp = v10 >> 2;
        }
        const idx = (y * 140 + x) * 4;
        dImg.data[idx] = disp; dImg.data[idx + 1] = disp; dImg.data[idx + 2] = disp; dImg.data[idx + 3] = 255;
      }
    }
    dctx.putImageData(dImg, 0, 0);

    // MIPI RAW10 Bytes
    const b0 = p0 >> 2, b1 = p1 >> 2, b2 = p2 >> 2, b3 = p3 >> 2;
    const b4 = (p0 & 3) | ((p1 & 3) << 2) | ((p2 & 3) << 4) | ((p3 & 3) << 6);
    const hex = (v) => "0x" + v.toString(16).toUpperCase().padStart(2, "0");
    document.getElementById("l6MipiOut").innerHTML = [
      ["Byte0 P0[9:2]", b0], ["Byte1 P1[9:2]", b1], ["Byte2 P2[9:2]", b2], ["Byte3 P3[9:2]", b3], ["Byte4 4×LSB", b4]
    ].map(([t, v]) => `<div class="kpi"><b>${t}</b>: ${hex(v)} (${v.toString(2).padStart(8, "0")})</div>`).join("");

    // BLC Zero-clipping histogram
    const rng = P.mulberry32(99);
    const N = 8000, bins = 41;
    const hSigned = new Array(bins).fill(0), hClip = new Array(bins).fill(0);
    let sumS = 0, sumC = 0;
    for (let i = 0; i < N; i++) {
      const val = Math.round(sig + rn * P.randn(rng));
      const valClip = Math.max(0, val);
      sumS += val; sumC += valClip;
      hSigned[P.clamp(val + 20, 0, bins - 1)]++;
      hClip[P.clamp(valClip + 20, 0, bins - 1)]++;
    }
    const meanS = sumS / N, meanC = sumC / N;

    const noteTxt = {
      decode_trap: `<b>1. 二进制容器与 Stride 事故</b>：当前模式「${trap}」。${trap === "ok" ? "解码完美对齐。" : (trap === "msb_wrong" ? "错当左对齐再右移 6 位 → 亮度瞬间暴跌 64× 漆黑一片！" : (trap === "endian" ? "高低字节序颠倒 → 亮阶边缘出现剧烈锯齿爆噪！" : "Stride 漏跳过行尾填充 → 竖直线条逐行斜向错裂！"))}`,
      mipi: `<b>2. MIPI CSI-2 RAW10 位流</b>：4 像素 [${p0},${p1},${p2},${p3}] 紧凑打包成 5 Bytes [${hex(b0)}, ${hex(b1)}, ${hex(b2)}, ${hex(b3)}, ${hex(b4)}]，节省 37.5% 带宽！`,
      blc_pwl: `<b>3. BLC 禁早零截断 &amp; PWL</b>：截断均值 <b>+${meanC.toFixed(2)} DN</b>（偏高 ${(meanC - meanS).toFixed(2)} DN）会毁掉极暗白平衡；高光 PWL 解压噪声方差按 <b>${ratio * ratio}×</b> 跳变！`,
      dpc: `<b>4. 坏点 DPC 邻域</b>：${dpcMode === "same" ? "✓ 采用同色 2 步长邻域，1px 锐边完整无损！" : "✗ 误用紧邻 3×3 异色像素中值，真实高反差边缘被当坏点糊掉！"}`
    };
    document.getElementById("l6ConceptNote").innerHTML = noteTxt[lab6Concept] || noteTxt.decode_trap;
    document.getElementById("l6Kpi").innerHTML = `
      <div class="kpi">有符号 BLC 均值: <b>${meanS.toFixed(2)} DN</b></div>
      <div class="kpi">Zero-Clipping 假均值: <b style="color:#ef4444;">+${meanC.toFixed(2)} DN</b></div>
      <div class="kpi">高光 PWL 方差放大: <b>${ratio * ratio}×</b></div>`;

    const hSvg = document.getElementById("l6HistSvg");
    const maxH = Math.max(...hSigned, ...hClip, 1), bw = 340 / bins;
    let bars = "";
    for (let b = 0; b < bins; b++) {
      const x = 35 + b * bw, hs = (hSigned[b] / maxH) * 140, hc = (hClip[b] / maxH) * 140;
      bars += `<rect x="${x.toFixed(1)}" y="${(162 - hs).toFixed(1)}" width="${(bw * 0.8).toFixed(1)}" height="${hs.toFixed(1)}" fill="#3b82f6" opacity="0.55"/>`;
      bars += `<rect x="${(x + bw * 0.2).toFixed(1)}" y="${(162 - hc).toFixed(1)}" width="${(bw * 0.6).toFixed(1)}" height="${hc.toFixed(1)}" fill="#ef4444" opacity="0.6"/>`;
    }
    const xZero = 35 + 20 * bw;
    hSvg.innerHTML = `<rect x="35" y="16" width="340" height="146" fill="#f8fafc" stroke="#94a3b8"/>
      <line x1="${xZero.toFixed(1)}" y1="16" x2="${xZero.toFixed(1)}" y2="162" stroke="#0f172a" stroke-dasharray="4 3"/>
      ${bars}<text x="${xZero.toFixed(1)}" y="180" text-anchor="middle" font-size="10.5" fill="#0f172a">0 DN (蓝=保留负尾无偏 ｜ 红=截断堆零尖峰)</text>`;

    const pSvg = document.getElementById("l6PwlSvg");
    const k1 = 1024, y1 = 1024, k2 = 16384, y2 = 1024 + (k2 - k1) / 4, kMax = k2 + (4095 - y2) * ratio;
    const pts = [[0, 0], [k1, y1], [k2, y2], [kMax, 4095]].map(([lx, cy]) => `${(40 + (lx / kMax) * 330).toFixed(1)},${(162 - (cy / 4095) * 140).toFixed(1)}`);
    pSvg.innerHTML = `<rect x="40" y="16" width="330" height="146" fill="#f8fafc" stroke="#94a3b8"/>
      <polyline fill="none" stroke="#8b5cf6" stroke-width="2.8" points="${pts.join(" ")}"/>
      <text x="205" y="180" text-anchor="middle" font-size="10.5" fill="#1e293b">20-bit 线性 → 12-bit PWL (DPC模式: ${dpcMode === "same" ? "同色保边" : "异色误糊"})</text>`;
  }

  /* ==================== LAB 07 (Bayer Phase Trap, 2D FFT, Quad/RYYB Noise, DoFP Polarization) ==================== */
  let lab7Concept = "fft_moire";
  function setLab7Concept(k) {
    lab7Concept = k;
    document.querySelectorAll("#lab7 .concept-pill").forEach((b) => b.classList.toggle("active", b.dataset.concept === k));
    runLab7();
  }

  function runLab7() {
    const mode = document.getElementById("l7Mode").value;
    const cfaSel = document.getElementById("l7CfaShift").value;
    const cfaType = document.getElementById("l7CfaType").value;
    const angDeg = Number(document.getElementById("l7Ang").value);
    const aopDeg = Number(document.getElementById("l7Aop").value);
    document.getElementById("l7AngVal").textContent = `${angDeg}°`;
    document.getElementById("l7AopVal").textContent = `${aopDeg}°`;

    const S = 192;
    const gtR = new Float32Array(S * S), gtG = new Float32Array(S * S), gtB = new Float32Array(S * S);
    const scale = S * 0.25;
    const evalZP = (xx, yy) => 0.5 + 0.45 * Math.cos(Math.PI * scale * (xx * xx + yy * yy));
    for (let y = 0; y < S; y++) {
      const ny = (y / (S - 1)) * 2 - 1;
      for (let x = 0; x < S; x++) {
        const nx = (x / (S - 1)) * 2 - 1;
        let lum;
        if (mode === "olpf_bayer") {
          const d = 1 / (S - 1);
          lum = 0.25 * (evalZP(nx - d, ny - d) + evalZP(nx + d, ny - d) + evalZP(nx - d, ny + d) + evalZP(nx + d, ny + d));
        } else {
          lum = evalZP(nx, ny);
        }
        const idx = y * S + x;
        gtR[idx] = lum; gtG[idx] = lum * 0.92; gtB[idx] = lum * 0.80;
      }
    }

    const mosaic = new Float32Array(S * S);
    for (let y = 0; y < S; y++) {
      for (let x = 0; x < S; x++) {
        const idx = y * S + x, rp = y & 1, cp = x & 1;
        mosaic[idx] = rp === 0 && cp === 0 ? gtR[idx] : (rp === 1 && cp === 1 ? gtB[idx] : gtG[idx]);
      }
    }

    const zc = document.getElementById("l7ZoneCanvas"), zctx = zc.getContext("2d");
    const zImg = zctx.createImageData(S, S);
    const phaseOff = cfaSel === "x1" ? [1, 0] : (cfaSel === "y1" ? [0, 1] : (cfaSel === "xy1" ? [1, 1] : [0, 0]));
    for (let y = 0; y < S; y++) {
      for (let x = 0; x < S; x++) {
        const idx = y * S + x, p = idx * 4;
        let r, g, b;
        if (mode === "gt") { r = gtR[idx]; g = gtG[idx]; b = gtB[idx]; }
        else if (mode === "mosaic") { r = g = b = mosaic[idx]; }
        else {
          const x0 = Math.max(0, x - 1), x1 = Math.min(S - 1, x + 1);
          const y0 = Math.max(0, y - 1), y1 = Math.min(S - 1, y + 1);
          const rp = (y + phaseOff[1]) & 1, cp = (x + phaseOff[0]) & 1;
          if (rp === 0 && cp === 0) {
            r = mosaic[idx];
            g = 0.25 * (mosaic[y * S + x0] + mosaic[y * S + x1] + mosaic[y0 * S + x] + mosaic[y1 * S + x]);
            b = 0.25 * (mosaic[y0 * S + x0] + mosaic[y0 * S + x1] + mosaic[y1 * S + x0] + mosaic[y1 * S + x1]);
          } else if (rp === 1 && cp === 1) {
            b = mosaic[idx];
            g = 0.25 * (mosaic[y * S + x0] + mosaic[y * S + x1] + mosaic[y0 * S + x] + mosaic[y1 * S + x]);
            r = 0.25 * (mosaic[y0 * S + x0] + mosaic[y0 * S + x1] + mosaic[y1 * S + x0] + mosaic[y1 * S + x1]);
          } else if (rp === 0 && cp === 1) {
            g = mosaic[idx]; r = 0.5 * (mosaic[y * S + x0] + mosaic[y * S + x1]); b = 0.5 * (mosaic[y0 * S + x] + mosaic[y1 * S + x]);
          } else {
            g = mosaic[idx]; b = 0.5 * (mosaic[y * S + x0] + mosaic[y * S + x1]); r = 0.5 * (mosaic[y0 * S + x] + mosaic[y1 * S + x]);
          }
        }
        zImg.data[p] = P.clamp(Math.round(r * 255), 0, 255);
        zImg.data[p + 1] = P.clamp(Math.round(g * 255), 0, 255);
        zImg.data[p + 2] = P.clamp(Math.round(b * 255), 0, 255);
        zImg.data[p + 3] = 255;
      }
    }
    zctx.putImageData(zImg, 0, 0);

    // 64x64 2D FFT
    const F = 64, off = (S - F) >> 1;
    const reG = Array.from({ length: F }, () => new Float64Array(F));
    const imG = Array.from({ length: F }, () => new Float64Array(F));
    let meanM = 0;
    for (let y = 0; y < F; y++) for (let x = 0; x < F; x++) meanM += mosaic[(y + off) * S + (x + off)];
    meanM /= F * F;
    for (let y = 0; y < F; y++) {
      const wy = 0.5 * (1 - Math.cos((2 * Math.PI * y) / (F - 1)));
      for (let x = 0; x < F; x++) {
        const wx = 0.5 * (1 - Math.cos((2 * Math.PI * x) / (F - 1)));
        reG[y][x] = (mosaic[(y + off) * S + (x + off)] - meanM) * wx * wy;
      }
      P.fft1D(reG[y], imG[y]);
    }
    for (let x = 0; x < F; x++) {
      const cr = new Float64Array(F), ci = new Float64Array(F);
      for (let y = 0; y < F; y++) { cr[y] = reG[y][x]; ci[y] = imG[y][x]; }
      P.fft1D(cr, ci);
      for (let y = 0; y < F; y++) { reG[y][x] = cr[y]; imG[y][x] = ci[y]; }
    }
    let maxMag = 1e-9;
    for (let y = 0; y < F; y++) for (let x = 0; x < F; x++) maxMag = Math.max(maxMag, Math.hypot(reG[y][x], imG[y][x]));
    const fc = document.getElementById("l7FftCanvas"), fctx = fc.getContext("2d");
    const fImg = fctx.createImageData(192, 192);
    for (let sy = 0; sy < 192; sy++) {
      const fy = (Math.floor(sy / 3) + F / 2) % F;
      for (let sx = 0; sx < 192; sx++) {
        const fx = (Math.floor(sx / 3) + F / 2) % F;
        const db = 20 * Math.log10(Math.hypot(reG[fy][fx], imG[fy][fx]) / maxMag + 1e-5);
        const v = P.clamp((db + 55) / 55, 0, 1);
        const p = (sy * 192 + sx) * 4;
        fImg.data[p] = Math.round(255 * Math.pow(v, 0.7));
        fImg.data[p + 1] = Math.round(255 * Math.pow(v, 1.8));
        fImg.data[p + 2] = Math.round(255 * Math.sin(v * Math.PI * 0.8));
        fImg.data[p + 3] = 255;
      }
    }
    fctx.putImageData(fImg, 0, 0);
    fctx.fillStyle = "#38bdf8"; fctx.font = "bold 11px sans-serif";
    fctx.fillText("L(0,0)", 82, 100);
    fctx.fillStyle = "#4ade80"; fctx.fillText("C1", 6, 14); fctx.fillText("C1", 172, 14);
    fctx.fillStyle = "#facc15"; fctx.fillText("C2", 88, 14); fctx.fillText("C2", 6, 100);

    // Polarization + RYYB preview canvas
    const fr = P.fresnel(angDeg, 1.0, 1.5);
    const pc = document.getElementById("l7PolCanvas"), pctx = pc.getContext("2d");
    const pImg = pctx.createImageData(192, 192);
    const rng = P.mulberry32(77);
    const noiseAmp = cfaType === "ryyb" ? 28 : (cfaType === "quad_bin" ? 8 : 14);
    for (let y = 0; y < 192; y++) {
      for (let x = 0; x < 192; x++) {
        const idx = (y * 192 + x) * 4;
        if (lab7Concept === "quad_ryyb") {
          const base = 75 + (x > 96 ? 40 : 0);
          const nr = noiseAmp * P.randn(rng), ng = noiseAmp * P.randn(rng), nb = noiseAmp * P.randn(rng);
          pImg.data[idx] = P.clamp(Math.round(base + nr), 0, 255);
          pImg.data[idx + 1] = P.clamp(Math.round(base + (cfaType === "ryyb" ? -ng * 1.4 : ng)), 0, 255);
          pImg.data[idx + 2] = P.clamp(Math.round(base + nb), 0, 255);
        } else {
          const dx = (x % 96) - 48, dy = y - 96, dist = Math.hypot(dx, dy);
          let val = 0.25, localDolp = 0.05;
          if (dist < 38) {
            const spec = Math.exp(-((dx + 14) ** 2 + (dy + 14) ** 2) / 180) * (0.4 + 0.6 * fr.rUnpol * 4);
            val = Math.min(1, 0.35 + spec);
            localDolp = Math.min(1, (spec * fr.dolp) / Math.max(0.2, val));
          }
          if (x < 96) {
            const u = Math.round(val * 255);
            pImg.data[idx] = u; pImg.data[idx + 1] = u; pImg.data[idx + 2] = u;
          } else {
            pImg.data[idx] = Math.round(255 * Math.pow(localDolp, 0.7));
            pImg.data[idx + 1] = Math.round(160 * Math.sin(localDolp * Math.PI));
            pImg.data[idx + 2] = Math.round(255 * (1 - localDolp * 0.8));
          }
        }
        pImg.data[idx + 3] = 255;
      }
    }
    pctx.putImageData(pImg, 0, 0);
    pctx.fillStyle = "#e2e8f0"; pctx.font = "bold 11px sans-serif";
    if (lab7Concept === "quad_ryyb") {
      pctx.fillText(`${cfaType.toUpperCase()} 暗光彩噪对比`, 18, 18);
    } else {
      pctx.fillText("S0 强度", 26, 18); pctx.fillText("DoLP 偏振度", 114, 18);
    }

    const shiftNames = { ok: "偶数对齐 (RGGB)", x1: "错移 1 列 (GRBG)", y1: "错移 1 行 (GBRG)", xy1: "斜移 (1,1) (BGGR)" };
    const cfaNames = { rggb: "标准 RGGB", quad_bin: "Quad Bayer 四合一 Binning", ryyb: "高感 RYYB" };
    const noteTxt = {
      cfa_phase: `<b>1. 奇偶裁剪与翻转陷阱</b>：当前偏移「${shiftNames[cfaSel] || cfaSel}」，错配后 R/G/B 相位立即互换导致辐射靶爆出假青绿或洋红偏色！`,
      fft_moire: `<b>2. 2D 傅里叶频谱混叠</b>：右图中心为亮度 L(0,0)，四角为 C₁(±π,±π)，边中点为 C₂(±π,0)。开启 OLPF 后高频能量被削弱、伪彩显著收敛！`,
      quad_ryyb: `<b>3. Quad Bayer 与 RYYB 代价</b>：当前切换「${cfaNames[cfaType] || cfaType}」。RYYB 虽多进 ~35% 光，但从 Y≈R+G 减去 R 还原纯绿 G 时，CCM 条件数飙升将暗部彩噪成倍放大！`,
      dofp: `<b>4. DoFP 偏振求解</b>：当前表面倾角 ${angDeg}°（56.3° Brewster 角 R_p=0），反射光 DoLP = <b>${fr.dolp.toFixed(3)}</b>，AoP = ${aopDeg}°。`
    };
    document.getElementById("l7ConceptNote").innerHTML = noteTxt[lab7Concept] || noteTxt.fft_moire;
    document.getElementById("l7Kpi").innerHTML = `
      <div class="kpi">Fresnel R_s / R_p: <b>${(fr.rs * 100).toFixed(1)}% / ${(fr.rp * 100).toFixed(2)}%</b></div>
      <div class="kpi">镜面偏振度 DoLP: <b>${fr.dolp.toFixed(3)}</b></div>
      <div class="kpi">CFA 相位状态: <b>${cfaSel === "ok" ? "RGGB 对齐" : "⚠ 错配跳变"}</b></div>`;
  }

  global.Lab4 = { setLab4Concept, setCdsStep, runLab4 };
  global.Lab5 = { setLab5Concept, runLab5 };
  global.Lab6 = { setLab6Concept, runLab6 };
  global.Lab7 = { setLab7Concept, runLab7 };
})(window);
