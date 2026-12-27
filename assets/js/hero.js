/* Cobalt Horizon — interactive starfield + dotted globe for the AI ATLAS hero.
   A lightweight canvas study after the reference blog template's hero field. */
(() => {
  const hero = document.querySelector("[data-hero]");
  const canvas = hero && hero.querySelector("[data-hero-canvas]");
  if (!hero || !canvas) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const coarse = window.matchMedia("(hover: none), (pointer: coarse)");
  let W = 0, H = 0, DPR = 1;
  let cx = 0, cy = 0, R = 0, topY = 0;
  let isDark = document.documentElement.dataset.theme !== "light";
  let raf = 0, started = 0, paused = true, inView = true;
  let scrollShift = 0, targetScroll = 0;
  let dots = [];
  let stars = [];
  let pulses = [];
  const pointer = { x: 0.5, y: 0.5, tx: 0.5, ty: 0.5, active: false };
  const content = hero.querySelector(".hero__content");

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const smoothstep = (a, b, x) => {
    const t = clamp((x - a) / (b - a), 0, 1);
    return t * t * (3 - 2 * t);
  };
  function mulberry32(seed) {
    let a = seed >>> 0;
    return () => {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function buildStars() {
    const rand = mulberry32(20261227);
    stars = [];
    const count = W < 700 ? 90 : 170;
    for (let i = 0; i < count; i++) {
      const nx = 0.03 + rand() * 0.94;
      const ny = 0.04 + rand() * 0.55;
      const inTitle = nx > 0.24 && nx < 0.76 && ny > 0.22 && ny < 0.58;
      if (inTitle && rand() < 0.82) continue;
      const size = 0.55 + rand() * 1.35;
      stars.push({
        nx, ny, size,
        phase: rand() * Math.PI * 2,
        speed: 0.35 + rand() * 0.8,
        cross: size > 1.5 && rand() > 0.5,
        alpha: 0.3 + rand() * 0.62,
      });
    }
  }

  function buildDots() {
    dots = [];
    const rows = W < 700 ? 46 : 58;
    const maxLon = W < 700 ? 88 : 118;
    const rand = mulberry32(77123);
    for (let i = 1; i <= rows; i++) {
      const v = i / rows;
      const phi = 0.045 + v * 1.34;
      const sinPhi = Math.sin(phi);
      const ringDots = Math.max(8, Math.round(maxLon * sinPhi));
      const stagger = (i & 1) * (Math.PI / ringDots);
      for (let j = 0; j < ringDots; j++) {
        const theta = (j / ringDots) * Math.PI * 2 + stagger;
        dots.push({
          ux: sinPhi * Math.cos(theta),
          uy: -Math.cos(phi),
          uz: sinPhi * Math.sin(theta),
          phi,
          jitter: 0.86 + rand() * 0.3,
          twPhase: rand() * Math.PI * 2,
          glint: rand() > 0.975,
        });
      }
    }
  }

  function resize() {
    const rect = hero.getBoundingClientRect();
    W = Math.max(Math.round(rect.width), 320);
    H = Math.max(Math.round(rect.height), 560);
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(W * DPR);
    canvas.height = Math.round(H * DPR);
    canvas.style.width = W + "px";
    canvas.style.height = H + "px";
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    const small = W < 700;
    R = small ? Math.max(W * 0.62, 230) : Math.min(W * 0.62, H * 1.02);
    topY = H * (small ? 0.64 : 0.56);
    cx = W / 2;
    cy = topY + R;
    buildStars();
    buildDots();
    if (reduceMotion.matches) draw(0);
  }

  function drawStars(t) {
    for (const s of stars) {
      const tw = 0.62 + 0.38 * Math.sin(t * s.speed + s.phase);
      const a = s.alpha * tw * (isDark ? 1 : 0.55);
      const x = s.nx * W + (pointer.x - 0.5) * 8 * (1 - s.ny);
      const y = s.ny * H + (pointer.y - 0.5) * 5 * (1 - s.ny);
      if (s.cross) {
        const len = s.size * 2.6;
        ctx.strokeStyle = isDark ? `rgba(200,220,255,${a * 0.8})` : `rgba(35,56,201,${a * 0.7})`;
        ctx.lineWidth = 0.8;
        ctx.beginPath();
        ctx.moveTo(x - len, y); ctx.lineTo(x + len, y);
        ctx.moveTo(x, y - len); ctx.lineTo(x, y + len);
        ctx.stroke();
      }
      ctx.fillStyle = isDark ? `rgba(222,235,255,${a})` : `rgba(35,56,201,${a * 0.8})`;
      ctx.beginPath();
      ctx.arc(x, y, s.size * 0.62, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawAtmosphere() {
    // Soft dome light behind the crest
    const g = ctx.createRadialGradient(cx, cy - R * 0.12, R * 0.1, cx, cy - R * 0.02, R * 1.2);
    if (isDark) {
      g.addColorStop(0, "rgba(40, 84, 214, 0.30)");
      g.addColorStop(0.42, "rgba(22, 48, 148, 0.34)");
      g.addColorStop(0.72, "rgba(12, 22, 68, 0.26)");
      g.addColorStop(1, "rgba(7, 8, 13, 0)");
    } else {
      g.addColorStop(0, "rgba(84, 120, 255, 0.20)");
      g.addColorStop(0.45, "rgba(60, 92, 230, 0.16)");
      g.addColorStop(0.76, "rgba(35, 56, 201, 0.07)");
      g.addColorStop(1, "rgba(246, 244, 238, 0)");
    }
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(cx, cy, R * 1.2, 0, Math.PI * 2);
    ctx.fill();

    // Rim halo
    const ring = ctx.createRadialGradient(cx, cy, R * 0.9, cx, cy, R * 1.13);
    if (isDark) {
      ring.addColorStop(0, "rgba(60, 120, 255, 0)");
      ring.addColorStop(0.55, "rgba(58, 120, 255, 0.26)");
      ring.addColorStop(0.74, "rgba(130, 190, 255, 0.18)");
      ring.addColorStop(1, "rgba(60, 120, 255, 0)");
    } else {
      ring.addColorStop(0, "rgba(35, 56, 201, 0)");
      ring.addColorStop(0.58, "rgba(70, 108, 255, 0.15)");
      ring.addColorStop(0.78, "rgba(130, 170, 255, 0.09)");
      ring.addColorStop(1, "rgba(35, 56, 201, 0)");
    }
    ctx.fillStyle = ring;
    ctx.beginPath();
    ctx.arc(cx, cy, R * 1.14, 0, Math.PI * 2);
    ctx.fill();

    // Solid planet body gradient
    const body = ctx.createLinearGradient(0, topY, 0, H + 40);
    if (isDark) {
      body.addColorStop(0, "rgba(18, 32, 86, 0.72)");
      body.addColorStop(0.3, "rgba(10, 17, 46, 0.82)");
      body.addColorStop(0.72, "rgba(7, 8, 16, 0.86)");
      body.addColorStop(1, "rgba(7, 8, 13, 0.9)");
    } else {
      body.addColorStop(0, "rgba(214, 224, 252, 0.78)");
      body.addColorStop(0.35, "rgba(226, 231, 248, 0.66)");
      body.addColorStop(0.75, "rgba(240, 239, 235, 0.72)");
      body.addColorStop(1, "rgba(246, 244, 238, 0.9)");
    }
    ctx.fillStyle = body;
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.fill();
  }

  function drawDots(t) {
    const yaw = t * 0.045;
    const cosY = Math.cos(yaw), sinY = Math.sin(yaw);
    const tilt = (pointer.y - 0.5) * 0.16;
    const cosT = Math.cos(tilt), sinT = Math.sin(tilt);
    // Six brightness buckets keep the lattice fast
    const buckets = [[], [], [], [], [], []];
    for (const d of dots) {
      const x1 = d.ux * cosY + d.uz * sinY;
      const z1 = -d.ux * sinY + d.uz * cosY;
      const y2 = d.uy * cosT - z1 * sinT * 0.55;
      const z2 = z1 * cosT + d.uy * sinT * 0.55;
      if (z2 < -0.12) continue;
      const capFade = 1 - smoothstep(0.5, 1.4, d.phi);
      if (capFade <= 0.02) continue;
      const front = 0.3 + 0.7 * smoothstep(-0.12, 0.6, z2);
      const radial = Math.sqrt(x1 * x1 + y2 * y2);
      const limb = smoothstep(0.74, 0.99, radial);
      let bright = front * capFade * (0.42 + 0.4 * (1 - d.phi / 1.4)) + limb * 0.34 * capFade;
      bright *= 0.9 + 0.1 * Math.sin(t * 1.25 + d.twPhase);
      bright *= d.jitter;
      const b = clamp(bright, 0, 1);
      const sx = cx + x1 * R;
      const sy = cy + y2 * R;
      if (sy > H + 12) continue;
      const rad = 0.72 + b * 1.25;
      const bi = Math.min(5, Math.floor(b * 6));
      buckets[bi].push(sx, sy, rad);
    }
    const colors = isDark
      ? [
          "rgba(74, 106, 230, 0.30)",
          "rgba(86, 126, 246, 0.44)",
          "rgba(104, 152, 255, 0.58)",
          "rgba(136, 182, 255, 0.72)",
          "rgba(180, 212, 255, 0.86)",
          "rgba(232, 243, 255, 0.96)",
        ]
      : [
          "rgba(72, 98, 208, 0.24)",
          "rgba(62, 90, 214, 0.38)",
          "rgba(48, 78, 218, 0.52)",
          "rgba(38, 64, 204, 0.66)",
          "rgba(29, 50, 180, 0.8)",
          "rgba(20, 36, 140, 0.92)",
        ];
    for (let i = 0; i < 6; i++) {
      const arr = buckets[i];
      if (!arr.length) continue;
      ctx.fillStyle = colors[i];
      ctx.beginPath();
      for (let k = 0; k < arr.length; k += 3) {
        const x = arr[k], y = arr[k + 1], r = arr[k + 2];
        ctx.moveTo(x + r, y);
        ctx.arc(x, y, r, 0, Math.PI * 2);
      }
      ctx.fill();
    }
    // bright glints
    for (const d of dots) {
      if (!d.glint) continue;
      const x1 = d.ux * cosY + d.uz * sinY;
      const z1 = -d.ux * sinY + d.uz * cosY;
      const y2 = d.uy * cosT - z1 * sinT * 0.55;
      const z2 = z1 * cosT + d.uy * sinT * 0.55;
      if (z2 < 0.05 || d.phi > 1.28) continue;
      const sx = cx + x1 * R, sy = cy + y2 * R;
      if (sy > H - 20) continue;
      const a = 0.55 + 0.4 * Math.sin(t * 1.8 + d.twPhase);
      ctx.fillStyle = isDark ? `rgba(235,246,255,${a})` : `rgba(35,56,201,${a * 0.8})`;
      ctx.beginPath();
      ctx.arc(sx, sy, 2.2, 0, Math.PI * 2);
      ctx.fill();
      const halo = ctx.createRadialGradient(sx, sy, 0, sx, sy, 16);
      halo.addColorStop(0, isDark ? `rgba(150,200,255,${a * 0.55})` : `rgba(80,110,255,${a * 0.3})`);
      halo.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(sx, sy, 16, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  function drawHorizon(t) {
    // Bright crest line
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, R, Math.PI * 1.04, Math.PI * 1.96);
    const lg = ctx.createLinearGradient(cx - R, 0, cx + R, 0);
    if (isDark) {
      lg.addColorStop(0, "rgba(90,140,255,0)");
      lg.addColorStop(0.2, "rgba(110,165,255,0.36)");
      lg.addColorStop(0.5, "rgba(205,230,255,0.92)");
      lg.addColorStop(0.8, "rgba(110,165,255,0.36)");
      lg.addColorStop(1, "rgba(90,140,255,0)");
      ctx.strokeStyle = lg;
      ctx.lineWidth = 1.6;
      ctx.shadowColor = "rgba(92, 144, 255, 0.9)";
      ctx.shadowBlur = 22;
      ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.lineWidth = 5;
      ctx.globalAlpha = 0.16;
      ctx.stroke();
    } else {
      lg.addColorStop(0, "rgba(35,56,201,0)");
      lg.addColorStop(0.25, "rgba(35,56,201,0.28)");
      lg.addColorStop(0.5, "rgba(72,104,255,0.7)");
      lg.addColorStop(0.75, "rgba(35,56,201,0.28)");
      lg.addColorStop(1, "rgba(35,56,201,0)");
      ctx.strokeStyle = lg;
      ctx.lineWidth = 1.4;
      ctx.stroke();
    }
    ctx.restore();

    // Orbit arcs + satellites
    const orbits = [
      { rot: -0.16, rx: R * 1.2, ry: R * 0.34, oy: -R * 0.16, a0: 1.06, a1: 1.94, speed: 0.15, phase: 1.2, alpha: 0.28 },
      { rot: 0.2, rx: R * 1.34, ry: R * 0.42, oy: -R * 0.23, a0: 0.98, a1: 1.82, speed: -0.1, phase: 2.4, alpha: 0.16 },
      { rot: -0.3, rx: R * 1.48, ry: R * 0.5, oy: -R * 0.3, a0: 1.12, a1: 1.96, speed: 0.065, phase: 0.5, alpha: 0.1 },
    ];
    for (const o of orbits) {
      ctx.save();
      ctx.translate(cx, cy + o.oy);
      ctx.rotate(o.rot);
      ctx.strokeStyle = isDark ? `rgba(164, 196, 255, ${o.alpha})` : `rgba(35, 56, 201, ${o.alpha * 0.7})`;
      ctx.lineWidth = 1.1;
      ctx.beginPath();
      ctx.ellipse(0, 0, o.rx, o.ry, 0, Math.PI * o.a0, Math.PI * o.a1);
      ctx.stroke();
      // satellite
      const ang = o.phase + t * o.speed;
      const sx = Math.cos(ang) * o.rx;
      const sy = Math.sin(ang) * o.ry;
      const visible = ang > Math.PI * o.a0 * 0.92 && ang < Math.PI * o.a1 * 1.02;
      if (visible) {
        const halo = ctx.createRadialGradient(sx, sy, 0, sx, sy, 18);
        halo.addColorStop(0, isDark ? "rgba(225,240,255,0.95)" : "rgba(35,56,201,0.75)");
        halo.addColorStop(0.28, isDark ? "rgba(120,170,255,0.5)" : "rgba(80,110,255,0.28)");
        halo.addColorStop(1, "rgba(0,0,0,0)");
        ctx.fillStyle = halo;
        ctx.beginPath();
        ctx.arc(sx, sy, 18, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = isDark ? "#f2f8ff" : "#2338c9";
        ctx.beginPath();
        ctx.arc(sx, sy, 2.6, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }

  function drawPulses(now) {
    for (let i = pulses.length - 1; i >= 0; i--) {
      const p = pulses[i];
      const k = (now - p.start) / 1100;
      if (k >= 1) { pulses.splice(i, 1); continue; }
      const radius = 10 + k * 150;
      const alpha = (1 - k) * 0.5;
      ctx.strokeStyle = isDark ? `rgba(180, 210, 255, ${alpha})` : `rgba(35, 56, 201, ${alpha * 0.7})`;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(p.x, p.y, radius, 0, Math.PI * 2);
      ctx.stroke();
    }
  }

  function draw(t) {
    const now = performance.now();
    pointer.x += (pointer.tx - pointer.x) * 0.045;
    pointer.y += (pointer.ty - pointer.y) * 0.045;
    scrollShift += (targetScroll - scrollShift) * 0.09;
    ctx.clearRect(0, 0, W, H);
    ctx.save();
    const shiftX = (pointer.x - 0.5) * -22;
    const shiftY = (pointer.y - 0.5) * -10 - scrollShift * 46;
    ctx.translate(shiftX, shiftY);
    drawStars(t);
    drawAtmosphere();
    drawDots(t);
    drawHorizon(t);
    drawPulses(now);
    ctx.restore();
  }

  function frame(now) {
    if (paused) return;
    const t = (now - started) / 1000;
    draw(t);
    raf = requestAnimationFrame(frame);
  }
  function start() {
    if (paused) {
      paused = false;
      started = performance.now() - 4000;
      raf = requestAnimationFrame(frame);
    }
  }
  function stop() {
    paused = true;
    cancelAnimationFrame(raf);
  }
  function syncRunning() {
    if (inView && !document.hidden && !reduceMotion.matches) start();
    else stop();
    if (reduceMotion.matches) draw(0);
  }

  // Scroll parallax for hero content
  function onScroll() {
    const rect = hero.getBoundingClientRect();
    const span = Math.max(rect.height * 0.85, 1);
    const p = clamp(-rect.top / span, 0, 1.1);
    targetScroll = p;
    if (content) {
      content.style.setProperty("--hero-shift", `${(p * 76).toFixed(1)}px`);
      content.style.opacity = String(Math.max(0.1, 1 - p * 1.12));
    }
    if (reduceMotion.matches) draw(0);
  }

  hero.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse" && e.pointerType !== "pen") return;
    const r = hero.getBoundingClientRect();
    pointer.tx = clamp((e.clientX - r.left) / r.width, 0, 1);
    pointer.ty = clamp((e.clientY - r.top) / r.height, 0, 1);
  }, { passive: true });
  hero.addEventListener("pointerleave", () => { pointer.tx = 0.5; pointer.ty = 0.5; });
  hero.addEventListener("pointerdown", (e) => {
    if (e.target.closest("a, button, input, select, textarea")) return;
    const r = hero.getBoundingClientRect();
    pulses.push({ x: e.clientX - r.left, y: e.clientY - r.top, start: performance.now() });
    if (reduceMotion.matches) draw(0);
  }, { passive: true });

  if (content) {
    content.style.transform = "translate3d(0, calc(-12px - var(--hero-shift, 0px)), 0)";
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", () => { resize(); onScroll(); if (reduceMotion.matches) draw(0); });
  document.addEventListener("visibilitychange", syncRunning);
  reduceMotion.addEventListener("change", syncRunning);
  window.addEventListener("atlas:theme", (e) => {
    isDark = e.detail !== "light";
    if (reduceMotion.matches) draw(0);
  });
  new IntersectionObserver((entries) => {
    inView = entries.some((en) => en.isIntersecting);
    syncRunning();
  }, { rootMargin: "80px 0px", threshold: 0.01 }).observe(hero);

  // Pause pointer tracking work on touch devices
  if (coarse.matches) pointer.active = false;

  resize();
  onScroll();
  syncRunning();
})();
