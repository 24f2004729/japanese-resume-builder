/* ══════════════════════════════════════════
   form.js  —  Form UX Enhancements
   ══════════════════════════════════════════ */

(function () {

  /* ── AUTO-GROW TEXTAREAS ── */
  document.querySelectorAll('textarea').forEach(ta => {
    ta.addEventListener('input', function () {
      this.style.height = 'auto';
      this.style.height = (this.scrollHeight + 2) + 'px';
    });
  });

  /* ── CHARACTER COUNT HINT (for self_pr / motivation) ── */
  ['self_pr', 'motivation'].forEach(name => {
    const el = document.querySelector(`textarea[name="${name}"]`);
    if (!el) return;
    const hint = document.createElement('div');
    hint.style.cssText = 'font-family:DM Mono,monospace;font-size:.65rem;color:#bbb;text-align:right;margin-top:.2rem;';
    el.parentNode.appendChild(hint);
    function update() {
      const len = el.value.length;
      hint.textContent = `${len} chars — AI will refine & translate`;
      hint.style.color = len < 30 ? '#e8a0a8' : len > 600 ? '#e8a0a8' : '#bbb';
    }
    el.addEventListener('input', update);
    update();
  });

  /* ── SUBMIT BUTTON LOADING STATE ── */
  const form = document.querySelector('form');
  if (form) {
    form.addEventListener('submit', function () {
      const btn = this.querySelector('button[type="submit"]');
      if (btn) {
        btn.disabled = true;
        btn.style.opacity = '0.7';
        btn.style.cursor  = 'wait';
        // show loading text only on generate step
        if (btn.classList.contains('btn-generate')) {
          btn.textContent = '⏳ Sending to AI…';
        }
      }
    });
  }

  /* ── FIELD FOCUS HIGHLIGHT ── */
  document.querySelectorAll('input, select, textarea').forEach(el => {
    const parent = el.closest('.field');
    if (!parent) return;
    el.addEventListener('focus',  () => parent.style.transform = 'translateX(3px)');
    el.addEventListener('blur',   () => parent.style.transform = '');
  });

  /* ── OPTIONAL BLOCK FADE ── */
  document.querySelectorAll('.optional-block').forEach(block => {
    const inputs = block.querySelectorAll('input, textarea');
    let hasContent = [...inputs].some(i => i.value.trim().length > 0);
    if (!hasContent) {
      block.style.opacity = '0.6';
      block.style.transition = 'opacity .3s';
    }
    inputs.forEach(inp => {
      inp.addEventListener('focus', () => { block.style.opacity = '1'; });
    });
  });

})();
