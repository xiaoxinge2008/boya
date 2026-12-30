/* 2027 新年烟花特效（全站）
   轻量 canvas：火箭升空 + 烟花绽放 + 金色流光。
   - 尊重 prefers-reduced-motion（系统开启减弱动态时自动停用）
   - 页面隐藏时暂停；DPR ≤ 2 控制性能
   - 画布 pointer-events:none，不影响任何交互
*/
(function () {
  "use strict";

  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var c = document.createElement("canvas");
  c.id = "fx";
  c.setAttribute("aria-hidden", "true");
  document.body.appendChild(c);
  var ctx = c.getContext("2d");
  if (!ctx) return;

  var W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
  var dust = [], rockets = [], sparks = [], nextLaunch = 0;
  var COLORS = ["#ffd76e", "#f6b73c", "#ff8a5c", "#ef5a4c", "#9db4ff", "#c4a2ff", "#ffffff"];

  function resize() {
    W = window.innerWidth;
    H = window.innerHeight;
    c.width = W * dpr;
    c.height = H * dpr;
    c.style.width = W + "px";
    c.style.height = H + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    dust = [];
    var n = Math.max(24, Math.round(W / 42));
    for (var i = 0; i < n; i++) {
      dust.push({ x: Math.random() * W, y: Math.random() * H, r: 0.8 + Math.random() * 1.6,
                  vy: 0.12 + Math.random() * 0.45, a: 0.14 + Math.random() * 0.4, p: Math.random() * 6.28 });
    }
  }
  window.addEventListener("resize", resize);
  resize();

  function burst(x, y, col) {
    var base = col || COLORS[(Math.random() * COLORS.length) | 0];
    var k = 30 + ((Math.random() * 26) | 0);
    if (sparks.length > 240) k = Math.round(k * 0.6);
    for (var i = 0; i < k; i++) {
      var ang = (Math.PI * 2 * i) / k + Math.random() * 0.25;
      var sp = 0.7 + Math.random() * 2.6;
      sparks.push({ x: x, y: y, vx: Math.cos(ang) * sp, vy: Math.sin(ang) * sp,
                    life: 1, decay: 0.010 + Math.random() * 0.014, r: 1 + Math.random() * 1.7,
                    c: Math.random() < 0.22 ? COLORS[(Math.random() * COLORS.length) | 0] : base });
    }
  }

  function launch() {
    if (rockets.length > 3) return;
    rockets.push({ x: W * (0.08 + Math.random() * 0.84), y: H * (0.88 + Math.random() * 0.08),
                   vy: -(7.5 + Math.random() * 3.2), vx: (Math.random() - 0.5) * 1.1,
                   top: H * (0.08 + Math.random() * 0.26), col: COLORS[(Math.random() * COLORS.length) | 0],
                   trail: [] });
  }

  var last = 0;
  function tick(ts) {
    var dt = Math.min(32, ts - (last || ts));
    last = ts;
    if (!document.hidden) {
      ctx.clearRect(0, 0, W, H);

      // 金色流光
      for (var i = 0; i < dust.length; i++) {
        var f = dust[i];
        f.y -= (f.vy * dt) / 16;
        f.x += Math.sin(f.p + ts / 2600) * 0.25;
        f.p += 0.01;
        if (f.y < -6) { f.y = H + 6; f.x = Math.random() * W; }
        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, 6.2832);
        ctx.fillStyle = "rgba(255, 215, 110," + f.a + ")";
        ctx.fill();
      }

      // 发射节奏
      if (ts > nextLaunch) {
        launch();
        nextLaunch = ts + 1500 + Math.random() * 1900;
      }

      // 火箭 + 尾迹
      for (var j = rockets.length - 1; j >= 0; j--) {
        var rk = rockets[j];
        rk.trail.push({ x: rk.x, y: rk.y });
        if (rk.trail.length > 7) rk.trail.shift();
        rk.x += (rk.vx * dt) / 16;
        rk.y += (rk.vy * dt) / 16;
        var done = rk.y <= rk.top;
        for (var ti = 0; ti < rk.trail.length - 1; ti++) {
          var tt = rk.trail[ti], tn = rk.trail[ti + 1];
          ctx.globalAlpha = 0.25 * ((ti + 1) / rk.trail.length);
          ctx.beginPath();
          ctx.moveTo(tt.x, tt.y);
          ctx.lineTo(tn.x, tn.y);
          ctx.strokeStyle = rk.col;
          ctx.lineWidth = 1.4;
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
        if (done) {
          rockets.splice(j, 1);
          burst(rk.x, rk.y, rk.col);
          if (Math.random() < 0.3) burst(rk.x + (Math.random() - 0.5) * 90, rk.y + (Math.random() - 0.5) * 40);
        }
      }

      // 火花
      for (var s = sparks.length - 1; s >= 0; s--) {
        var sp = sparks[s];
        sp.x += (sp.vx * dt) / 16;
        sp.y += (sp.vy * dt) / 16;
        sp.vy += (0.026 * dt) / 16;
        sp.vx *= 0.992;
        sp.vy *= 0.992;
        sp.life -= (sp.decay * dt) / 16;
        if (sp.life <= 0) { sparks.splice(s, 1); continue; }
        ctx.globalAlpha = Math.max(0, sp.life);
        ctx.beginPath();
        ctx.arc(sp.x, sp.y, sp.r, 0, 6.2832);
        ctx.fillStyle = sp.c;
        ctx.fill();
      }
      ctx.globalAlpha = 1;
    }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
