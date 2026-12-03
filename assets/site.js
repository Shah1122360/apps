// Shared page effects: reveal on scroll, card spotlight, screenshot arrows.
(function () {
  // Always open at the top (no jump to a remembered spot or an old #section link).
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  if (location.hash) history.replaceState(null, '', location.pathname + location.search);
  var toTop = function () { window.scrollTo(0, 0); };
  toTop(); window.addEventListener('load', toTop);
  var els = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.12 });
    els.forEach(function (el, i) {
      el.style.transitionDelay = (el.dataset.delay || 0) + 'ms';
      io.observe(el);
    });
  } else {
    els.forEach(function (el) { el.classList.add('in'); });
  }

  document.querySelectorAll('.card').forEach(function (c) {
    c.addEventListener('pointermove', function (ev) {
      var r = c.getBoundingClientRect();
      c.style.setProperty('--mx', (ev.clientX - r.left) + 'px');
      c.style.setProperty('--my', (ev.clientY - r.top) + 'px');
    });
  });

  var shots = document.querySelector('.shots');
  if (shots) {
    document.querySelectorAll('[data-dir]').forEach(function (b) {
      b.addEventListener('click', function () {
        shots.scrollBy({ left: Number(b.dataset.dir) * 260, behavior: 'smooth' });
      });
    });
  }

  // Hero phone: cycle through the app's real screens.
  var scr = document.querySelector('.device .screens');
  if (scr) {
    var imgs = scr.querySelectorAll('img'), dots = document.querySelectorAll('.device .dots i'), cur = 0, timer;
    var show = function (n) {
      imgs[cur].classList.remove('on'); if (dots[cur]) dots[cur].classList.remove('on');
      cur = (n + imgs.length) % imgs.length;
      imgs[cur].classList.add('on'); if (dots[cur]) dots[cur].classList.add('on');
    };
    var start = function () { clearInterval(timer); if (imgs.length > 1) timer = setInterval(function () { show(cur + 1); }, 3200); };
    dots.forEach(function (d, i) { d.addEventListener('click', function () { show(i); start(); }); });
    start();
  }

  // Live Play Store numbers (updated daily by a GitHub job into stats.json).
  var app = document.body.dataset.app, src = document.body.dataset.stats;
  if (app && src && window.fetch) {
    fetch(src, { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (all) {
      var st = all && all[app]; if (!st) return;
      document.querySelectorAll('[data-stat]').forEach(function (el) {
        var v = st[el.dataset.stat]; if (v) el.textContent = v;
      });
    }).catch(function () {});
  }

  // Auto-scrolling rows: duplicate their items so the loop is seamless.
  document.querySelectorAll('.review-row .track, .quote-strip .track, .strip .track').forEach(function (t) {
    t.innerHTML += t.innerHTML;
  });
})();
