(() => {
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];

  // Header : bordure au scroll
  const header = $('.site-header');
  const onScroll = () => header && header.classList.toggle('scrolled', window.scrollY > 8);
  onScroll(); window.addEventListener('scroll', onScroll, { passive: true });

  // Barre RDV mobile : visible après le hero, masquée sur la section contact
  const bar = $('#float-cta'), hero = $('.hero .btn-primary, .page-hero .btn-primary'), contact = $('#contact');
  if (bar && hero && 'IntersectionObserver' in window) {
    const seen = new Set(['hero']);
    const update = () => bar.classList.toggle('show', seen.size === 0);
    const watch = (el, key) => el && new IntersectionObserver(([e]) => {
      e.isIntersecting ? seen.add(key) : seen.delete(key); update();
    }, { threshold: 0.05 }).observe(el);
    watch(hero, 'hero'); watch(contact, 'contact'); watch($('.site-footer'), 'footer');
  }

  // Menu mobile : se ferme après un clic sur un lien, en dehors, ou avec Échap
  const menu = $('.menu');
  if (menu) {
    menu.addEventListener('click', e => { if (e.target.closest('a')) menu.open = false; });
    document.addEventListener('click', e => { if (!menu.contains(e.target)) menu.open = false; });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') menu.open = false; });
  }

  // Apparition douce
  const reveals = $$('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => entries.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(el => io.observe(el));
  } else reveals.forEach(el => el.classList.add('in'));

  // Avis : "Lire la suite" sur les textes longs
  $$('.review-text').forEach(p => {
    p.classList.add('clamped');
    requestAnimationFrame(() => {
      if (p.scrollHeight - p.clientHeight < 4) { p.classList.remove('clamped'); return; }
      const b = document.createElement('button');
      b.type = 'button'; b.className = 'review-more'; b.textContent = 'Lire la suite';
      b.setAttribute('aria-expanded', 'false');
      b.addEventListener('click', () => {
        const open = p.classList.toggle('clamped') === false;
        b.textContent = open ? 'Réduire' : 'Lire la suite';
        b.setAttribute('aria-expanded', String(open));
      });
      p.after(b);
    });
  });

  // Carrousel d'avis : flèches + points
  const track = $('#reviews'), dots = $('#reviews-dots');
  if (track) {
    const cards = $$('.review', track);
    const step = () => (cards[0]?.getBoundingClientRect().width || 300) + 16;
    $$('.slider-ctrl button').forEach(btn => btn.addEventListener('click', () =>
      track.scrollBy({ left: step() * Number(btn.dataset.dir), behavior: 'smooth' })));
    if (dots) {
      cards.forEach(() => dots.appendChild(document.createElement('span')));
      const setDot = () => {
        const i = Math.round(track.scrollLeft / step());
        $$('span', dots).forEach((d, k) => d.classList.toggle('on', k === Math.min(i, cards.length - 1)));
      };
      setDot(); track.addEventListener('scroll', () => requestAnimationFrame(setDot), { passive: true });
    }
  }

  const y = $('#year'); if (y) y.textContent = new Date().getFullYear();
})();
