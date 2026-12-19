/* Illustrated story flipbook. Turns the stacked .fb-pg pages inside .fb-book into a book:
   a two-page spread on wide screens, one page at a time on phones. Arrow keys, swipe,
   tapping a page edge and the buttons all turn pages. Without JS the pages stay stacked. */
(function () {
  var book = document.querySelector('.fb-book');
  if (!book) return;
  var pages = Array.prototype.slice.call(book.querySelectorAll(':scope > .fb-pg'));
  var n = pages.length;
  if (!n) return;
  var ctrl = document.querySelector('.fb-ctrl');
  var prevBtn = ctrl && ctrl.querySelector('.prev');
  var nextBtn = ctrl && ctrl.querySelector('.next');
  var where = ctrl && ctrl.querySelector('.where');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var shadow = document.createElement('div');
  shadow.className = 'fb-shadow';
  book.appendChild(shadow);

  var spread = false, i = 0, busy = false, pw = 0, ph = 0;

  function layout() {
    var vw = document.documentElement.clientWidth, vh = window.innerHeight;
    var h = Math.min(vh * 0.8, 800), w = h * 0.8;
    var wasSpread = spread;
    spread = vw >= 2 * w + 48 && vw >= 900;
    if (spread) { ph = h; pw = w; }
    else { pw = Math.min(vw - 32, 560); ph = pw * 1.25; }
    var fs = spread ? Math.max(15, Math.min(21, ph * 0.0245)) : Math.max(16, Math.min(19, ph * 0.034));
    book.style.setProperty('--fb-pw', pw + 'px');
    book.style.setProperty('--fb-ph', ph + 'px');
    book.style.setProperty('--fb-fs', fs + 'px');
    book.style.width = (spread ? 2 * pw : pw) + 'px';
    book.style.height = ph + 'px';
    book.classList.toggle('spread', spread);
    book.classList.toggle('single', !spread);
    if (wasSpread !== spread) {
      // keep roughly the same place when switching modes
      if (spread) { i = i <= 0 ? -1 : (i % 2 ? i : i - 1); }
      else { i = Math.max(0, i); }
    }
    render();
  }

  function clearSlots() {
    pages.forEach(function (p) { p.classList.remove('slot-l', 'slot-r', 'slot-s', 'verso'); });
  }

  function setSlot(idx, cls) {
    if (idx >= 0 && idx < n) { pages[idx].classList.add(cls); if (cls === 'slot-l') pages[idx].classList.add('verso'); return true; }
    return false;
  }

  function render() {
    clearSlots();
    if (spread) {
      var hasL = setSlot(i, 'slot-l'), hasR = setSlot(i + 1, 'slot-r');
      shadow.style.left = hasL ? '0' : pw + 'px';
      shadow.style.right = hasR ? '0' : pw + 'px';
    } else {
      setSlot(i, 'slot-s');
      shadow.style.left = '0'; shadow.style.right = '0';
    }
    // load the pictures on and near the open pages
    for (var k = Math.max(0, i - 2); k < Math.min(n, i + 6); k++) {
      var im = pages[k].querySelector('img');
      if (im && im.loading === 'lazy') im.loading = 'eager';
    }
    pages.forEach(function (p) {
      var shown = p.classList.contains('slot-l') || p.classList.contains('slot-r') || p.classList.contains('slot-s');
      p.setAttribute('aria-hidden', shown ? 'false' : 'true');
      if (shown && p.scrollTop) p.scrollTop = 0;
    });
    update();
  }

  function canNext() { return spread ? i + 2 <= n - 1 : i < n - 1; }
  function canPrev() { return spread ? i > -1 : i > 0; }

  function update() {
    if (prevBtn) prevBtn.disabled = !canPrev();
    if (nextBtn) nextBtn.disabled = !canNext();
    if (where) {
      var idx = spread ? Math.max(0, Math.min(n - 1, i < 0 ? 0 : i)) : i;
      var p = pages[idx], ch = (p && p.getAttribute('data-chapter')) || '';
      var shownFrom = spread ? Math.max(1, i + 1) : i + 1;
      var shownTo = spread ? Math.min(n, i + 2) : i + 1;
      var range = shownFrom === shownTo ? shownFrom : shownFrom + '–' + shownTo;
      where.textContent = (ch ? ch + ' · ' : '') + range + ' / ' + n;
    }
  }

  function remember() {
    var shown = spread ? Math.max(0, i) : i;
    if (history.replaceState) history.replaceState(null, '', shown > 0 ? '#p=' + (shown + 1) : location.pathname + location.search);
  }

  function face(idx, cls) {
    var f = document.createElement('div');
    f.className = 'face ' + cls;
    if (idx >= 0 && idx < n) {
      var c = pages[idx].cloneNode(true);
      c.classList.remove('slot-l', 'slot-r', 'slot-s');
      c.removeAttribute('aria-hidden');
      if (cls === 'back' && spread) c.classList.add('verso');
      f.appendChild(c);
    } else {
      f.style.background = 'var(--fb-paper)';
    }
    return f;
  }

  function turn(dir) {
    if (busy) return;
    if (dir > 0 && !canNext()) return;
    if (dir < 0 && !canPrev()) return;
    var step = spread ? 2 : 1;
    if (reduce) { i += dir * step; render(); remember(); return; }
    busy = true;
    var leaf = document.createElement('div');
    leaf.className = 'fb-leaf';
    var frontIdx, backIdx, from, to;
    if (spread && dir > 0) {
      frontIdx = i + 1; backIdx = i + 2;
      leaf.style.left = pw + 'px'; leaf.style.transformOrigin = 'left center';
      from = 'rotateY(0deg)'; to = 'rotateY(-180deg)';
      clearSlots(); setSlot(i, 'slot-l'); setSlot(i + 3, 'slot-r');
    } else if (spread && dir < 0) {
      frontIdx = i; backIdx = i - 1;
      leaf.style.left = '0px'; leaf.style.transformOrigin = 'right center';
      from = 'rotateY(0deg)'; to = 'rotateY(180deg)';
      clearSlots(); setSlot(i - 2, 'slot-l'); setSlot(i + 1, 'slot-r');
    } else if (dir > 0) {
      frontIdx = i; backIdx = -1;
      leaf.style.left = '0px'; leaf.style.transformOrigin = 'left center';
      from = 'rotateY(0deg)'; to = 'rotateY(-180deg)';
      clearSlots(); setSlot(i + 1, 'slot-s');
    } else {
      // bring the previous page back over the current one
      frontIdx = i - 1; backIdx = -1;
      leaf.style.left = '0px'; leaf.style.transformOrigin = 'left center';
      from = 'rotateY(-180deg)'; to = 'rotateY(0deg)';
    }
    leaf.appendChild(face(frontIdx, 'front'));
    leaf.appendChild(face(backIdx, 'back'));
    leaf.style.transform = from;
    book.appendChild(leaf);
    // force layout so the transition runs
    void leaf.offsetWidth;
    leaf.classList.add('turning');
    leaf.style.transform = to;
    var done = false;
    function finish() {
      if (done) return; done = true;
      i += dir * step;
      if (leaf.parentNode) leaf.parentNode.removeChild(leaf);
      busy = false;
      render();
      remember();
    }
    leaf.addEventListener('transitionend', finish);
    setTimeout(finish, 1100);
  }

  function start() {
    book.classList.add('fb-on');
    if (ctrl) ctrl.classList.add('on');
    var m = /^#p=(\d+)$/.exec(location.hash || '');
    var want = m ? Math.max(0, Math.min(n - 1, parseInt(m[1], 10) - 1)) : 0;
    spread = false; i = want;
    layout();
    if (spread) { i = want === 0 ? -1 : (want % 2 ? want : want - 1); render(); }
  }

  if (prevBtn) prevBtn.addEventListener('click', function () { turn(-1); });
  if (nextBtn) nextBtn.addEventListener('click', function () { turn(1); });
  document.addEventListener('keydown', function (e) {
    if (e.target && /input|textarea|select/i.test(e.target.tagName)) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { turn(1); e.preventDefault(); }
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { turn(-1); e.preventDefault(); }
  });
  book.addEventListener('click', function (e) {
    if (e.target.closest('a')) return;
    var r = book.getBoundingClientRect(), x = e.clientX - r.left;
    if (x > r.width * 0.6) turn(1); else if (x < r.width * 0.4) turn(-1);
  });
  var sx = null, sy = null;
  book.addEventListener('touchstart', function (e) { var t = e.touches[0]; sx = t.clientX; sy = t.clientY; }, { passive: true });
  book.addEventListener('touchend', function (e) {
    if (sx === null) return;
    var t = e.changedTouches[0], dx = t.clientX - sx, dy = t.clientY - sy;
    if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.3) turn(dx < 0 ? 1 : -1);
    sx = sy = null;
  }, { passive: true });
  var rt;
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(layout, 120); });
  start();
})();
