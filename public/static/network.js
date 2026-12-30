// Animated interactive Gold & Royal Blue "node network" background and reveal-on-scroll
(function () {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  document.querySelectorAll("canvas.net").forEach(function (cv) {
    const ctx = cv.getContext("2d");
    let W = 0, H = 0, pts = [];
    const mouse = { x: -9999, y: -9999 };
    const dpr = Math.min(window.devicePixelRatio || 1, 2);

    function resize() {
      W = cv.offsetWidth || 800;
      H = cv.offsetHeight || 360;
      cv.width = W * dpr;
      cv.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const n = Math.round(Math.min(85, Math.max(36, (W * H) / 10500)));
      pts = Array.from({ length: n }, (_, idx) => ({
        x: Math.random() * W,
        y: Math.random() * H,
        vx: (Math.random() - 0.5) * 0.45,
        vy: (Math.random() - 0.5) * 0.45,
        r: Math.random() * 2.1 + 1.1,
        gold: idx % 3 !== 0
      }));
    }

    const parentHero = cv.closest(".hero");
    if (parentHero) {
      parentHero.addEventListener("mousemove", function (e) {
        const rect = cv.getBoundingClientRect();
        mouse.x = e.clientX - rect.left;
        mouse.y = e.clientY - rect.top;
      });
      parentHero.addEventListener("mouseleave", function () {
        mouse.x = -9999;
        mouse.y = -9999;
      });
    }

    function draw() {
      ctx.clearRect(0, 0, W, H);
      for (const p of pts) {
        p.x += p.vx;
        p.y += p.vy;
        if (p.x < 0 || p.x > W) p.vx *= -1;
        if (p.y < 0 || p.y > H) p.vy *= -1;
      }
      for (let i = 0; i < pts.length; i++) {
        const a = pts[i];
        const dm = Math.hypot(a.x - mouse.x, a.y - mouse.y);
        if (dm < 170) {
          ctx.strokeStyle = "rgba(232,197,116," + (0.65 * (1 - dm / 170)) + ")";
          ctx.lineWidth = 1.1;
          ctx.beginPath();
          ctx.moveTo(a.x, a.y);
          ctx.lineTo(mouse.x, mouse.y);
          ctx.stroke();
        }
        for (let j = i + 1; j < pts.length; j++) {
          const b = pts[j];
          const d = Math.hypot(a.x - b.x, a.y - b.y);
          if (d < 155) {
            const alpha = 0.5 * (1 - d / 155);
            ctx.strokeStyle = (a.gold || b.gold)
              ? "rgba(212,168,75," + alpha + ")"
              : "rgba(96,165,250," + alpha + ")";
            ctx.lineWidth = 0.85;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
          }
        }
      }
      for (const p of pts) {
        ctx.fillStyle = p.gold ? "#e8c574" : "#60a5fa";
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
      if (!reduce) requestAnimationFrame(draw);
    }

    window.addEventListener("resize", resize);
    resize();
    draw();
  });

  // Reveal sections smoothly on scroll
  const els = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add("in");
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.1 });
    els.forEach((el) => io.observe(el));
  } else {
    els.forEach((el) => el.classList.add("in"));
  }
})();
