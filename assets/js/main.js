// ELYS site script: menu, gallery lightbox, walkthrough video, enquiry form.
{
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // Full-screen menu
  const btn = $('.menu-btn'), nav = $('#nav'), head = $('.site-head');
  if (btn && nav) {
    const set = open => {
      nav.classList.toggle('open', open);
      head.classList.toggle('menu-open', open);
      document.body.classList.toggle('lock', open);
      btn.setAttribute('aria-expanded', open);
      $('span', btn) && ($('span', btn).textContent = open ? 'Close' : 'Menu');
    };
    btn.addEventListener('click', () => set(!nav.classList.contains('open')));
    $$('a', nav).forEach(a => a.addEventListener('click', () => set(false)));
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); btn.focus(); }
    });
  }

  // Solid header once the page scrolls past the hero top
  if (head) {
    const onScroll = () => head.classList.toggle('scrolled', scrollY > 40);
    addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // Gentle reveal as sections come into view
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const els = $$('.sec-head, .ch-txt, .ch-img, .note-txt, .note-img, .band-in, .split > *, .hl > div, .teaser img, .place, .route > div, .faq details');
    const io = new IntersectionObserver(es => es.forEach(en => {
      if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    els.forEach(el => { if (el.getBoundingClientRect().top > innerHeight) { el.classList.add('rv'); io.observe(el); } });
  }

  // Gallery lightbox
  const items = $$('.gallery button[data-full]');
  if (items.length) {
    const lb = document.createElement('div');
    lb.className = 'lb';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.setAttribute('aria-label', 'Photo viewer');
    lb.innerHTML = '<img alt=""><p></p><button class="x" aria-label="Close">&times;</button><button class="pv" aria-label="Previous photo">&lsaquo;</button><button class="nx" aria-label="Next photo">&rsaquo;</button>';
    document.body.append(lb);
    const img = $('img', lb), cap = $('p', lb);
    let i = 0, last = null;
    const show = n => {
      i = (n + items.length) % items.length;
      const b = items[i], alt = $('img', b).alt;
      img.src = b.dataset.full; img.alt = alt; cap.textContent = alt + '  (' + (i + 1) + ' of ' + items.length + ')';
    };
    const close = () => { lb.classList.remove('open'); document.body.style.overflow = ''; last && last.focus(); };
    items.forEach((b, n) => b.addEventListener('click', () => { last = b; show(n); lb.classList.add('open'); document.body.style.overflow = 'hidden'; $('.x', lb).focus(); }));
    $('.x', lb).addEventListener('click', close);
    $('.pv', lb).addEventListener('click', () => show(i - 1));
    $('.nx', lb).addEventListener('click', () => show(i + 1));
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    document.addEventListener('keydown', e => {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'ArrowLeft') show(i - 1);
      if (e.key === 'ArrowRight') show(i + 1);
    });
    let x0 = null;
    lb.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', e => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1)); x0 = null; });
  }

  // Walkthrough: muted loop, then full video with sound on request
  const vb = $('.video-box');
  if (vb) {
    const v = $('video', vb), play = $('.play', vb);
    // Load the 1 MB loop only when the video scrolls near the screen
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const start = () => { if (v.dataset.loop && !v.src) { v.src = v.dataset.loop; if (!still) v.play().catch(() => {}); } };
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { start(); io.disconnect(); } }, { rootMargin: '300px' });
      io.observe(vb);
    } else start();
    play.addEventListener('click', () => {
      v.src = vb.dataset.full; v.loop = false; v.muted = false; v.controls = true;
      v.play().catch(() => {});
      play.remove();
    });
  }

  // Enquiry form: compose a WhatsApp message (no server needed)
  const f = $('#enquiry');
  if (f) {
    const text = () => {
      const d = new FormData(f), g = k => (d.get(k) || '').toString().trim();
      return [
        'Hello ELYS, I would like to enquire about a stay.',
        'Name: ' + g('name'),
        g('phone') && 'Phone: ' + g('phone'),
        'Stay: ' + g('stay'),
        g('checkin') && 'Check-in: ' + g('checkin'),
        g('checkout') && 'Check-out: ' + g('checkout'),
        g('guests') && 'Guests: ' + g('guests'),
        g('message') && 'Message: ' + g('message')
      ].filter(Boolean).join('\n');
    };
    const ci = $('#checkin'), co = $('#checkout');
    const today = new Date(); today.setMinutes(today.getMinutes() - today.getTimezoneOffset());
    if (ci) ci.min = today.toISOString().slice(0, 10);
    ci && co && ci.addEventListener('change', () => { co.min = ci.value; if (co.value && co.value < ci.value) co.value = ''; });
    f.addEventListener('submit', e => {
      e.preventDefault();
      if (!f.reportValidity()) return;
      const num = (e.submitter && e.submitter.value) || '919850752365';
      location.href = 'https://wa.me/' + num + '?text=' + encodeURIComponent(text());
    });
    // Show the form only on phones and tablets, where WhatsApp opens directly
    const mobile = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) ||
      (navigator.maxTouchPoints > 1 && matchMedia('(pointer: coarse)').matches);
    if (mobile) { f.hidden = false; const dk = $('#enquiry-desk'); if (dk) dk.hidden = true; }
  }

  const y = $('#year'); if (y) y.textContent = new Date().getFullYear();
}
