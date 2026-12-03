// Shared page effects: reveal on scroll, card spotlight, screenshot arrows.
(function () {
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

  // Auto-scrolling rows: duplicate their items so the loop is seamless.
  document.querySelectorAll('.review-row .track, .quote-strip .track, .strip .track').forEach(function (t) {
    t.innerHTML += t.innerHTML;
  });
})();
