/* Stage 1 Virtual Labs — Part 1: Lab 00 (Optics/4-Models) & Lab 01 (Sources/Metamerism/Luther-Ives) & Lab 02 (Radiometry/BRDF/MTF) & Lab 03 (CRA/Silicon/Thermal-IR) */
(function (global) {
  "use strict";
  const P = global.P2P;

  /* ==================== LAB 00 ==================== */
  let currentModelTab = "geo";
  let currentOpticsConcept = "all";

  function setOpticsConcept(key) {
    currentOpticsConcept = key;
    document.querySelectorAll("#l0ConceptPills .concept-pill").forEach((b) => {
      b.classList.toggle("active", b.dataset.concept === key);
    });
    if (key === "dof_tele") {
      document.getElementById("l0Tele").checked = true;
    }
    runLab0Optics();
  }

  function applyOpticsDemo(p) {
    if (p.arch !== undefined) document.getElementById("l0Arch").value = p.arch;
    if (p.sensMode !== undefined) document.getElementById("l0SensMode").value = p.sensMode;
    if (p.f !== undefined) document.getElementById("l0F").value = p.f;
    if (p.u !== undefined) document.getElementById("l0U").value = p.u;
    if (p.fnum !== undefined) document.getElementById("l0N").value = p.fnum;
    if (p.bar !== undefined) document.getElementById("l0Bar").value = p.bar;
    if (p.isInf !== undefined) document.getElementById("l0Inf").checked = p.isInf;
    if (p.showInfRef !== undefined) document.getElementById("l0ShowInfRef").checked = p.showInfRef;
    if (p.showCanon !== undefined) document.getElementById("l0ShowCanon").checked = p.showCanon;
    if (p.isTele !== undefined) document.getElementById("l0Tele").checked = p.isTele;
    runLab0Optics();
  }

  function buildOpticsConceptNote(key, st) {
    const gapMm = st.isInf ? 0 : (st.isSubFocal ? Infinity : st.vConj - st.f);
    const btns = {
      all: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({arch:'multi',sensMode:'auto',f:40,u:125,bar:35,isInf:false,showInfRef:true,showCanon:true,isTele:false})">↺ 复位默认对照态</button>`,
      converge: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({isInf:true,sensMode:'focal',showInfRef:true,isTele:false})">▶ 切到 ∞ 平行光看聚于 F'</button><button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({isInf:false,u:125,showInfRef:true,isTele:false})">↺ 切回近距</button>`,
      efl: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({arch:'multi',f:25,showInfRef:true,isTele:false})">▶ 短焦 f=25mm</button><button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({arch:'multi',f:65,showInfRef:true,isTele:false})">▶ 长焦 f=65mm</button>`,
      principal: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({arch:'thin',u:125,isTele:false})">▶ 切薄透镜 (H = H')</button><button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({arch:'multi',u:125,bar:35,isTele:false})">▶ 切多片镜头 (H ≠ H')</button>`,
      focal_vs_img: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({isInf:false,u:90,sensMode:'focal',f:40,isTele:false})">📌 锁 Sensor 在 F'（近距必模糊）</button><button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({isInf:true,sensMode:'focal',isTele:false})">✨ 切 ∞（立刻清晰!）</button>`,
      moving_v: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({isInf:false,u:70,f:40,sensMode:'auto',showCanon:true,showInfRef:true,isTele:false})">▶ 拉近 u=70mm（像面猛退）</button><button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({isInf:false,u:300,f:40,sensMode:'auto',showCanon:true,showInfRef:true,isTele:false})">▶ 拉远 u=300mm（逼近 F'）</button>`,
      wd: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({arch:'multi',isInf:false,u:95,bar:55,isTele:false})">▶ 长前镜筒 (WD ≪ u)</button><button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({arch:'multi',isInf:false,u:70,bar:80,isTele:false})">⚠ 撞击前镜片 (WD &lt; 0)</button>`,
      fov_stop: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({fnum:1.4,sensMode:'focal',isInf:false,u:110,isTele:false})">▶ f/1.4 大光圈（离焦斑大）</button><button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({fnum:11,sensMode:'focal',isInf:false,u:110,isTele:false})">▶ f/11 小光圈（FOV 不变）</button>`,
      dof_tele: `<button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({isTele:true,isInf:false,u:115,f:40,fnum:5.6})">▶ 物方远心模式（主光线平行光轴）</button><button type="button" class="btn btn-xs" onclick="Lab0.applyOpticsDemo({isTele:false,isInf:false,u:115,f:40,fnum:16})">▶ 缩到 f/16 看衍射压倒景深</button>`
    };
    const dofTxt = st.dof.valid
      ? (Number.isFinite(st.dof.dof) ? `当前 CoC=10μm 下景深区间 <b>${st.dof.near.toFixed(1)}–${st.dof.far.toFixed(1)} mm</b>（总宽 ${st.dof.dof.toFixed(1)} mm）` : `已超超焦距，远景深延伸至 <b>∞</b>`)
      : "u ≤ f 无实像";
    const text = {
      all: `<b>全景导览</b>：青线=∞参考光（必聚红色 F'），绿线=共轭像面 v（随 u 滑动），紫线=FOV 主光线。${btns.all}`,
      converge: `<b>1. 正焦距与 ∞ 平行光</b>：无穷远物体射入近似平行光，无论光圈大小，必会聚于像方焦平面 <b>F'</b>。${btns.converge}`,
      efl: `<b>2. 有效焦距 f = ${st.f} mm</b>：严格定义为<b>像方主平面 H'</b> 到 <b>F'</b> 的距离，不等于镜筒外形长度。${btns.efl}`,
      principal: `<b>3. 主平面 H / H'</b>：薄透镜 H=H' 合一；多片镜头等效为镜筒内一对分离的虚拟折光平面 H 与 H'。${btns.principal}`,
      focal_vs_img: `<b>4. F' vs 像面 v</b>：${st.isInf ? "<b>当前 u→∞：v 与 F' 完美重合！</b>" : (st.isSubFocal ? "<b>当前 u≤f：无法成实像！</b>" : `有限物距 u=${st.uRaw}mm 时，实像面 v=${st.vConj.toFixed(1)}mm 比 F' 后退了 <b>+${gapMm.toFixed(1)}mm</b>，传感器锁在 F' 必离焦。`)}${btns.focal_vs_img}`,
      moving_v: `<b>5. 改 u 为何动 v</b>：过 F' 线斜率固定，物近时过中心线向下变陡，“追赶斜率变近”，交点被拖向右侧！${btns.moving_v}`,
      wd: `<b>6. 物距 u vs 工作距离 WD</b>：公式 u=${st.isInf ? "∞" : st.uRaw + "mm"} 量到镜内 H，选型 WD=${st.isInf ? "∞" : st.wd.toFixed(1) + "mm"} 量到前镜面。${btns.wd}`,
      fov_stop: `<b>7. FOV 与光阑职责分离</b>：缩光圈裁窄橙色边缘光锥（降通光、缩离焦），<b>紫色 FOV 主光线视角纹丝不变！</b>${btns.fov_stop}`,
      dof_tele: `<b>8. 景深 DoF/CoC 与远心镜头</b>：${dofTxt}；当 Airy 斑 (${st.airyUm.toFixed(1)}μm) 超过容许弥散圆 10μm 时收光圈反而全屏糊。开启「物方远心」把光阑置入 F'，物方主光线严格平行光轴，彻底消除零件高度误差导致的“近大远小”！${btns.dof_tele}`
    };
    return text[key] || text.all;
  }

  function renderOpticsPowerBar(st) {
    const box = document.getElementById("l0PowerBar");
    const phiF = 1000 / st.f;
    const phiU = st.isInf ? 0 : 1000 / st.uRaw;
    const phiV = phiF - phiU;
    const pctU = Math.min(100, Math.max(0, (phiU / phiF) * 100));
    const pctV = Math.max(0, 100 - pctU);
    const status = st.isInf
      ? "u→∞：未消耗拉平发散光力 (1/u=0)，<b>100% 焦距光力</b>全部用于汇聚 → <b>v = f</b> 落回 F'！"
      : (phiV <= 0
          ? `<span style="color:#dc2626;">⚠ 物光发散度 1/u=${phiU.toFixed(1)}D ≥ 镜头总光力 ${phiF.toFixed(1)}D：无法成实像！</span>`
          : "物距 u 越近 → 抵消物光发散 1/u 耗费越多 → 剩余收敛光力 1/v 越少 → <b>像面 v 不得不后退！</b>");
    box.innerHTML = `
      <div class="power-head">
        <span>⚡ 透镜屈光力分配账本：总光力 1/f = ${phiF.toFixed(1)} D = 抵消发散 1/u (${phiU.toFixed(1)} D) + 剩余收敛 1/v (${Math.max(0, phiV).toFixed(1)} D)</span>
        <span style="color:${phiV <= 0 ? "#dc2626" : "#059669"};">${st.isSubFocal ? "无实像" : `v = ${st.vConj.toFixed(1)} mm`}</span>
      </div>
      <div class="power-track">
        <div class="power-seg-u" style="width:${pctU.toFixed(1)}%;">${pctU >= 16 ? `抵消发散 ${pctU.toFixed(0)}%` : ""}</div>
        <div class="power-seg-v" style="width:${pctV.toFixed(1)}%;">${pctV >= 18 ? `收敛成实像 ${pctV.toFixed(0)}% → v=${st.vConj.toFixed(1)}mm` : ""}</div>
      </div>
      <div style="font-size:11.5px;color:var(--text-muted);margin-top:5px;">${status}</div>`;
  }

  function runLab0Optics() {
    const arch = document.getElementById("l0Arch").value;
    const sensMode = document.getElementById("l0SensMode").value;
    const f = Number(document.getElementById("l0F").value);
    const uRaw = Number(document.getElementById("l0U").value);
    const isInf = document.getElementById("l0Inf").checked;
    const showInfRef = document.getElementById("l0ShowInfRef").checked;
    const showCanon = document.getElementById("l0ShowCanon").checked;
    const isTele = document.getElementById("l0Tele").checked;
    const u = isInf ? 1e6 : uRaw;
    const fnum = Number(document.getElementById("l0N").value);
    const sw = Number(document.getElementById("l0Sw").value);
    const barrel = Number(document.getElementById("l0Bar").value);
    const dv = Number(document.getElementById("l0Dv").value);

    const isThin = arch === "thin";
    const isSubFocal = !isInf && u <= f + 0.5;
    const vConj = isInf ? f : (isSubFocal ? Infinity : (f * u) / (u - f));
    let vSens = sensMode === "auto" ? (isSubFocal ? f : vConj) : (sensMode === "focal" ? f : Math.max(4, (isSubFocal ? f : vConj) + dv));
    const mAbs = isInf || isSubFocal ? 0 : vConj / u;
    const fovW = isInf || isSubFocal ? Infinity : sw / mAbs;
    const afovDeg = 2 * Math.atan(sw / (2 * (isSubFocal ? f : vConj))) * (180 / Math.PI);
    const dPupil = f / fnum;
    const wd = isInf ? Infinity : (isThin ? uRaw : uRaw - barrel);
    const defocSpotMm = isSubFocal ? Math.min(25, dPupil * 0.85) : (dPupil * Math.abs(vSens - vConj)) / vConj;
    const airyUm = 2.44 * 0.55 * fnum;
    const relFlux = (2.8 / fnum) ** 2;
    const dof = isInf ? { valid: true, near: (f * f) / (fnum * 0.01) / 2, far: Infinity, dof: Infinity } : P.dofCalc(f, fnum, uRaw, 0.01);

    document.getElementById("l0ArchVal").textContent = isThin ? "薄透镜 (H=H')" : "多片镜头 (H≠H')";
    document.getElementById("l0SensModeVal").textContent = sensMode === "auto" ? "紧跟像面 v" : (sensMode === "focal" ? "锁 F'" : `偏移 ${dv.toFixed(1)}mm`);
    document.getElementById("l0FVal").textContent = `${f} mm`;
    document.getElementById("l0UVal").textContent = isInf ? "∞ (平行光)" : `${uRaw} mm`;
    document.getElementById("l0NVal").textContent = `f/${fnum.toFixed(1)}`;
    document.getElementById("l0SwVal").textContent = `${sw.toFixed(1)} mm`;
    document.getElementById("l0BarVal").textContent = isThin ? "0 mm" : `${barrel} mm`;
    document.getElementById("l0DvVal").textContent = sensMode === "auto" ? "0.0 mm" : `${(vSens - (isSubFocal ? f : vConj)).toFixed(1)} mm`;

    const st = { arch, isThin, sensMode, f, uRaw, isInf, isSubFocal, showInfRef, showCanon, isTele, u, fnum, sw, barrel, dv, vConj, vSens, mAbs, fovW, afovDeg, dPupil, wd, defocSpotMm, airyUm, relFlux, dof };
    document.getElementById("l0ConceptNote").innerHTML = buildOpticsConceptNote(currentOpticsConcept, st);
    renderOpticsPowerBar(st);

    const airyWarn = airyUm > 10 ? `<span style="color:#dc2626;">(⚠ &gt;10μm 衍射糊!)</span>` : "";
    document.getElementById("l0Kpi").innerHTML = `
      <div class="kpi">焦平面 F': <b>${f.toFixed(1)} mm</b></div>
      <div class="kpi">共轭像距 v: <b>${isSubFocal ? "无实像" : vConj.toFixed(1) + " mm"}</b></div>
      <div class="kpi">物距 u / WD: <b>${isInf ? "∞" : uRaw + "mm"}</b> / <b>${isInf ? "∞" : (wd > 0 ? wd.toFixed(0) + "mm" : "⚠撞筒")}</b></div>
      <div class="kpi">FOV / 远心模式: <b>${isInf || isSubFocal ? afovDeg.toFixed(1) + "°" : fovW.toFixed(1) + "mm"}</b> ${isTele ? '<span style="color:#059669;">(平行主光线)</span>' : ""}</div>
      <div class="kpi">Airy 衍射斑 / 景深: <b>${airyUm.toFixed(1)} μm</b> ${airyWarn} ｜ <b>${dof.valid ? (Number.isFinite(dof.dof) ? dof.dof.toFixed(1) + " mm" : "∞") : "—"}</b></div>`;

    renderOpticsSvg(st);
    renderOpticsCam(st);
  }

  function renderOpticsSvg(st) {
    const svg = document.getElementById("l0RaySvg");
    const { isThin, f, uRaw, isInf, isSubFocal, showInfRef, showCanon, isTele, u, sw, barrel, vConj, vSens, dPupil, wd } = st;
    const axisY = 152;
    const h1X = isThin ? 326 : 296;
    const h2X = isThin ? 326 : 356;
    const scale = Math.min(1.85, 130 / Math.max(f, 40));
    const fpX = h2X + f * scale;
    const rawImgX = isSubFocal ? 780 : h2X + vConj * scale;
    const imgClipped = !isSubFocal && rawImgX > 662;
    const imgDrawX = isInf ? fpX : Math.min(662, rawImgX);
    const sensX = Math.max(h2X + 12, Math.min(668, h2X + vSens * scale));

    const barHalfH = 72;
    const stopHalfPx = Math.max(7, Math.min(58, dPupil * 1.9));
    const sensHalfPx = Math.max(12, Math.min(56, sw * 2.1));
    const barFrontX = isThin ? h1X - 6 : Math.max(198, h1X - barrel * 0.72);
    const barBackX = isThin ? h2X + 6 : Math.min(390, h2X + 16 + barrel * 0.2);

    const objBroken = !isInf && uRaw * scale > h1X - 64;
    const breakX = 114;
    const objX = isInf ? 38 : (objBroken ? 52 : Math.max(52, h1X - uRaw * scale));
    const hl = (k) => currentOpticsConcept === "all" || currentOpticsConcept === k;
    const parts = [];

    parts.push(`<line x1="20" y1="${axisY}" x2="682" y2="${axisY}" stroke="#94a3b8" stroke-dasharray="6 4"/>`);
    const topHints = {
      all: "全景：青虚线=∞参考光聚 F' ｜ 橙红线交点=像面 v ｜ 绿块=Sensor",
      converge: "重点：∞ 平行入射光永远精准汇聚于红点 F'",
      efl: `重点：有效焦距 f = ${f}mm 严格从【像方主面 H'】量到【F'】`,
      principal: isThin ? "薄透镜：H 与 H' 合一于镜中心" : "多片镜头：分离双主面 H (物侧) 与 H' (像侧)",
      focal_vs_img: isInf ? "当前 u→∞：像面 v 与 F' 精确重合！" : `F' 固定不动，实像面 v 已后退 ${(vConj - f).toFixed(1)}mm`,
      moving_v: "重点：u 减小时过心线向下变陡 → 交点像面 v 被拖向更右侧！",
      wd: isThin ? "薄透镜 WD = u" : `u 量到 H；WD 量到物理前玻璃（差 ${barrel}mm）`,
      fov_stop: "重点：改 F-number 只裁橙色边缘锥，紫色 FOV 主光线角度不变！",
      dof_tele: isTele ? "物方远心模式：光阑置于 F'，物方紫色主光线严格平行光轴！" : "景深与 CoC：物体在近/远景深界内仍落于 CoC 圆斑容差内"
    };
    parts.push(`<text x="350" y="18" text-anchor="middle" font-size="11" font-weight="700" fill="#4338ca">${topHints[currentOpticsConcept] || topHints.all}</text>`);

    if (isThin) {
      parts.push(`<path d="M ${h1X} ${axisY - barHalfH} Q ${h1X + 14} ${axisY} ${h1X} ${axisY + barHalfH} Q ${h1X - 14} ${axisY} ${h1X} ${axisY - barHalfH} Z" fill="#e0e7ff" fill-opacity="0.72" stroke="#4f46e5" stroke-width="2"/>`);
      parts.push(`<line x1="${h1X}" y1="${axisY - barHalfH - 4}" x2="${h1X}" y2="${axisY + barHalfH + 4}" stroke="#4338ca" stroke-dasharray="4 3" stroke-width="1.5"/>`);
      parts.push(`<text x="${h1X}" y="${axisY - barHalfH - 10}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#4338ca">H = H'</text>`);
    } else {
      parts.push(`<rect x="${barFrontX.toFixed(1)}" y="${axisY - barHalfH}" width="${(barBackX - barFrontX).toFixed(1)}" height="${barHalfH * 2}" rx="8" fill="#f1f5f9" stroke="#64748b" stroke-width="1.6"/>`);
      parts.push(`<line x1="${h1X}" y1="${axisY - barHalfH - 2}" x2="${h1X}" y2="${axisY + barHalfH + 2}" stroke="#4338ca" stroke-dasharray="4 3" stroke-width="1.8"/>`);
      parts.push(`<line x1="${h2X}" y1="${axisY - barHalfH - 2}" x2="${h2X}" y2="${axisY + barHalfH + 2}" stroke="#1d4ed8" stroke-dasharray="4 3" stroke-width="1.8"/>`);
      parts.push(`<text x="${h1X}" y="${axisY - barHalfH - 9}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#4338ca">物方 H</text>`);
      parts.push(`<text x="${h2X}" y="${axisY - barHalfH - 9}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#1d4ed8">像方 H'</text>`);
    }

    const stopX = isTele ? fpX : (h1X + h2X) / 2;
    parts.push(`<line x1="${stopX.toFixed(1)}" y1="${axisY - barHalfH + 4}" x2="${stopX.toFixed(1)}" y2="${axisY - stopHalfPx}" stroke="#f59e0b" stroke-width="5"/>`);
    parts.push(`<line x1="${stopX.toFixed(1)}" y1="${axisY + stopHalfPx}" x2="${stopX.toFixed(1)}" y2="${axisY + barHalfH - 4}" stroke="#f59e0b" stroke-width="5"/>`);
    if (isTele) {
      parts.push(`<text x="${fpX.toFixed(1)}" y="${axisY + barHalfH + 14}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#b45309">远心光阑锁在 F'</text>`);
    }

    if (objBroken) {
      parts.push(`<rect x="${breakX - 10}" y="${axisY - 48}" width="20" height="96" fill="rgba(248,250,252,0.88)"/>`);
      parts.push(`<path d="M ${breakX - 5} ${axisY - 46} l 8 16 l -10 16 l 10 16 l -10 16 l 10 16 l -6 14" fill="none" stroke="#94a3b8" stroke-width="1.6"/>`);
    }

    parts.push(`<line x1="${fpX.toFixed(1)}" y1="44" x2="${fpX.toFixed(1)}" y2="246" stroke="#ef4444" stroke-width="1.8" stroke-dasharray="5 3"/>`);
    parts.push(`<circle cx="${fpX.toFixed(1)}" cy="${axisY}" r="4.5" fill="#ef4444"/>`);
    const sameFV = !isSubFocal && Math.abs(imgDrawX - fpX) < 38;
    parts.push(`<text x="${fpX.toFixed(1)}" y="56" text-anchor="${sameFV ? "end" : "middle"}" dx="${sameFV ? -4 : 0}" font-size="10.5" font-weight="800" fill="#dc2626">焦平面 F'</text>`);

    if (showInfRef) {
      const refH = Math.max(14, Math.min(44, stopHalfPx * 0.85));
      const extX = Math.min(674, fpX + 75);
      const slopeRef = refH / Math.max(10, fpX - h2X);
      const extDY = (extX - fpX) * slopeRef;
      parts.push(`<polyline fill="none" stroke="#06b6d4" stroke-width="1.6" stroke-dasharray="5 3" opacity="0.7" points="24,${axisY - refH} ${h1X},${axisY - refH} ${h2X},${axisY - refH} ${fpX.toFixed(1)},${axisY} ${extX.toFixed(1)},${(axisY + extDY).toFixed(1)}"/>`);
      parts.push(`<polyline fill="none" stroke="#06b6d4" stroke-width="1.6" stroke-dasharray="5 3" opacity="0.7" points="24,${axisY + refH} ${h1X},${axisY + refH} ${h2X},${axisY + refH} ${fpX.toFixed(1)},${axisY} ${extX.toFixed(1)},${(axisY - extDY).toFixed(1)}"/>`);
    }

    if (isInf) {
      const slopeR = stopHalfPx / Math.max(10, fpX - h2X);
      const endX = Math.max(fpX + 16, sensX + 18);
      const endDY = (endX - fpX) * slopeR;
      parts.push(`<polygon fill="#f59e0b" fill-opacity="0.11" points="28,${axisY - stopHalfPx} ${h2X},${axisY - stopHalfPx} ${fpX.toFixed(1)},${axisY} ${h2X},${axisY + stopHalfPx} 28,${axisY + stopHalfPx}"/>`);
      parts.push(`<polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="28,${axisY - stopHalfPx} ${h1X},${axisY - stopHalfPx} ${h2X},${axisY - stopHalfPx} ${fpX.toFixed(1)},${axisY} ${endX.toFixed(1)},${(axisY + endDY).toFixed(1)}"/>`);
      parts.push(`<polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="28,${axisY + stopHalfPx} ${h1X},${axisY + stopHalfPx} ${h2X},${axisY + stopHalfPx} ${fpX.toFixed(1)},${axisY} ${endX.toFixed(1)},${(axisY - endDY).toFixed(1)}"/>`);
    } else if (isSubFocal) {
      const divSlope = stopHalfPx / Math.max(12, f * scale) - stopHalfPx / Math.max(12, u * scale);
      const endX = 664;
      const endH = stopHalfPx - divSlope * (endX - h2X);
      const startXRay = objBroken ? breakX : objX;
      const hBreak = objBroken ? (stopHalfPx * (h1X - breakX)) / (u * scale) : 0;
      parts.push(`<polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="${startXRay.toFixed(1)},${(axisY - hBreak).toFixed(1)} ${h1X},${axisY - stopHalfPx} ${h2X},${axisY - stopHalfPx} ${endX},${(axisY - endH).toFixed(1)}"/>`);
      parts.push(`<polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="${startXRay.toFixed(1)},${(axisY + hBreak).toFixed(1)} ${h1X},${axisY + stopHalfPx} ${h2X},${axisY + stopHalfPx} ${endX},${(axisY + endH).toFixed(1)}"/>`);
      parts.push(`<text x="530" y="95" text-anchor="middle" font-size="11.5" font-weight="800" fill="#dc2626">⚠ u ≤ f：出射光仍发散，无法成实像！</text>`);
    } else {
      const slopeR = stopHalfPx / Math.max(10, rawImgX - h2X);
      const endX = Math.min(676, Math.max(imgDrawX, sensX) + 14);
      const startXRay = objBroken ? breakX : objX;
      const hBreak = objBroken ? (stopHalfPx * (h1X - breakX)) / (u * scale) : 0;
      parts.push(`<polygon fill="#f59e0b" fill-opacity="0.11" points="${h2X},${axisY - stopHalfPx} ${imgDrawX.toFixed(1)},${(axisY - Math.max(0, (rawImgX - imgDrawX) * slopeR)).toFixed(1)} ${imgDrawX.toFixed(1)},${(axisY + Math.max(0, (rawImgX - imgDrawX) * slopeR)).toFixed(1)} ${h2X},${axisY + stopHalfPx}"/>`);
      parts.push(`<polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="${startXRay.toFixed(1)},${(axisY - hBreak).toFixed(1)} ${h1X},${axisY - stopHalfPx} ${h2X},${axisY - stopHalfPx} ${endX.toFixed(1)},${(axisY - stopHalfPx + (endX - h2X) * slopeR).toFixed(1)}"/>`);
      parts.push(`<polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="${startXRay.toFixed(1)},${(axisY + hBreak).toFixed(1)} ${h1X},${axisY + stopHalfPx} ${h2X},${axisY + stopHalfPx} ${endX.toFixed(1)},${(axisY + stopHalfPx - (endX - h2X) * slopeR).toFixed(1)}"/>`);
    }

    if (showCanon && !isInf && !isSubFocal) {
      const objTipPx = Math.min(34, 86 / Math.max(0.45, st.mAbs));
      const imgTipAtDraw = ((objTipPx * (imgDrawX - h2X)) / Math.max(10, rawImgX - h2X)) * st.mAbs;
      const s2 = objTipPx / (u * scale);
      const yB2 = objBroken ? axisY - s2 * (h1X - breakX) : axisY - objTipPx;
      const objWarn = !isThin && wd <= 0;
      parts.push(`<line x1="${objX.toFixed(1)}" y1="${axisY}" x2="${objX.toFixed(1)}" y2="${(axisY - objTipPx).toFixed(1)}" stroke="${objWarn ? "#dc2626" : "#0f172a"}" stroke-width="2.8"/>`);
      parts.push(`<polygon points="${objX.toFixed(1)},${(axisY - objTipPx - 5).toFixed(1)} ${(objX - 4).toFixed(1)},${(axisY - objTipPx + 3).toFixed(1)} ${(objX + 4).toFixed(1)},${(axisY - objTipPx + 3).toFixed(1)}" fill="${objWarn ? "#dc2626" : "#0f172a"}"/>`);
      parts.push(`<text x="${objX.toFixed(1)}" y="${(axisY - objTipPx - 9).toFixed(1)}" text-anchor="middle" font-size="10" font-weight="800" fill="${objWarn ? "#dc2626" : "#0f172a"}">${objWarn ? "⚠撞镜" : "物点"}</text>`);

      const ray1StartX = objBroken ? breakX : objX;
      const yRay1AtDraw = axisY - objTipPx + ((imgDrawX - h2X) * objTipPx) / Math.max(8, fpX - h2X);
      parts.push(`<polyline fill="none" stroke="#e11d48" stroke-width="${hl("moving_v") ? 2.4 : 1.7}" points="${ray1StartX.toFixed(1)},${axisY - objTipPx} ${h1X},${axisY - objTipPx} ${h2X},${axisY - objTipPx} ${imgDrawX.toFixed(1)},${yRay1AtDraw.toFixed(1)}"/>`);

      if (!isTele) {
        const yRay2AtDraw = axisY + s2 * (imgDrawX - h2X);
        parts.push(`<polyline fill="none" stroke="#ea580c" stroke-width="${hl("moving_v") ? 2.4 : 1.7}" points="${(objBroken ? breakX : objX).toFixed(1)},${yB2.toFixed(1)} ${h1X},${axisY} ${h2X},${axisY} ${imgDrawX.toFixed(1)},${yRay2AtDraw.toFixed(1)}"/>`);
      }

      parts.push(`<line x1="${imgDrawX.toFixed(1)}" y1="36" x2="${imgDrawX.toFixed(1)}" y2="246" stroke="#059669" stroke-width="1.6" stroke-dasharray="3 3"/>`);
      parts.push(`<text x="${imgDrawX.toFixed(1)}" y="34" text-anchor="${sameFV ? "start" : "middle"}" dx="${sameFV ? 4 : 0}" font-size="10.5" font-weight="800" fill="#059669">${imgClipped ? `像面 v=${vConj.toFixed(0)}mm→` : "共轭像面 v"}</text>`);
      if (!imgClipped) {
        parts.push(`<line x1="${imgDrawX.toFixed(1)}" y1="${axisY}" x2="${imgDrawX.toFixed(1)}" y2="${(axisY + imgTipAtDraw).toFixed(1)}" stroke="#059669" stroke-width="2.8"/>`);
        parts.push(`<circle cx="${imgDrawX.toFixed(1)}" cy="${(axisY + imgTipAtDraw).toFixed(1)}" r="3.8" fill="#059669"/>`);
      }
    } else if (isInf) {
      parts.push(`<line x1="${fpX.toFixed(1)}" y1="36" x2="${fpX.toFixed(1)}" y2="246" stroke="#059669" stroke-width="1.6" stroke-dasharray="3 3"/>`);
      parts.push(`<text x="${fpX.toFixed(1)}" y="34" text-anchor="start" dx="4" font-size="10.5" font-weight="800" fill="#059669">像面 v = F'</text>`);
    }

    // FOV chief rays (telecentric vs entocentric)
    if (!isInf && !isSubFocal) {
      const fovLeftX = objBroken ? breakX : objX;
      if (isTele) {
        const yTop = axisY - 26;
        const yBot = axisY + 26;
        parts.push(`<polyline fill="none" stroke="#6366f1" stroke-width="2.2" points="${fovLeftX.toFixed(1)},${yTop} ${h1X},${yTop} ${h2X},${yTop} ${fpX.toFixed(1)},${axisY} ${sensX.toFixed(1)},${(axisY + (sensX - fpX) * (26 / Math.max(8, fpX - h2X))).toFixed(1)}"/>`);
        parts.push(`<polyline fill="none" stroke="#6366f1" stroke-width="2.2" points="${fovLeftX.toFixed(1)},${yBot} ${h1X},${yBot} ${h2X},${yBot} ${fpX.toFixed(1)},${axisY} ${sensX.toFixed(1)},${(axisY - (sensX - fpX) * (26 / Math.max(8, fpX - h2X))).toFixed(1)}"/>`);
      } else {
        const slopeC = sensHalfPx / Math.max(10, rawImgX - h2X);
        const objC_H = slopeC * (h1X - fovLeftX);
        parts.push(`<polyline fill="none" stroke="#6366f1" stroke-width="${hl("fov_stop") ? 2.2 : 1.4}" opacity="0.85" points="${fovLeftX.toFixed(1)},${(axisY - objC_H).toFixed(1)} ${h1X},${axisY} ${h2X},${axisY} ${sensX.toFixed(1)},${Math.max(25, Math.min(245, axisY + (sensX - h2X) * slopeC)).toFixed(1)}"/>`);
        parts.push(`<polyline fill="none" stroke="#6366f1" stroke-width="${hl("fov_stop") ? 2.2 : 1.4}" opacity="0.85" points="${fovLeftX.toFixed(1)},${(axisY + objC_H).toFixed(1)} ${h1X},${axisY} ${h2X},${axisY} ${sensX.toFixed(1)},${Math.max(25, Math.min(245, axisY - (sensX - h2X) * slopeC)).toFixed(1)}"/>`);
      }
    }

    parts.push(`<rect x="${(sensX - 3.5).toFixed(1)}" y="${(axisY - sensHalfPx).toFixed(1)}" width="7" height="${(sensHalfPx * 2).toFixed(1)}" rx="2" fill="#10b981" stroke="#065f46" stroke-width="1.4"/>`);
    parts.push(`<text x="${sensX.toFixed(1)}" y="${Math.max(82, axisY - sensHalfPx - 8).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#065f46">Sensor</text>`);

    const spotHalfPx = isSubFocal ? 22 : (Math.abs(sensX - rawImgX) * stopHalfPx) / Math.max(10, rawImgX - h2X);
    if (spotHalfPx > 1.3) {
      const clampedSpot = Math.min(sensHalfPx, spotHalfPx);
      parts.push(`<line x1="${sensX.toFixed(1)}" y1="${(axisY - clampedSpot).toFixed(1)}" x2="${sensX.toFixed(1)}" y2="${(axisY + clampedSpot).toFixed(1)}" stroke="#ec4899" stroke-width="5"/>`);
    }

    const dim = (x1, x2, y, col, txt) => x2 - x1 < 10 ? "" :
      `<line x1="${x1.toFixed(1)}" y1="${y - 4}" x2="${x1.toFixed(1)}" y2="${y + 4}" stroke="${col}" stroke-width="1.4"/>` +
      `<line x1="${x2.toFixed(1)}" y1="${y - 4}" x2="${x2.toFixed(1)}" y2="${y + 4}" stroke="${col}" stroke-width="1.4"/>` +
      `<line x1="${x1.toFixed(1)}" y1="${y}" x2="${x2.toFixed(1)}" y2="${y}" stroke="${col}" stroke-width="1.6"/>` +
      `<text x="${((x1 + x2) / 2).toFixed(1)}" y="${y - 4}" text-anchor="middle" font-size="10" font-weight="700" fill="${col}">${txt}</text>`;

    if (!isInf) {
      if (!isThin && barFrontX - objX > 14) parts.push(dim(objX, barFrontX, 268, "#0284c7", `WD = ${wd.toFixed(0)}mm`));
      parts.push(dim(objX, h1X, 298, "#4338ca", `物距 u = ${uRaw}mm`));
    }
    parts.push(dim(h2X, fpX, 268, "#dc2626", `f = ${f}mm (H'→F')`));
    if (!isSubFocal) {
      parts.push(dim(h2X, imgDrawX, 298, "#059669", `像距 v = ${vConj.toFixed(1)}mm`));
      if (!isInf && imgDrawX - fpX > 14) parts.push(dim(fpX, imgDrawX, 328, "#be185d", `后退 Δv = +${(vConj - f).toFixed(1)}mm`));
    }
    svg.innerHTML = parts.join("");
  }

  function renderOpticsCam(st) {
    const cam = document.getElementById("l0CamCanvas"), cctx = cam.getContext("2d");
    const { isInf, isSubFocal, fovW, sw, fnum, defocSpotMm, airyUm, afovDeg, sensMode, isTele } = st;
    cctx.save();
    cctx.fillStyle = "#1e293b";
    cctx.fillRect(0, 0, 220, 220);

    const pixelPitchMm = sw / 220;
    const totalSpotMm = Math.hypot(defocSpotMm, airyUm * 1e-3);
    const blurPx = Math.min(14, Math.max(0, (totalSpotMm / Math.max(1e-4, pixelPitchMm)) * 0.45));
    const bright = Math.min(1.25, Math.max(0.32, Math.pow(2.8 / fnum, 0.55)));
    cctx.filter = `blur(${blurPx.toFixed(1)}px) brightness(${bright.toFixed(2)})`;

    const pxPerMm = isInf ? Math.max(0.35, 1.35 * (40 / Math.max(15, afovDeg))) : (isSubFocal ? 0.5 : 220 / Math.max(12, fovW));
    cctx.translate(110, 110);
    cctx.strokeStyle = "#475569";
    for (let mm = -200; mm <= 200; mm += 20) {
      const p = mm * pxPerMm;
      cctx.beginPath(); cctx.moveTo(p, -110); cctx.lineTo(p, 110); cctx.stroke();
      cctx.beginPath(); cctx.moveTo(-110, p); cctx.lineTo(110, p); cctx.stroke();
    }
    const cw = 60 * pxPerMm, ch = 44 * pxPerMm;
    cctx.fillStyle = "#f8fafc";
    cctx.fillRect(-cw / 2, -ch / 2, cw, ch);
    cctx.strokeStyle = "#6366f1";
    cctx.strokeRect(-cw / 2, -ch / 2, cw, ch);
    cctx.fillStyle = "#0f172a";
    for (let i = -3; i <= 3; i++) cctx.fillRect(i * (4 * pxPerMm) - pxPerMm, -ch * 0.3, 1.8 * pxPerMm, ch * 0.6);
    if (isTele) {
      cctx.strokeStyle = "#10b981"; cctx.lineWidth = 2;
      cctx.strokeRect(-cw * 0.45, -ch * 0.4, cw * 0.9, ch * 0.8);
    }
    cctx.restore();

    const badge = isSubFocal ? "⚠ u≤f 无法聚焦" : (sensMode === "focal" && !isInf ? `📌 锁 F' → 离焦 (${(defocSpotMm * 1000).toFixed(0)}μm)` : (defocSpotMm < 0.015 ? "✓ 合焦清晰" : `偏焦 ${(defocSpotMm * 1000).toFixed(0)}μm`));
    cctx.fillStyle = defocSpotMm > 0.04 || isSubFocal ? "rgba(225,29,72,0.88)" : "rgba(5,150,105,0.88)";
    cctx.fillRect(6, 192, 208, 22);
    cctx.fillStyle = "#fff"; cctx.font = "bold 11px sans-serif";
    cctx.fillText(badge, 12, 207);
    document.getElementById("l0CamNote").textContent = isInf ? `∞模式：AFOV ${afovDeg.toFixed(1)}°` : `FOV=${fovW.toFixed(1)}mm｜模糊≈${blurPx.toFixed(1)}px${isTele ? "｜远心等倍率" : ""}`;
  }

  function selectModelTab(m) {
    currentModelTab = m;
    document.querySelectorAll("#lab0 [data-m]").forEach((b) => b.classList.toggle("active", b.dataset.m === m));
    const ctrl = document.getElementById("l0ModelCtrls");
    if (m === "geo") {
      ctrl.innerHTML = `<div class="ctrl"><label>几何光学模型</label><div style="font-size:12px;color:var(--text);">上方 Lab 00A 已完整演示主平面、像面移动与远心光路；点击右侧标签切换波动、偏振、量子或半导体视角。</div></div>`;
    } else if (m === "wave_int") {
      ctrl.innerHTML = `
        <div class="ctrl"><label>光圈 F-number (Airy 衍射斑) <span id="mWaveNVal">f/8</span></label><input id="mWaveN" type="range" min="2" max="22" step="1" value="8" oninput="Lab0.renderModelViz()"></div>
        <div class="ctrl"><label>两束光相位差 Δφ (干涉) <span id="mWavePhiVal">0°</span></label><input id="mWavePhi" type="range" min="0" max="360" step="15" value="0" oninput="Lab0.renderModelViz()"></div>`;
    } else if (m === "pol") {
      ctrl.innerHTML = `
        <div class="ctrl"><label>检偏片旋转夹角 θ (Malus 定律) <span id="mPolThVal">30°</span></label><input id="mPolTh" type="range" min="0" max="90" step="5" value="30" oninput="Lab0.renderModelViz()"></div>
        <div class="ctrl"><label>玻璃表面入射角 θ₁ (Brewster 56.3°) <span id="mPolAngVal">56°</span></label><input id="mPolAng" type="range" min="0" max="85" step="1" value="56" oninput="Lab0.renderModelViz()"></div>`;
    } else if (m === "quantum") {
      ctrl.innerHTML = `<div class="ctrl"><label>期望入射光子数 μ_γ <span id="mQMuVal">25 γ</span></label><input id="mQMu" type="range" min="4" max="80" step="1" value="25" oninput="Lab0.renderModelViz()"></div>`;
    } else {
      ctrl.innerHTML = `<div class="ctrl"><label>入射波长 λ₀ <span id="mSemiLamVal">550 nm</span></label><input id="mSemiLam" type="range" min="400" max="1350" step="25" value="550" oninput="Lab0.renderModelViz()"></div>`;
    }
    renderModelViz();
  }

  function renderModelViz() {
    const svg = document.getElementById("l0ModelSvg");
    const m = currentModelTab;
    if (m === "geo") {
      svg.innerHTML = `
        <line x1="60" y1="125" x2="720" y2="125" stroke="#94a3b8" stroke-dasharray="5 4"/>
        <line x1="120" y1="125" x2="120" y2="55" stroke="#0f172a" stroke-width="3"/>
        <ellipse cx="380" cy="125" rx="14" ry="82" fill="#e0e7ff" stroke="#6366f1" stroke-width="2"/>
        <polyline fill="none" stroke="#6366f1" stroke-width="2" points="120,55 380,55 620,185"/>
        <polyline fill="none" stroke="#6366f1" stroke-width="2" points="120,55 380,125 620,185"/>
        <polyline fill="none" stroke="#6366f1" stroke-width="2" points="120,55 380,195 620,185"/>
        <line x1="620" y1="45" x2="620" y2="205" stroke="#10b981" stroke-width="3"/>
        <circle cx="512" cy="125" r="4" fill="#ef4444"/><text x="512" y="114" text-anchor="middle" font-size="11" font-weight="700" fill="#dc2626">F'</text>
        <text x="390" y="232" text-anchor="middle" font-size="12.5" font-weight="700" fill="#4338ca">几何光学：确定光线路径、焦距 f、像面 v 与视野 FOV</text>`;
    } else if (m === "wave_int") {
      const fn = Number(document.getElementById("mWaveN").value);
      const phi = Number(document.getElementById("mWavePhi").value);
      document.getElementById("mWaveNVal").textContent = `f/${fn}`;
      document.getElementById("mWavePhiVal").textContent = `${phi}°`;
      const airy = 2.44 * 0.55 * fn;
      const pts = [];
      for (let i = 0; i <= 140; i++) {
        const arg = ((i - 70) * 0.45) / (0.55 * fn);
        const inten = Math.abs(arg) < 1e-6 ? 1.0 : (Math.sin(Math.PI * arg) / (Math.PI * arg)) ** 2;
        pts.push(`${(55 + i * 2.2).toFixed(1)},${(190 - inten * 140).toFixed(1)}`);
      }
      const rad = (phi * Math.PI) / 180;
      const sumPts = [];
      for (let i = 0; i <= 60; i++) {
        const th = (i / 60) * 2 * Math.PI;
        const amp = Math.sin(th) + Math.sin(th + rad);
        sumPts.push(`${(430 + i * 2.2).toFixed(1)},${(105 - amp * 22).toFixed(1)}`);
      }
      const iInt = (2 + 2 * Math.cos(rad)) / 4;
      svg.innerHTML = `
        <rect x="45" y="32" width="330" height="162" fill="#f8fafc" stroke="#cbd5e1"/>
        <polyline fill="none" stroke="#0891b2" stroke-width="2.6" points="${pts.join(" ")}"/>
        <text x="210" y="216" text-anchor="middle" font-size="11" font-weight="700" fill="#0891b2">Airy 衍射斑 (f/${fn} → 第一暗环 ≈ ${airy.toFixed(1)} μm)</text>
        <rect x="405" y="32" width="340" height="162" rx="8" fill="#0f172a"/>
        <polyline fill="none" stroke="#38bdf8" stroke-width="2.4" points="${sumPts.join(" ")}"/>
        <circle cx="660" cy="112" r="44" fill="#06b6d4" opacity="${(0.12 + 0.88 * iInt).toFixed(2)}"/>
        <text x="660" y="117" text-anchor="middle" font-size="12" font-weight="800" fill="#ffffff">光强 ${(iInt * 100).toFixed(0)}%</text>
        <text x="575" y="216" text-anchor="middle" font-size="11" font-weight="700" fill="#0891b2">先叠加电场振幅(左波)，再平方出强度(右斑) Δφ=${phi}°</text>`;
    } else if (m === "pol") {
      const th = Number(document.getElementById("mPolTh").value);
      const ang = Number(document.getElementById("mPolAng").value);
      document.getElementById("mPolThVal").textContent = `${th}°`;
      document.getElementById("mPolAngVal").textContent = `${ang}°`;
      const malus = Math.cos((th * Math.PI) / 180) ** 2;
      const fr = P.fresnel(ang, 1.0, 1.5);
      svg.innerHTML = `
        <rect x="40" y="32" width="330" height="165" rx="8" fill="#fdf2f8" stroke="#f9a8d4"/>
        <text x="205" y="55" text-anchor="middle" font-size="11.5" font-weight="800" fill="#be185d">Malus 定律：透过光强 = cos²(${th}°) = ${(malus * 100).toFixed(1)}%</text>
        <rect x="85" y="80" width="240" height="28" rx="6" fill="#ffffff" stroke="#db2777"/>
        <rect x="85" y="80" width="${(240 * malus).toFixed(1)}" height="28" rx="6" fill="#db2777"/>
        <text x="205" y="142" text-anchor="middle" font-size="11" fill="#334155">θ=90° 正交时偏振光强彻底消光，用于去水面/玻璃反光</text>
        <rect x="405" y="32" width="340" height="165" rx="8" fill="#eef2ff" stroke="#a5b4fc"/>
        <text x="575" y="55" text-anchor="middle" font-size="11.5" font-weight="800" fill="#4338ca">Fresnel 斜反射 (θ₁=${ang}°)：R_s=${(fr.rs * 100).toFixed(1)}% · R_p=${(fr.rp * 100).toFixed(2)}%</text>
        <text x="575" y="106" text-anchor="middle" font-size="16" font-weight="800" fill="#059669">反射光偏振度 DoLP = ${fr.dolp.toFixed(3)}</text>
        <text x="575" y="142" text-anchor="middle" font-size="10.5" fill="#475569">${Math.abs(ang - 56.3) < 2 ? "✨ 正好逼近 Brewster 角 56.3°！R_p≈0，反光几乎纯为 s 偏振！" : "拖动到 56° 体验 R_p 归零（纯线偏振反光）"}</text>`;
    } else if (m === "quantum") {
      const mu = Number(document.getElementById("mQMu").value);
      document.getElementById("mQMuVal").textContent = `${mu} γ`;
      const kMax = Math.min(120, Math.round(mu + 4 * Math.sqrt(mu) + 8));
      const probs = [];
      let logFact = 0, maxP = 0;
      for (let k = 0; k <= kMax; k++) {
        if (k > 0) logFact += Math.log(k);
        const p = Math.exp(-mu + k * Math.log(mu) - logFact);
        probs.push(p); if (p > maxP) maxP = p;
      }
      const bars = probs.map((p, k) => {
        const bx = 55 + (k / kMax) * 670, bw = Math.max(2, 650 / kMax - 1.5), bh = (p / Math.max(maxP, 1e-6)) * 145;
        return `<rect x="${bx.toFixed(1)}" y="${(192 - bh).toFixed(1)}" width="${bw.toFixed(1)}" height="${bh.toFixed(1)}" fill="#f59e0b" rx="1"/>`;
      }).join("");
      svg.innerHTML = `<rect x="45" y="32" width="690" height="160" fill="#fffbeb" stroke="#fcd34d"/>${bars}<text x="390" y="216" text-anchor="middle" font-size="12" font-weight="700" fill="#b45309">Poisson(μ=${mu})：标准差 σ_shot = √μ = ${Math.sqrt(mu).toFixed(2)} γ ｜ 相对波动 ${(100 / Math.sqrt(mu)).toFixed(1)}%</text>`;
    } else {
      const lam = Number(document.getElementById("mSemiLam").value);
      document.getElementById("mSemiLamVal").textContent = `${lam} nm`;
      const eEv = P.photonEnergyEv(lam);
      const absorbed = lam <= 1107;
      const depthUm = P.siliconAbsDepthUm(lam);
      const barH = absorbed ? Math.min(130, 12 + Math.log10(depthUm + 1) * 42) : 135;
      svg.innerHTML = `
        <rect x="45" y="38" width="320" height="28" rx="4" fill="#a7f3d0" stroke="#059669"/>
        <text x="205" y="57" text-anchor="middle" font-size="11.5" font-weight="700" fill="#065f46">导带 E_c (自由电子)</text>
        <rect x="45" y="156" width="320" height="28" rx="4" fill="#d1fae5" stroke="#059669"/>
        <text x="205" y="175" text-anchor="middle" font-size="11.5" font-weight="700" fill="#065f46">价带 E_v (硅带隙 Eg = 1.12 eV)</text>
        <line x1="105" y1="154" x2="105" y2="${absorbed ? 72 : 112}" stroke="${absorbed ? "#10b981" : "#ef4444"}" stroke-width="3" stroke-dasharray="4 3"/>
        <text x="118" y="106" font-size="11.5" font-weight="700" fill="${absorbed ? "#059669" : "#dc2626"}">hν = ${eEv.toFixed(2)} eV ${absorbed ? "≥ 1.12 eV" : "&lt; 1.12 eV"}</text>
        <text x="118" y="126" font-size="11" font-weight="600" fill="${absorbed ? "#059669" : "#dc2626"}">${absorbed ? "✓ 激发出 e⁻/h⁺ 对" : "✗ 硅晶格近乎透明穿透!"}</text>
        <rect x="405" y="38" width="335" height="146" rx="8" fill="#f1f5f9" stroke="#94a3b8"/>
        <rect x="422" y="48" width="300" height="${barH.toFixed(0)}" fill="${absorbed ? "#6366f1" : "#cbd5e1"}" opacity="0.28"/>
        <text x="572" y="110" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0f172a">${absorbed ? "1/e 吸收深度 ≈ " + depthUm.toFixed(1) + " μm" : "须改用 InGaAs 或微测辐射热计"}</text>
        <text x="390" y="216" text-anchor="middle" font-size="11.5" font-weight="700" fill="#065f46">蓝光浅表吸收 · 近红外穿透数十微米易串扰 · &gt;1107 nm 无法带间激发</text>`;
    }
  }

  /* ==================== LAB 01 (Light Sources, Metamerism, Luther-Ives) ==================== */
  let lab1Concept = "metamerism";
  function setLab1Concept(k) {
    lab1Concept = k;
    document.querySelectorAll("#lab1 .concept-pill").forEach((b) => b.classList.toggle("active", b.dataset.concept === k));
    runLab1();
  }

  function runLab1() {
    const src = document.getElementById("l1Src").value;
    const overlap = Number(document.getElementById("l1Overlap").value);
    const mode32 = document.getElementById("l1EnergyMode").value;
    document.getElementById("l1OverlapVal").textContent = `${overlap} nm`;

    const lams = [];
    const spds = [];
    for (let lam = 400; lam <= 700; lam += 5) {
      lams.push(lam);
      spds.push(P.lightSourceSpd(src, lam));
    }

    // Object: red coating (reflects > 590 nm) vs defect (slight peak at 485 nm)
    let X = 0, Y = 0, Z = 0, camR = 0, camG = 0, camB = 0;
    let defR = 0, defG = 0, defB = 0;
    const cfaR = [], cfaG = [], cfaB = [];
    for (let i = 0; i < lams.length; i++) {
      const lam = lams[i], s = spds[i];
      const [xb, yb, zb] = P.cie1931Bar(lam);
      const reflRed = 0.08 + 0.80 / (1 + Math.exp(-(lam - 585) / 14));
      const reflDef = 0.08 + 0.72 / (1 + Math.exp(-(lam - 585) / 14)) + 0.35 * Math.exp(-0.5 * ((lam - 485) / 15) ** 2);

      const sr = 0.88 * Math.exp(-0.5 * ((lam - 610) / overlap) ** 2);
      const sg = 0.90 * Math.exp(-0.5 * ((lam - 535) / overlap) ** 2);
      const sb = 0.85 * Math.exp(-0.5 * ((lam - 460) / overlap) ** 2);
      cfaR.push(sr); cfaG.push(sg); cfaB.push(sb);

      X += s * reflRed * xb; Y += s * reflRed * yb; Z += s * reflRed * zb;
      camR += s * reflRed * sr; camG += s * reflRed * sg; camB += s * reflRed * sb;
      defR += s * reflDef * sr; defG += s * reflDef * sg; defB += s * reflDef * sb;
    }

    const condApprox = 1.6 + Math.pow(overlap / 26, 2.2);
    const blueDiffRatio = Math.abs(defB - camB) / Math.max(1e-4, camB);

    // A3.2 comparison (450 vs 550 vs 650 nm)
    const ePh = [450, 550, 650].map((l) => P.photonEnergyEv(l));
    const nGamma = mode32 === "photons" ? [1000, 1000, 1000] : [1133, 1385, 1636];
    const dn = nGamma.map((n) => Math.round(64 + 0.2 * 0.6 * n));

    const noteTxt = {
      spd: "<b>1. 发光机制与 SPD</b>：白炽灯是连续热辐射；荧光粉白光 LED 在 480 nm 处常存在青色波谷；RGB 混光灯则是三根离散尖峰。",
      metamerism: `<b>2. 5000 K 同温异谱</b>：当前光源下 485 nm 青色缺陷与底材在 B 通道差异度仅 <b>${(blueDiffRatio * 100).toFixed(1)}%</b>（切换「荧光粉 LED」或「RGB LED」观察缺陷信号如何骤变！）。`,
      luther: `<b>3. Luther–Ives 条件与 CCM</b>：CFA 通带宽度 σ=${overlap} nm，与人眼非负重叠越宽，矩阵还原出纯色所需负系数越大，估计条件数 κ≈<b>${condApprox.toFixed(1)}</b>（噪声放大倍率跃升）。`,
      energy_cnt: `<b>4. 能量 ≠ 光子数 ≠ 亮度</b>：${mode32 === "photons" ? "固定 1000 光子下，450/550/650 nm 均产 600 e⁻ → 184 DN！" : "等 0.5 fJ 光能下，红光单光子能量更小、数量多 44% → 260 DN 比蓝光更亮！"}`
    };
    document.getElementById("l1ConceptNote").innerHTML = noteTxt[lab1Concept] || noteTxt.metamerism;
    document.getElementById("l1Kpi").innerHTML = `
      <div class="kpi">人眼三刺激归一化 (X,Y,Z): <b>${(X / Math.max(1e-4, Y)).toFixed(2)}, 1.00, ${(Z / Math.max(1e-4, Y)).toFixed(2)}</b></div>
      <div class="kpi">相机原生 RAW 比 R/G/B: <b>${(camR / Math.max(1e-4, camG)).toFixed(2)} / 1.00 / ${(camB / Math.max(1e-4, camG)).toFixed(2)}</b></div>
      <div class="kpi">485nm 缺陷 B 通道对比度: <b>${(blueDiffRatio * 100).toFixed(1)}%</b></div>
      <div class="kpi">CCM 噪声条件数估算 κ: <b>${condApprox.toFixed(1)}×</b></div>`;

    // Plot SPD + CFA + CIE y_bar
    const svg = document.getElementById("l1SpdSvg");
    const px0 = 56, py0 = 22, pw = 660, ph = 188;
    const mx = (l) => (px0 + ((l - 400) / 300) * pw).toFixed(1);
    const my = (v) => (py0 + ph - Math.min(1.05, Math.max(0, v)) * ph).toFixed(1);
    const ptsSpd = lams.map((l, i) => `${mx(l)},${my(spds[i])}`).join(" ");
    const ptsR = lams.map((l, i) => `${mx(l)},${my(cfaR[i])}`).join(" ");
    const ptsG = lams.map((l, i) => `${mx(l)},${my(cfaG[i])}`).join(" ");
    const ptsB = lams.map((l, i) => `${mx(l)},${my(cfaB[i])}`).join(" ");
    const ptsY = lams.map((l) => `${mx(l)},${my(P.cie1931Bar(l)[1])}`).join(" ");
    svg.innerHTML = `
      <rect x="${px0}" y="${py0}" width="${pw}" height="${ph}" fill="#f8fafc" stroke="#94a3b8"/>
      <line x1="${mx(485)}" y1="${py0}" x2="${mx(485)}" y2="${py0 + ph}" stroke="#06b6d4" stroke-dasharray="4 3"/>
      <text x="${Number(mx(485)) + 5}" y="${py0 + 16}" font-size="10.5" font-weight="700" fill="#0891b2">缺陷反射特征 485nm</text>
      <polyline fill="none" stroke="#f59e0b" stroke-width="3" points="${ptsSpd}"/>
      <polyline fill="none" stroke="#dc2626" stroke-width="1.8" stroke-dasharray="4 2" points="${ptsR}"/>
      <polyline fill="none" stroke="#16a34a" stroke-width="1.8" stroke-dasharray="4 2" points="${ptsG}"/>
      <polyline fill="none" stroke="#2563eb" stroke-width="1.8" stroke-dasharray="4 2" points="${ptsB}"/>
      <polyline fill="none" stroke="#0f172a" stroke-width="1.8" stroke-dasharray="2 2" points="${ptsY}"/>
      <text x="${px0 + pw / 2}" y="${py0 + ph + 26}" text-anchor="middle" font-size="11.5" fill="#1e293b">波长 400–700 nm ｜ 橙实线=光源 SPD ｜ 虚线=相机 R/G/B CFA ｜ 黑点线=人眼 V(λ)</text>`;

    // Energy vs Photon count bar SVG
    const barSvg = document.getElementById("l1BarSvg");
    const cols = ["#2563eb", "#16a34a", "#dc2626"];
    const names = ["450nm 蓝光", "550nm 绿光", "650nm 红光"];
    let barsHtml = "";
    for (let i = 0; i < 3; i++) {
      const yy = 34 + i * 58;
      const wG = (nGamma[i] / 1700) * 260;
      barsHtml += `
        <text x="16" y="${yy + 18}" font-size="11.5" font-weight="700" fill="${cols[i]}">${names[i]} (${ePh[i].toFixed(2)}eV)</text>
        <rect x="148" y="${yy}" width="${wG.toFixed(1)}" height="24" rx="5" fill="${cols[i]}" opacity="0.85"/>
        <text x="${(156 + wG).toFixed(1)}" y="${yy + 17}" font-size="11" font-weight="700" fill="#0f172a">${nGamma[i]} γ → ${Math.round(nGamma[i] * 0.6)} e⁻ → ${dn[i]} DN</text>`;
    }
    barSvg.innerHTML = `<rect x="4" y="6" width="540" height="202" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>${barsHtml}`;
  }

  /* ==================== LAB 02 (Photon Budget, Distance Paradox, BRDF Lighting, PSF->MTF) ==================== */
  let lab2Concept = "budget";
  function setLab2Concept(k) {
    lab2Concept = k;
    document.querySelectorAll("#lab2 .concept-pill").forEach((b) => b.classList.toggle("active", b.dataset.concept === k));
    runLab2();
  }

  function runLab2() {
    const eObj = Number(document.getElementById("l2Eobj").value);
    const rho = Number(document.getElementById("l2Rho").value);
    const fnum = Number(document.getElementById("l2Fnum").value);
    const expMs = Number(document.getElementById("l2Exp").value);
    const distMul = Number(document.getElementById("l2Dist").value);
    const distType = document.getElementById("l2DistType").value;
    const defocUm = Number(document.getElementById("l2Defoc").value);
    const lightAng = Number(document.getElementById("l2LightAng").value);

    document.getElementById("l2EobjVal").textContent = `${eObj.toFixed(1)} W/m²`;
    document.getElementById("l2RhoVal").textContent = `${rho.toFixed(2)}`;
    document.getElementById("l2FnumVal").textContent = `f/${fnum.toFixed(1)}`;
    document.getElementById("l2ExpVal").textContent = `${expMs} ms`;
    document.getElementById("l2DistVal").textContent = `${distMul.toFixed(1)}×`;
    document.getElementById("l2DefocVal").textContent = `${defocUm.toFixed(1)} μm`;
    document.getElementById("l2LightAngVal").textContent = `${lightAng}°`;

    const effEobj = distType === "point" ? eObj / (distMul * distMul) : eObj;
    const lObj = (rho * effEobj) / Math.PI;
    const eImg = 0.8 * lObj * (Math.PI / (4 * fnum * fnum));
    const pixArea = (3.45e-6) ** 2;
    const ePhJ = P.photonEnergyEv(550) * P.Q_ELECTRON;
    const muGamma = (eImg * pixArea * (expMs * 1e-3)) / ePhJ;
    const muE = 0.6 * muGamma;
    const dnMean = Math.min(4095, 64 + 0.2 * muE);

    const noteTxt = {
      budget: `<b>1. 四段式接力光子预算</b>：目标 ${effEobj.toFixed(2)} W/m² → Lambertian 漫射 ${lObj.toFixed(3)} W/(m²·sr) → 像面 ${eImg.toFixed(4)} W/m² → <b>${muGamma.toFixed(0)} 光子</b> → <b>${muE.toFixed(0)} e⁻</b> → <b>${dnMean.toFixed(0)} DN</b>。`,
      paradox: distType === "point"
        ? `<b>2. 点光源退后 ${distMul.toFixed(1)}×</b>：光斑撒向更大球面，目标照度暴跌至 <b>1/${(distMul * distMul).toFixed(1)}</b>！`
        : `<b>2. 扩展白墙退后 ${distMul.toFixed(1)}×</b>：每点入瞳立体角缩小 1/${(distMul * distMul).toFixed(1)}，但单像素覆盖墙面积放大 ${(distMul * distMul).toFixed(1)}×，互相抵消后像面辐照度恒定！`,
      brdf: `<b>3. BRDF 打光角度 ${lightAng}°</b>：当角度接近 0°–15° 同轴时平整面反光耀眼（明场）；打到 65°–80° 低角度暗场时正常面暗下来，划伤边缘把光散进镜头瞬间变亮！`,
      psf_mtf: `<b>4. PSF → MTF 实况</b>：离焦斑直径 ${defocUm.toFixed(1)} μm 与 f/${fnum.toFixed(1)} 衍射共同作用，正弦条纹调制度被抹平，高频 MTF 滚降。`
    };
    document.getElementById("l2ConceptNote").innerHTML = noteTxt[lab2Concept] || noteTxt.budget;
    document.getElementById("l2Kpi").innerHTML = `
      <div class="kpi">L_object: <b>${lObj.toFixed(3)} W/(m²·sr)</b></div>
      <div class="kpi">像面 E_image: <b>${(eImg * 1e3).toFixed(2)} mW/m²</b></div>
      <div class="kpi">期望光子 / 电子: <b>${muGamma.toFixed(0)} γ</b> / <b>${muE.toFixed(0)} e⁻</b></div>
      <div class="kpi">平均输出 (12-bit): <b>${dnMean.toFixed(0)} DN</b></div>`;

    // BRDF + Scratch preview canvas
    const bc = document.getElementById("l2BrdfCanvas"), bctx = bc.getContext("2d");
    const bImg = bctx.createImageData(220, 140);
    const isDarkfield = lightAng > 45;
    const flatLum = Math.max(0.08, Math.exp(-((lightAng / 26) ** 2)));
    const scratchLum = Math.min(1.0, 0.25 + (lightAng / 80) * 0.75);
    for (let y = 0; y < 140; y++) {
      for (let x = 0; x < 220; x++) {
        const idx = (y * 220 + x) * 4;
        const onScratch = Math.abs(y - (0.38 * x + 28)) < 2.2 && x > 30 && x < 190;
        const lum = onScratch ? (isDarkfield ? scratchLum : 0.15) : flatLum;
        const u = Math.round(lum * 245);
        bImg.data[idx] = u; bImg.data[idx + 1] = u; bImg.data[idx + 2] = u; bImg.data[idx + 3] = 255;
      }
    }
    bctx.putImageData(bImg, 0, 0);
    bctx.fillStyle = "#f59e0b"; bctx.font = "bold 11px sans-serif";
    bctx.fillText(isDarkfield ? "低角度暗场：背景黑 · 划伤极亮!" : "高角度明场：背景亮 · 划伤发暗", 10, 18);

    // PSF -> MTF SVG
    const mSvg = document.getElementById("l2MtfSvg");
    const px0 = 52, py0 = 18, pw = 450, ph = 165, maxNu = 220;
    const pts = [];
    for (let i = 0; i <= 100; i++) {
      const nu = (i / 100) * maxNu;
      const mDiff = P.diffractionMtf(nu, 0.00055, fnum);
      const mDef = Math.exp(-2 * ((Math.PI * 0.25 * defocUm * 1e-3 * nu) ** 2));
      const mPix = Math.abs(P.sinc(0.00345 * nu));
      const mTot = mDiff * mDef * mPix;
      pts.push(`${(px0 + (nu / maxNu) * pw).toFixed(1)},${(py0 + ph * (1 - mTot)).toFixed(1)}`);
    }
    const nyqX = (px0 + (145 / maxNu) * pw).toFixed(1);
    mSvg.innerHTML = `
      <rect x="${px0}" y="${py0}" width="${pw}" height="${ph}" fill="#f8fafc" stroke="#94a3b8"/>
      <line x1="${nyqX}" y1="${py0}" x2="${nyqX}" y2="${py0 + ph}" stroke="#ef4444" stroke-dasharray="4 3"/>
      <text x="${Number(nyqX) + 4}" y="${py0 + 14}" font-size="10" font-weight="700" fill="#ef4444">Nyquist 145 lp/mm</text>
      <polyline fill="none" stroke="#4f46e5" stroke-width="2.6" points="${pts.join(" ")}"/>
      <text x="${px0 + pw / 2}" y="${py0 + ph + 24}" text-anchor="middle" font-size="11" fill="#1e293b">系统 MTF (衍射 f/${fnum.toFixed(1)} × 离焦 ${defocUm.toFixed(1)}μm × 像元 3.45μm)</text>`;
  }

  /* ==================== LAB 03 (CRA Shading, Silicon Depth FSI/BSI/DTI, Thermal vs NIR) ==================== */
  let lab3Concept = "cra";
  function setLab3Concept(k) {
    lab3Concept = k;
    document.querySelectorAll("#lab3 .concept-pill").forEach((b) => b.classList.toggle("active", b.dataset.concept === k));
    runLab3();
  }

  function runLab3() {
    const lensCra = Number(document.getElementById("l3LensCra").value);
    const sensCra = Number(document.getElementById("l3SensCra").value);
    const lamNm = Number(document.getElementById("l3Lam").value);
    const siArch = document.getElementById("l3SiArch").value;
    const tempK = Number(document.getElementById("l3Temp").value);
    const irFilter = document.getElementById("l3Filter").value;

    document.getElementById("l3LensCraVal").textContent = `${lensCra}°`;
    document.getElementById("l3SensCraVal").textContent = `${sensCra}°`;
    document.getElementById("l3LamVal").textContent = `${lamNm} nm`;
    document.getElementById("l3TempVal").textContent = `${tempK} K (${tempK - 273} °C)`;

    const deltaCra = Math.abs(lensCra - sensCra);
    const wienPeakNm = 2897772 / tempK;
    const depthUm = P.siliconAbsDepthUm(lamNm);
    const eEv = P.photonEnergyEv(lamNm);
    const xtalkPct = lamNm > 1107 ? 0 : (siArch === "dti" ? Math.min(4, depthUm * 0.08) : (siArch === "bsi" ? Math.min(28, depthUm * 0.75) : Math.min(35, 6 + depthUm * 0.9)));

    const noteTxt = {
      cra: `<b>1. CRA 失配造成 Color Shading</b>：当前镜头边缘 CRA=${lensCra}° vs 传感器微透镜=${sensCra}°（失配 Δ=${deltaCra}°），红光透入更深串扰异于蓝绿，导致四角发暗且偏洋红或偏绿，须靠 2D LSC 修复。`,
      si_depth: `<b>2. 硅吸收深度与 DTI</b>：${lamNm} nm 光子 1/e 吸收深度 <b>${depthUm.toFixed(1)} μm</b>（${lamNm <= 1107 ? eEv.toFixed(2) + " eV ≥ 1.12 eV" : "能量不足 1.12 eV，穿透失灵!"}）；在 ${siArch.toUpperCase()} 下跨像素串扰约 <b>${xtalkPct.toFixed(1)}%</b>。`,
      thermal_nir: `<b>3. 室温热辐射 vs 近红外边界</b>：${tempK} K 黑体峰在 <b>${wienPeakNm.toFixed(0)} nm</b>（${wienPeakNm <= 1107 ? "✅ 落入硅带间响应区" : "❌ 远超硅 1107 nm 截止，普通相机无法拍室温"}）；当前滤镜模式为 ${irFilter}。`
    };
    document.getElementById("l3ConceptNote").innerHTML = noteTxt[lab3Concept] || noteTxt.cra;
    document.getElementById("l3Kpi").innerHTML = `
      <div class="kpi">CRA 失配 Δ: <b>${deltaCra}°</b></div>
      <div class="kpi">硅 1/e 吸收深度 (${lamNm}nm): <b>${lamNm > 1107 ? "穿透不吸收" : depthUm.toFixed(2) + " μm"}</b></div>
      <div class="kpi">相邻像素串扰率: <b>${xtalkPct.toFixed(1)}%</b></div>
      <div class="kpi">Wien 热辐射峰 (${tempK}K): <b>${wienPeakNm.toFixed(0)} nm</b></div>`;

    // Render 2D CRA Shading preview canvas (white flat-field card)
    const cc = document.getElementById("l3CraCanvas"), cctx = cc.getContext("2d");
    const cImg = cctx.createImageData(180, 140);
    for (let y = 0; y < 140; y++) {
      const ny = (y - 70) / 70;
      for (let x = 0; x < 180; x++) {
        const nx = (x - 90) / 90;
        const rNorm = Math.min(1, Math.hypot(nx, ny));
        const cos4 = Math.cos(rNorm * 0.58) ** 4;
        const dAng = (lensCra - sensCra) * rNorm;
        const gGain = cos4 * Math.exp(-0.0028 * dAng * dAng);
        const rGain = cos4 * Math.exp(-0.0046 * dAng * dAng) * (1 + 0.008 * dAng);
        const bGain = cos4 * Math.exp(-0.0020 * dAng * dAng) * (1 - 0.004 * dAng);
        const idx = (y * 180 + x) * 4;
        cImg.data[idx] = P.clamp(Math.round(rGain * 235), 0, 255);
        cImg.data[idx + 1] = P.clamp(Math.round(gGain * 235), 0, 255);
        cImg.data[idx + 2] = P.clamp(Math.round(bGain * 235), 0, 255);
        cImg.data[idx + 3] = 255;
      }
    }
    cctx.putImageData(cImg, 0, 0);

    // Render Silicon Depth Cross-Section SVG
    const sSvg = document.getElementById("l3SiSvg");
    const penY = lamNm > 1107 ? 206 : Math.min(198, 56 + Math.log10(depthUm + 1) * 58);
    const beamCol = lamNm < 490 ? "#2563eb" : (lamNm < 580 ? "#16a34a" : (lamNm < 720 ? "#dc2626" : "#9333ea"));
    const dtiBar = siArch === "dti" ? `<rect x="234" y="54" width="10" height="145" fill="#0f172a"/><text x="239" y="130" text-anchor="middle" font-size="9" font-weight="800" fill="#fff" transform="rotate(-90 239 130)">DTI隔墙</text>` : "";
    const metalFsi = siArch === "fsi" ? `<rect x="108" y="56" width="24" height="14" fill="#f59e0b"/><rect x="195" y="56" width="24" height="14" fill="#f59e0b"/><text x="165" y="70" text-anchor="middle" font-size="9.5" font-weight="800" fill="#b45309">FSI金属层遮挡</text>` : "";
    const leakPath = xtalkPct > 10 ? `<path d="M 160 ${penY.toFixed(0)} Q 210 ${Math.min(198, penY + 18).toFixed(0)} 280 128" fill="none" stroke="#dc2626" stroke-width="2" stroke-dasharray="4 3"/><text x="305" y="124" font-size="10" font-weight="800" fill="#dc2626">串扰邻格!</text>` : `<text x="305" y="124" font-size="10" font-weight="700" fill="#059669">${siArch === "dti" ? "DTI 全反射挡回!" : "主像素收集"}</text>`;
    sSvg.innerHTML = `
      <rect x="60" y="54" width="320" height="80" fill="#d1fae5" stroke="#10b981"/>
      <text x="372" y="72" text-anchor="end" font-size="9.5" font-weight="700" fill="#065f46">耗尽区 (强电场)</text>
      <rect x="60" y="134" width="320" height="65" fill="#f1f5f9" stroke="#94a3b8"/>
      <text x="372" y="152" text-anchor="end" font-size="9.5" fill="#475569">深层衬底 (慢速扩散)</text>
      ${metalFsi}${dtiBar}
      <line x1="160" y1="12" x2="160" y2="${penY.toFixed(0)}" stroke="${beamCol}" stroke-width="3.5"/>
      <circle cx="160" cy="${penY.toFixed(0)}" r="6" fill="${beamCol}"/>
      ${leakPath}
      <text x="220" y="218" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0f172a">过滤模式: ${irFilter} ｜ λ=${lamNm}nm (${eEv.toFixed(2)}eV) → 1/e深度=${lamNm > 1107 ? "穿透" : depthUm.toFixed(1) + "μm"}</text>`;
  }

  global.Lab0 = { setOpticsConcept, applyOpticsDemo, runLab0Optics, selectModelTab, renderModelViz };
  global.Lab1 = { setLab1Concept, runLab1 };
  global.Lab2 = { setLab2Concept, runLab2 };
  global.Lab3 = { setLab3Concept, runLab3 };
})(window);
