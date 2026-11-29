/* ============================================================================
   OPTICAL PLANET — THE OPTICAL PROOF, ISSUE 01
   app.js — vanilla, no library, no build step.

   Every module is independent and bails quietly if its elements are absent, so
   a change to one section can never take down another. Nothing leaks a global.

   House rule: if prefers-reduced-motion is set, scroll and pointer handlers are
   NOT attached at all. The CSS already resolves every component to a designed
   static state, and --p defaults to 1 so the spreads render at their clearest
   frame rather than their blurriest.
   ========================================================================= */
(function () {
  'use strict';

  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
  var lerp = function (a, b, t) { return a + (b - a) * t; };
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* The real minus sign, not a hyphen. A dioptre is a measurement. */
  function fmtD(v) {
    var sign = v > 0 ? '+' : v < 0 ? '−' : '';
    return sign + Math.abs(v).toFixed(2);
  }

  /* -------------------------------------------------------------------------
     1. INK RISE — the single entrance, one observer for the whole page
     ---------------------------------------------------------------------- */
  (function reveals() {
    var items = $$('.reveal, .rule, .plate');
    if (!items.length) return;

    if (reduced || !('IntersectionObserver' in window)) {
      items.forEach(function (el) { el.classList.add('in'); });
      return;
    }

    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('in');
        io.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.1 });

    items.forEach(function (el) { io.observe(el); });
  })();

  /* -------------------------------------------------------------------------
     2. THE MASTHEAD — mobile menu + current-section marking
     ---------------------------------------------------------------------- */
  (function masthead() {
    var bar = $('.masthead');
    var toggle = $('.masthead__toggle');
    var nav = $('#nav');
    if (!bar || !toggle || !nav) return;

    function setMenu(open) {
      bar.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    }
    toggle.addEventListener('click', function () {
      setMenu(!bar.classList.contains('is-open'));
    });

    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) {
        setMenu(false);
      }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && bar.classList.contains('is-open')) {
        setMenu(false);
        toggle.focus();
      }
    });
    document.addEventListener('pointerdown', function (event) {
      if (bar.classList.contains('is-open') && !bar.contains(event.target)) setMenu(false);
    });
    bar.addEventListener('focusout', function (event) {
      if (bar.classList.contains('is-open') && event.relatedTarget && !bar.contains(event.relatedTarget)) setMenu(false);
    });
    window.matchMedia('(min-width:1041px)').addEventListener('change', function (event) {
      if (event.matches) setMenu(false);
    });

    var visit = $('.store-link', bar);
    var template = $('#visit-template');
    if (visit && template && window.HTMLDialogElement && HTMLDialogElement.prototype.showModal) {
      visit.setAttribute('aria-haspopup', 'dialog');
      visit.setAttribute('role', 'button');
      visit.addEventListener('keydown', function (event) {
        if (event.key === ' ') {
          event.preventDefault();
          visit.click();
        }
      });
      visit.addEventListener('click', function (event) {
        if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
        event.preventDefault();
        setMenu(false);
        var dialog = template.content.firstElementChild.cloneNode(true);
        var clock = $('.shop-clock', dialog);
        var times = $$('.panel-hours time', dialog);
        function updateHours() {
          var now = new Intl.DateTimeFormat('en-GB', {
            timeZone:'Asia/Kolkata', hourCycle:'h23', hour:'2-digit', minute:'2-digit'
          }).format(new Date());
          var open = now >= clock.dataset.opens && now < clock.dataset.closes;
          clock.dataset.open = String(open);
          clock.textContent = open ? 'Open until ' + times[1].textContent :
            'Opens ' + (now < clock.dataset.opens ? 'today' : 'tomorrow') + ' at ' + times[0].textContent;
          clock.hidden = false;
        }
        document.body.append(dialog);
        dialog.showModal();
        updateHours();
        var timer = setInterval(updateHours, 30000);
        document.addEventListener('visibilitychange', updateHours);
        function closeOnLeave() { if (dialog.open) dialog.close(); }
        window.addEventListener('pagehide', closeOnLeave);
        $('.visit-close', dialog).addEventListener('click', function () { dialog.close(); });
        dialog.addEventListener('click', function (e) {
          if (e.target === dialog) {
            var rect = dialog.getBoundingClientRect();
            if (e.clientX < rect.left || e.clientX > rect.right || e.clientY < rect.top || e.clientY > rect.bottom) dialog.close();
          } else if (e.target.closest('a:not([target])')) {
            dialog.close();
          }
        });
        dialog.addEventListener('close', function () {
          clearInterval(timer);
          document.removeEventListener('visibilitychange', updateHours);
          window.removeEventListener('pagehide', closeOnLeave);
          dialog.remove();
        }, {once:true});
      });
    }

    /* Mark the section currently being read. Nav order is not document order,
       so sort by document position before picking the topmost visible one. */
    if (!('IntersectionObserver' in window)) return;
    var links = $$('a[href^="#"]', nav).filter(function (a) { return a.hash.length > 1; });
    var pairs = [];
    links.forEach(function (a) {
      var t = document.getElementById(a.hash.slice(1));
      if (t) pairs.push({ link: a, section: t });
    });
    if (!pairs.length) return;

    pairs.sort(function (a, b) {
      return (a.section.compareDocumentPosition(b.section) & Node.DOCUMENT_POSITION_FOLLOWING) ? -1 : 1;
    });

    var current = null;
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        en.target.dataset.inview = en.isIntersecting ? '1' : '';
      });
      var active = null;
      for (var i = 0; i < pairs.length; i++) {
        if (pairs[i].section.dataset.inview) { active = pairs[i].section; break; }
      }
      if (active === current) return;
      current = active;
      pairs.forEach(function (p) {
        if (p.section === active) p.link.setAttribute('aria-current', 'true');
        else p.link.removeAttribute('aria-current');
      });
    }, { rootMargin: '-45% 0px -45% 0px' });

    pairs.forEach(function (p) { spy.observe(p.section); });
  })();

  /* -------------------------------------------------------------------------
     3. THE LOUPE
     Two identical headlines are stacked. The lower is cut at opsz 6 — a
     Didone's TEXT cut blown up to display size, so the serifs are blunt and
     the stems ink-heavy. The upper is the same words at opsz 96 and is clipped
     to a circle. The loupe does not blur anything; it corrects the typography.
     ---------------------------------------------------------------------- */
  (function loupe() {
    var stage = $('#loupeStage');
    if (!stage) return;

    /* Rest position, also the no-JS and reduced-motion position. It must sit
       OVER the first line of the headline — parked in white space the loupe
       magnifies nothing and the whole idea is invisible. */
    var restX = 50, restY = 27;
    var x = restX, y = restY, tx = restX, ty = restY;
    var dragging = false, raf = 0, idle = true;

    function radius() {
      var r = stage.getBoundingClientRect();
      /* Width sets the ambition, height sets the limit. Keying off height alone
         made the loupe taller than the headline on a phone; keying off width
         alone let it bleed over the eyebrow on a wide screen. */
      return clamp(Math.min(r.width * 0.22, r.height * 0.6), 52, 150);
    }

    function applyRadius() {
      stage.style.setProperty('--lr', radius() + 'px');
    }

    /* Measure the two optical cuts and scale the corrected layer so it lands
       on the same line length as the uncorrected one. Without this the loupe
       shows displaced glyphs rather than the same glyphs, better drawn. */
    function register() {
      var wrong = $('.cover__line--wrong', stage);
      var right = $('.cover__line--right', stage);
      if (!wrong || !right || !document.createRange) return;
      right.style.setProperty('--fix', '1');
      try {
        var measure = function (el) {
          var r = document.createRange();
          r.selectNodeContents(el);
          return r.getBoundingClientRect().width;
        };
        var a = measure(wrong), b = measure(right);
        if (a > 0 && b > 0) {
          right.style.setProperty('--fix', (a / b).toFixed(4));
        }
      } catch (err) { /* leave --fix at 1 */ }
    }

    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(register);
    }
    window.addEventListener('resize', register, { passive: true });

    function write() {
      stage.style.setProperty('--lx', x.toFixed(2) + '%');
      stage.style.setProperty('--ly', y.toFixed(2) + '%');
    }

    applyRadius();
    write();

    if (reduced) return;

    window.addEventListener('resize', applyRadius, { passive: true });

    function toPct(e) {
      var r = stage.getBoundingClientRect();
      if (!r.width || !r.height) return;
      tx = clamp(((e.clientX - r.left) / r.width) * 100, 0, 100);
      ty = clamp(((e.clientY - r.top) / r.height) * 100, 0, 100);
      idle = false;
    }

    function tick() {
      x = lerp(x, tx, dragging ? 0.35 : 0.12);
      y = lerp(y, ty, dragging ? 0.35 : 0.12);
      write();
      if (Math.abs(x - tx) > 0.05 || Math.abs(y - ty) > 0.05) {
        raf = requestAnimationFrame(tick);
      } else {
        raf = 0;
      }
    }

    function kick() { if (!raf) raf = requestAnimationFrame(tick); }

    stage.addEventListener('pointerdown', function (e) {
      dragging = true;
      if (stage.setPointerCapture) { try { stage.setPointerCapture(e.pointerId); } catch (err) {} }
      toPct(e);
      kick();
    });

    stage.addEventListener('pointermove', function (e) {
      if (!dragging && e.pointerType !== 'mouse') return;
      toPct(e);
      kick();
    });

    function release() {
      if (!dragging && !idle) return;
      dragging = false;
      /* ease back to rest, the way a loupe lifted off the sheet returns */
      tx = restX; ty = restY; idle = true;
      kick();
    }

    stage.addEventListener('pointerup', release);
    stage.addEventListener('pointercancel', release);
    stage.addEventListener('pointerleave', function () { if (!dragging) release(); });
  })();

  /* -------------------------------------------------------------------------
     4. THE EXAMINATION — the dioptre rule becomes the instrument
     The Snellen blur and the rule indicator both derive from ONE value, so
     the chart and the rule can never disagree.
     ---------------------------------------------------------------------- */
  (function examination() {
    var range = $('#examRange');
    var chart = $('#examChart');
    var out = $('#examOut');
    var indicator = $('#examIndicator');
    if (!range || !chart) return;

    function render() {
      var v = parseFloat(range.value);
      var err = Math.abs(v) * 0.9;           /* dioptres -> blur radius in px */
      var pos = ((v + 6) / 9) * 100;          /* -6..+3 mapped onto the rule */

      chart.style.setProperty('--err', err.toFixed(2));
      if (out) out.textContent = fmtD(v) + ' D';
      if (indicator) {
        indicator.style.setProperty('--pos', pos.toFixed(2) + '%');
        indicator.setAttribute('data-reading', fmtD(v) + ' D');
      }
      range.setAttribute('aria-valuetext', fmtD(v) + ' dioptres');
    }

    range.addEventListener('input', render);
    render();
  })();

  /* -------------------------------------------------------------------------
     5. TABLISTS — shared keyboard behaviour for the fitting chart and lens lab
     ---------------------------------------------------------------------- */
  function wireTablist(list, onSelect) {
    if (!list) return;
    var tabs = $$('[role="tab"]', list);
    if (!tabs.length) return;

    function select(tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
      });
      onSelect(tab);
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { select(tab); });
      tab.addEventListener('keydown', function (e) {
        var delta = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (!delta && e.key !== 'Home' && e.key !== 'End') return;
        e.preventDefault();
        var next = e.key === 'Home' ? 0
                 : e.key === 'End' ? tabs.length - 1
                 : (i + delta + tabs.length) % tabs.length;
        tabs[next].focus();
        select(tabs[next]);
      });
    });
  }

  /* -------------------------------------------------------------------------
     6. THE FITTING CHART
     ---------------------------------------------------------------------- */
  (function fitting() {
    var list = $('.fitting__tabs');
    var img = $('#fittingImg');
    var title = $('#fittingTitle');
    var text = $('#fittingText');
    var panel = $('#fitting-panel');
    if (!list || !img || !title || !text) return;

    var advice = {
      round:  ['eyeglasses-black-rectangle', 660, 304, 'Black rectangular acetate eyeglasses',
               'Try angular frames',
               'Rectangular and wayfarer shapes add definition and make a round face look longer and slimmer.'],
      oval:   ['sunglasses-aviator-green', 960, 368, 'Aviator sunglasses with green lenses',
               'Lucky you — almost anything',
               'Balanced proportions suit most styles. Aviators and bold oversized frames look especially good.'],
      square: ['eyeglasses-round-black', 871, 564, 'Round black wire eyeglasses',
               'Go round or oval',
               'Soft, curved frames balance a strong jawline and broad forehead for a friendlier look.'],
      heart:  ['sunglasses-butterfly-brown', 425, 216, 'Brown butterfly sunglasses with teal temples',
               'Light on top, wider below',
               'Cat-eye, rimless or bottom-heavy frames balance a wider forehead and a narrow chin.']
    };

    wireTablist(list, function (tab) {
      var a = advice[tab.dataset.face];
      if (!a) return;
      img.src = 'images/frames/' + a[0] + '.webp';
      img.width = a[1];
      img.height = a[2];
      img.alt = a[3];
      title.textContent = a[4];
      text.textContent = a[5];
      if (panel) panel.setAttribute('aria-labelledby', tab.id);
    });
  })();

  /* -------------------------------------------------------------------------
     7. THE LENS LAB
     ---------------------------------------------------------------------- */
  (function lensLab() {
    var svg = $('#labSvg');
    var stage = $('#labStage');
    if (!svg || !stage) return;

    var R = 165;
    var modes = {
      pol: {
        name: 'Polarised', read: 'Reduced reflections',
        desc: 'Glare bouncing off water, roads and car bonnets is blocked — colours look richer and you can even see beneath the surface of the water.',
        ideal: 'Driving · Beach · Fishing · Travel'
      },
      ar: {
        name: 'Anti-glare', read: 'Halos reduced',
        desc: 'A multi-layer coating stops light bouncing around the lens. Headlights and street lamps stay crisp points instead of blinding halos — and people see your eyes, not reflections, in photographs.',
        ideal: 'Night driving · Screens · Photographs'
      },
      blue: {
        name: 'Blue-cut', read: 'Blue light filtered',
        desc: 'Filters a portion of blue light and may give the view a warmer tint. Ask about the coating specification and whether it suits your needs.',
        ideal: 'Office · Study · Gaming'
      }
    };

    var clipC = $('#labClipC');
    var ring = $('#labRing');
    var scenes = $$('.lab__scene', svg);
    var ui = {
      name: $('#labName'), read: $('#labRead'),
      title: $('#labTitle'), desc: $('#labDesc'), ideal: $('#labIdeal')
    };
    var info = $('#lab-info');

    wireTablist($('.lab__tabs'), function (tab) {
      var m = tab.dataset.mode;
      var d = modes[m];
      if (!d) return;
      scenes.forEach(function (s) { s.classList.toggle('is-on', s.dataset.mode === m); });
      if (ui.name) ui.name.textContent = d.name;
      if (ui.read) ui.read.textContent = d.read;
      if (ui.title) ui.title.textContent = d.name;
      if (ui.desc) ui.desc.textContent = d.desc;
      if (ui.ideal) ui.ideal.textContent = d.ideal;
      if (info) info.setAttribute('aria-labelledby', tab.id);
    });

    if (reduced || !clipC || !ring) return;

    var x = 600, y = 350, tx = x, ty = y, dragging = false, visible = false, raf = 0;
    var pt = svg.createSVGPoint ? svg.createSVGPoint() : null;

    function toSvg(cx, cy) {
      if (!pt || !svg.getScreenCTM) return null;
      var m = svg.getScreenCTM();
      if (!m) return null;
      pt.x = cx; pt.y = cy;
      return pt.matrixTransform(m.inverse());
    }

    function aim(e) {
      var p = toSvg(e.clientX, e.clientY);
      if (!p) return;
      tx = clamp(p.x, R * 0.5, 1200 - R * 0.5);
      ty = clamp(p.y, R * 0.5, 700 - R * 0.5);
      kick();
    }

    function tick() {
      x = lerp(x, tx, 0.16);
      y = lerp(y, ty, 0.16);
      clipC.setAttribute('cx', x.toFixed(1));
      clipC.setAttribute('cy', y.toFixed(1));
      ring.setAttribute('transform', 'translate(' + x.toFixed(1) + ' ' + y.toFixed(1) + ')');
      if (visible && (Math.abs(x - tx) > 0.4 || Math.abs(y - ty) > 0.4)) {
        raf = requestAnimationFrame(tick);
      } else {
        raf = 0;
      }
    }

    function kick() { if (!raf && visible) raf = requestAnimationFrame(tick); }

    stage.addEventListener('pointerdown', function (e) {
      dragging = true;
      if (stage.setPointerCapture) { try { stage.setPointerCapture(e.pointerId); } catch (err) {} }
      aim(e);
    });
    stage.addEventListener('pointermove', function (e) {
      if (dragging || e.pointerType === 'mouse') aim(e);
    });
    var stop = function () { dragging = false; };
    stage.addEventListener('pointerup', stop);
    stage.addEventListener('pointercancel', stop);

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        visible = entries[0].isIntersecting;
        if (visible) kick();
      }).observe(stage);
    } else {
      visible = true;
    }
  })();

  /* -------------------------------------------------------------------------
     8. THE INK SPREADS — one rAF loop for both, idle when off screen
     ---------------------------------------------------------------------- */
  (function spreads() {
    if (reduced) return;

    var xiv = $('#plate-xiv');
    var xv = $('#plate-xv');
    if (!xiv && !xv) return;

    /* --- Plate XIV: scroll progress resolves the blur ------------------- */
    var blurAmt = $('#xivBlurAmt');
    var powerEl = $('#xivPower');
    var clarityEl = $('#xivClarity');
    var captions = xiv ? $$('.spread-scene__caption', xiv) : [];
    var lastIdx = -1;

    function updateXiv() {
      if (!xiv) return;
      var r = xiv.getBoundingClientRect();
      var span = r.height - window.innerHeight;
      var p = clamp(-r.top / (span || 1), 0, 1);

      if (blurAmt) blurAmt.setAttribute('stdDeviation', (14 * (1 - p)).toFixed(2));
      if (powerEl) powerEl.textContent = fmtD(-2.75 * (1 - p));
      if (clarityEl) clarityEl.textContent = String(Math.round(18 + 82 * p));

      var idx = p < 0.34 ? 0 : p < 0.7 ? 1 : 2;
      if (idx !== lastIdx) {
        lastIdx = idx;
        captions.forEach(function (c, i) { c.classList.toggle('is-on', i === idx); });
      }
    }

    /* --- Plate XV: the shades drift, kept clear of the copy card -------- */
    /* Two targets, not one: the clipPath defines where the lens looks, the
       frame draws the shades. The artwork itself never moves. */
    var shadeClip = $('#xvShade');
    var shadeFrame = $('#xvShadeFrame');
    var xvSvg = $('#xvArt');
    /* Park the shades straddling the horizon (y 500 in the viewBox). Glare and
       polarisation only read where there is water and sky to compare. */
    var sx = 1080, sy = 520, stx = sx, sty = sy, touched = false;
    var pt = xvSvg && xvSvg.createSVGPoint ? xvSvg.createSVGPoint() : null;

    function xvToSvg(cx, cy) {
      if (!pt || !xvSvg.getScreenCTM) return null;
      var m = xvSvg.getScreenCTM();
      if (!m) return null;
      pt.x = cx; pt.y = cy;
      return pt.matrixTransform(m.inverse());
    }

    if (xv) {
      var aimXv = function (e) {
        var p = xvToSvg(e.clientX, e.clientY);
        if (!p) return;
        stx = p.x; sty = p.y; touched = true;
      };
      xv.addEventListener('pointermove', aimXv);
      xv.addEventListener('pointerdown', aimXv);
    }

    function updateXv(t) {
      if (!xv || !shadeClip || !shadeFrame) return;
      if (!touched) {
        /* Above 1024px the copy card sits on the left, so the lenses drift
           right of centre. Below that the card moves out of the way and the
           shades can use the middle. Either way, both lenses stay visible —
           hiding one behind the copy would hide the whole point. */
        var sideCard = window.innerWidth > 1024;
        var home = sideCard ? 1080 : 800;
        /* preserveAspectRatio="slice" crops the 1600-unit viewBox hard on a tall
           narrow screen, so the drift has to be measured in units that are
           actually on screen — otherwise the shades wander out of frame. */
        var r = xvSvg ? xvSvg.getBoundingClientRect() : null;
        var visible = r && r.height ? Math.min(1600, 900 * (r.width / r.height)) : 1600;
        var amp = Math.min(sideCard ? 150 : 300, visible * 0.2);
        stx = home + Math.sin(t * 0.00035) * amp;
        sty = 520 + Math.sin(t * 0.0007) * 70;
      }
      var px = sx;
      sx = lerp(sx, stx, 0.08);
      sy = lerp(sy, sty, 0.08);
      var rot = clamp((sx - px) * 0.35, -8, 8);
      var tf = 'translate(' + sx.toFixed(1) + ' ' + sy.toFixed(1) + ') rotate(' + rot.toFixed(2) + ') scale(1.15)';
      shadeClip.setAttribute('transform', tf);
      shadeFrame.setAttribute('transform', tf);
    }

    /* --- the single loop ------------------------------------------------ */
    var active = 0;
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          en.target.dataset.live = en.isIntersecting ? '1' : '';
        });
        active = (xiv && xiv.dataset.live ? 1 : 0) + (xv && xv.dataset.live ? 1 : 0);
        if (active) start();
      });
      if (xiv) io.observe(xiv);
      if (xv) io.observe(xv);
    } else {
      active = 1;
    }

    var running = false;
    function frame(t) {
      if (!active) { running = false; return; }
      if (xiv && xiv.dataset.live) updateXiv();
      if (xv && xv.dataset.live) updateXv(t);
      requestAnimationFrame(frame);
    }
    function start() {
      if (running) return;
      running = true;
      requestAnimationFrame(frame);
    }
    if (active) start();
  })();

  /* -------------------------------------------------------------------------
     9. THE ARCHIVE — filtering and the lightbox
     ---------------------------------------------------------------------- */
  (function archive() {
    var grid = $('#archiveGrid');
    if (!grid) return;

    var items = $$('.archive__item', grid);
    var filters = $$('.archive__filter');
    var count = $('#archiveCount');

    /* Feature sizing is maintained here rather than in :nth-child, because
       filtering with [hidden] does not renumber nth-child — the lead plates
       would stay assigned to hidden items and the visible grid would lose
       its rhythm entirely. */
    function restripe() {
      var shown = items.filter(function (it) { return !it.hidden; });
      items.forEach(function (it) { it.classList.remove('is-lead'); });
      if (shown.length >= 6) {
        shown[0].classList.add('is-lead');
        shown[1].classList.add('is-lead');
      }
      if (count) count.textContent = shown.length + (shown.length === 1 ? ' plate' : ' plates');
    }

    filters.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var want = btn.dataset.filter;
        filters.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        items.forEach(function (it) {
          it.hidden = want !== 'all' && it.dataset.category !== want;
        });
        restripe();
      });
    });

    restripe();

    /* --- the lightbox --------------------------------------------------- */
    var dialog = $('#lightbox');
    var links = $$('[data-plate]', grid);
    if (!dialog || !dialog.showModal || !links.length) return;

    var img = $('#lightboxImg');
    var titleEl = $('#lightboxTitle');
    var kindEl = $('#lightboxKind');
    var posEl = $('#lightboxPos');
    var closeBtn = $('#lightboxClose');
    var prevBtn = $('#lightboxPrev');
    var nextBtn = $('#lightboxNext');

    var active = [];
    var index = 0;
    var opener = null;

    function show() {
      var link = active[index];
      if (!link) return;
      var inner = link.querySelector('img');
      img.src = link.getAttribute('href');
      img.alt = inner ? inner.alt : '';
      if (titleEl) titleEl.textContent = link.dataset.title || '';
      if (kindEl) {
        var card = link.closest('.archive__item');
        kindEl.textContent = card ? card.dataset.category : '';
      }
      if (posEl) posEl.textContent = (index + 1) + ' / ' + active.length;
    }

    function move(delta) {
      index = (index + delta + active.length) % active.length;
      show();
    }

    links.forEach(function (link) {
      link.addEventListener('click', function (e) {
        e.preventDefault();
        opener = link;
        active = links.filter(function (l) {
          var card = l.closest('.archive__item');
          return card && !card.hidden;
        });
        index = active.indexOf(link);
        if (index < 0) index = 0;
        show();
        dialog.showModal();
        document.body.classList.add('is-viewing');
        if (closeBtn) closeBtn.focus();
      });
    });

    if (closeBtn) closeBtn.addEventListener('click', function () { dialog.close(); });
    if (prevBtn) prevBtn.addEventListener('click', function () { move(-1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { move(1); });

    dialog.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); move(-1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); move(1); }
    });

    /* click outside the sheet closes it */
    dialog.addEventListener('click', function (e) {
      if (e.target !== dialog) return;
      var r = dialog.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) {
        dialog.close();
      }
    });

    dialog.addEventListener('close', function () {
      document.body.classList.remove('is-viewing');
      if (opener) opener.focus({ preventScroll: true });
    });
  })();

  /* -------------------------------------------------------------------------
     10. Odds and ends
     ---------------------------------------------------------------------- */
  (function misc() {
    var year = $('#year');
    if (year) year.textContent = String(new Date().getFullYear());

    // Returning to the header should keep the current filter or guide in the URL.
    var backToTop = $('.footer-top');
    if (backToTop) backToTop.addEventListener('click', function (event) {
      if (!location.hash || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      $('.masthead__wordmark').focus({preventScroll: true});
      window.scrollTo({top: 0});
    });

    /* The slip cannot submit. Belt and braces behind the disabled attributes,
       in case a browser extension or autofill re-enables a control. */
    var form = $('#requestForm');
    if (form) {
      form.addEventListener('submit', function (e) { e.preventDefault(); });
    }
  })();

})();
