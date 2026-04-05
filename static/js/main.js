/* ══════════════════════════════════════════
   main.js  —  Shared: petals + scroll reveal
   ══════════════════════════════════════════ */

(function () {
  /* ── SAKURA PETALS ── */
  const canvas = document.getElementById('petal-canvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    let W, H, petals = [];

    function resize() {
      W = canvas.width  = window.innerWidth;
      H = canvas.height = window.innerHeight;
    }
    window.addEventListener('resize', resize);
    resize();

    function Petal() {
      this.reset = function (fromTop) {
        this.x    = Math.random() * W;
        this.y    = fromTop ? -30 : Math.random() * H;
        this.r    = 3 + Math.random() * 5.5;
        this.vx   = -0.8 + Math.random() * 1.6;
        this.vy   = 0.3 + Math.random() * 0.7;
        this.spin = (Math.random() - 0.5) * 0.035;
        this.ang  = Math.random() * Math.PI * 2;
        this.op   = 0.18 + Math.random() * 0.45;
        const hue = 338 + Math.random() * 22;
        const sat = 55 + Math.random() * 25;
        const lit = 78 + Math.random() * 16;
        this.color = `hsla(${hue},${sat}%,${lit}%,${this.op})`;
      };
      this.reset(false);
    }

    function drawPetal(p) {
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.ang);
      ctx.beginPath();
      ctx.ellipse(0, 0, p.r, p.r * 1.75, 0, 0, Math.PI * 2);
      ctx.fillStyle = p.color;
      ctx.fill();
      ctx.restore();
    }

    for (let i = 0; i < 52; i++) petals.push(new Petal());

    (function loop() {
      ctx.clearRect(0, 0, W, H);
      const t = Date.now() * 0.0004;
      petals.forEach(p => {
        p.x   += p.vx + Math.sin(t + p.y * 0.008) * 0.35;
        p.y   += p.vy;
        p.ang += p.spin;
        drawPetal(p);
        if (p.y > H + 30 || p.x < -30 || p.x > W + 30) p.reset(true);
      });
      requestAnimationFrame(loop);
    })();
  }

  /* ── INTERSECTION OBSERVER (fade-in) ── */
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('visible');
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.12 });

  document.querySelectorAll('.fade-in').forEach(el => io.observe(el));

  /* ── CARD 3D TILT ── */
  document.querySelectorAll('.feat-card, .tech-card').forEach(card => {
    card.addEventListener('mousemove', e => {
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width  - 0.5;
      const y = (e.clientY - r.top)  / r.height  - 0.5;
      card.style.transform   = `translateY(-6px) rotateY(${x * 7}deg) rotateX(${-y * 7}deg)`;
      card.style.transition  = 'transform .08s linear, box-shadow .3s';
    });
    card.addEventListener('mouseleave', () => {
      card.style.transform  = '';
      card.style.transition = 'transform .35s cubic-bezier(.34,1.56,.64,1), box-shadow .3s';
    });
  });
})();
