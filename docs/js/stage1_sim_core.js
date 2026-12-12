/* Shared Stage 1 physics, math, PRNG, FFT, and canvas/SVG utilities for labs.html & reader.html */
(function (global) {
  "use strict";

  const H_PLANCK = 6.62607015e-34;
  const C_LIGHT = 299792458.0;
  const Q_ELECTRON = 1.602176634e-19;
  const K_BOLTZMANN = 1.380649e-23;

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      let t = (a += 0x6d2b79f5);
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function randn(rng) {
    const u1 = Math.max(1e-9, rng());
    const u2 = rng();
    return Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
  }

  function poissonApprox(lam, rng) {
    if (lam <= 0) return 0;
    if (lam > 30) return Math.max(0, Math.round(lam + Math.sqrt(lam) * randn(rng)));
    const L = Math.exp(-lam);
    let k = 0, p = 1;
    do { k++; p *= rng(); } while (p > L);
    return k - 1;
  }

  function sinc(x) {
    return Math.abs(x) < 1e-9 ? 1.0 : Math.sin(Math.PI * x) / (Math.PI * x);
  }

  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
  }

  /* ---- Optics & Radiometry ---- */
  function photonEnergyEv(lamNm) {
    return 1239.84198 / Math.max(1e-3, lamNm);
  }

  function fresnel(angDeg, n1 = 1.0, n2 = 1.5) {
    const ti = (angDeg * Math.PI) / 180;
    const sinT = (n1 / n2) * Math.sin(ti);
    if (sinT >= 1.0) return { rs: 1, rp: 1, rUnpol: 1, dolp: 0 };
    const cosI = Math.cos(ti);
    const cosT = Math.sqrt(Math.max(0, 1 - sinT * sinT));
    const rs = ((n1 * cosI - n2 * cosT) / (n1 * cosI + n2 * cosT)) ** 2;
    const rp = ((n1 * cosT - n2 * cosI) / (n1 * cosT + n2 * cosI)) ** 2;
    const dolp = Math.abs(rs - rp) / Math.max(1e-8, rs + rp);
    return { rs, rp, rUnpol: 0.5 * (rs + rp), dolp };
  }

  function dofCalc(fMm, fnum, uMm, cocMm) {
    if (uMm <= fMm) return { H: 0, near: 0, far: Infinity, dof: Infinity, valid: false };
    const H = (fMm * fMm) / (fnum * cocMm) + fMm;
    const near = (uMm * (H - fMm)) / (H + uMm - 2 * fMm);
    const far = uMm >= H ? Infinity : (uMm * (H - fMm)) / (H - uMm);
    const dof = Number.isFinite(far) ? far - near : Infinity;
    return { H, near, far, dof, valid: true };
  }

  function diffractionMtf(nuLpmm, lamMm, fnum) {
    const nuC = 1.0 / (lamMm * fnum);
    if (nuLpmm >= nuC) return 0.0;
    const r = Math.min(1.0, Math.abs(nuLpmm) / nuC);
    return (2 / Math.PI) * (Math.acos(r) - r * Math.sqrt(1 - r * r));
  }

  /* ---- Spectra, CIE 1931 & Silicon Depth ---- */
  function _pg(lam, mu, t1, t2) {
    const t = lam < mu ? (lam - mu) * t1 : (lam - mu) * t2;
    return Math.exp(-0.5 * t * t);
  }

  function cie1931Bar(lamNm) {
    if (lamNm < 360 || lamNm > 830) return [0, 0, 0];
    const x = Math.max(0, 1.056 * _pg(lamNm, 599.8, 0.0264, 0.0323) + 0.362 * _pg(lamNm, 442.0, 0.0624, 0.0374) - 0.065 * _pg(lamNm, 501.1, 0.049, 0.0382));
    const y = Math.max(0, 0.821 * _pg(lamNm, 568.8, 0.0213, 0.0247) + 0.286 * _pg(lamNm, 530.9, 0.0613, 0.0322));
    const z = Math.max(0, 1.217 * _pg(lamNm, 437.0, 0.0845, 0.0278) + 0.681 * _pg(lamNm, 459.0, 0.0385, 0.0725));
    return [x, y, z];
  }

  function planckRadiance(lamUm, tempK) {
    const lamM = Math.max(1e-9, lamUm * 1e-6);
    const expArg = Math.min(700, (H_PLANCK * C_LIGHT) / (lamM * K_BOLTZMANN * tempK));
    if (expArg >= 700) return 0.0;
    return (2 * H_PLANCK * C_LIGHT * C_LIGHT) / (Math.pow(lamM, 5) * Math.expm1(expArg));
  }

  function lightSourceSpd(kind, lamNm) {
    if (kind === "blackbody") {
      return planckRadiance(lamNm * 1e-3, 5200) / planckRadiance(0.55, 5200);
    }
    if (kind === "wled") {
      return 0.96 * Math.exp(-0.5 * ((lamNm - 452) / 13) ** 2) + 0.72 * Math.exp(-0.5 * ((lamNm - 575) / 56) ** 2);
    }
    if (kind === "rgb") {
      return 0.90 * Math.exp(-0.5 * ((lamNm - 455) / 11) ** 2) + 0.78 * Math.exp(-0.5 * ((lamNm - 528) / 13) ** 2) + 0.95 * Math.exp(-0.5 * ((lamNm - 632) / 10) ** 2);
    }
    // laser 532 nm or halogen
    if (kind === "halogen") {
      return planckRadiance(lamNm * 1e-3, 3000) / planckRadiance(0.7, 3000);
    }
    return Math.exp(-0.5 * ((lamNm - 532) / 5) ** 2);
  }

  function siliconAbsDepthUm(lamNm) {
    const anchors = [
      [380, 0.07], [400, 0.105], [450, 0.36], [500, 0.91], [550, 1.55],
      [600, 2.40], [650, 3.55], [700, 5.25], [750, 7.76], [800, 11.7],
      [850, 18.6], [900, 32.4], [950, 63.1], [1000, 155.0], [1050, 616.0], [1100, 3800.0]
    ];
    if (lamNm <= anchors[0][0]) return anchors[0][1];
    if (lamNm >= 1120) return 50000;
    for (let i = 0; i < anchors.length - 1; i++) {
      const [l0, d0] = anchors[i], [l1, d1] = anchors[i + 1];
      if (lamNm >= l0 && lamNm <= l1) {
        const t = (lamNm - l0) / (l1 - l0);
        return Math.pow(10, Math.log10(d0) * (1 - t) + Math.log10(d1) * t);
      }
    }
    return 50000;
  }

  /* ---- 1D & 2D Radix-2 FFT ---- */
  function fft1D(re, im, invert = false) {
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; }
    }
    for (let len = 2; len <= n; len <<= 1) {
      const ang = ((2 * Math.PI) / len) * (invert ? 1 : -1);
      const wlenRe = Math.cos(ang), wlenIm = Math.sin(ang);
      for (let i = 0; i < n; i += len) {
        let wRe = 1, wIm = 0;
        for (let j = 0; j < len / 2; j++) {
          const uRe = re[i + j], uIm = im[i + j];
          const vRe = re[i + j + len / 2] * wRe - im[i + j + len / 2] * wIm;
          const vIm = re[i + j + len / 2] * wIm + im[i + j + len / 2] * wRe;
          re[i + j] = uRe + vRe; im[i + j] = uIm + vIm;
          re[i + j + len / 2] = uRe - vRe; im[i + j + len / 2] = uIm - vIm;
          const nextW = wRe * wlenRe - wIm * wlenIm;
          wIm = wRe * wlenIm + wIm * wlenRe;
          wRe = nextW;
        }
      }
    }
  }

  function cfaPhaseAfterTransform(initCfa, x0Odd, y0Odd, flip) {
    const maps = {
      RGGB: [["R", "G"], ["G", "B"]],
      BGGR: [["B", "G"], ["G", "R"]],
      GRBG: [["G", "R"], ["B", "G"]],
      GBRG: [["G", "B"], ["R", "G"]],
    };
    let g = (maps[initCfa] || maps.RGGB).map((r) => [...r]);
    if (y0Odd) g = [g[1], g[0]];
    if (x0Odd) g = [[g[0][1], g[0][0]], [g[1][1], g[1][0]]];
    if (flip === "h" || flip === "hv") g = [[g[0][1], g[0][0]], [g[1][1], g[1][0]]];
    if (flip === "v" || flip === "hv") g = [g[1], g[0]];
    return { grid: g, name: g[0][0] + g[0][1] + g[1][0] + g[1][1] };
  }

  global.P2P = {
    H_PLANCK, C_LIGHT, Q_ELECTRON, K_BOLTZMANN,
    mulberry32, randn, poissonApprox, sinc, clamp,
    photonEnergyEv, fresnel, dofCalc, diffractionMtf,
    cie1931Bar, planckRadiance, lightSourceSpd, siliconAbsDepthUm,
    fft1D, cfaPhaseAfterTransform,
  };
})(window);
