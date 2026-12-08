// Scroll-driven hero: the stage sticks for C.scroll vh while scrolling scrubs
// an image sequence on a canvas, blends the background, and brings in each
// beat's text and line sketches. Settings: hero-config.js.
(function () {
  var C = window.HERO_CONFIG;
  var root = document.documentElement;
  var story = document.getElementById('story');
  var stage = story.querySelector('.stage');
  var img = story.querySelector('.object-img');
  var source = story.querySelector('.object source');
  var canvas = story.querySelector('.object-canvas');
  var ctx = canvas.getContext('2d');
  var beats = Array.prototype.slice.call(story.querySelectorAll('.beat'));
  var finale = story.querySelector('.finale');
  var dialFill = story.querySelector('.dial-fill');
  var dialMarks = story.querySelector('.dial-marks');
  var skyFill = story.querySelector('.sky-fill');
  var sun = story.querySelector('.sun');
  var night = story.querySelector('.night');
  var hint = story.querySelector('.scroll-hint');
  var n = C.frames.count;
  var last = C.scenes.length - 1;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  root.style.setProperty('--wave', C.waveColor);
  root.style.setProperty('--wave-seconds', C.waveSeconds + 's');

  // Clock-style ticks around the score dial
  var ticks = story.querySelector('.dial-ticks');
  for (var t = 0; t < 12; t++) {
    var a = t * Math.PI / 6;
    var line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
    line.setAttribute('x1', 100 + 66 * Math.cos(a)); line.setAttribute('y1', 100 + 66 * Math.sin(a));
    line.setAttribute('x2', 100 + 60 * Math.cos(a)); line.setAttribute('y2', 100 + 60 * Math.sin(a));
    ticks.appendChild(line);
  }

  function frameUrl(dir, i) { return dir + 'f_' + String(i + 1).padStart(4, '0') + '.webp'; }

  function applyScene(s) {
    root.style.setProperty('--bg', s.bg); root.style.setProperty('--ink', s.ink);
    root.style.setProperty('--muted', s.muted); root.style.setProperty('--sketch', s.sketch);
  }

  // ---- Reduced motion, or GSAP failed to load: the last keyframe as a still, all text shown
  if (reduce || !window.gsap || !window.ScrollTrigger) {
    root.classList.add('static');
    applyScene(C.scenes[last]);
    img.src = frameUrl(C.frames.desktop, n - 1);
    if (source) source.srcset = frameUrl(C.frames.mobile, n - 1);
    dialMarks.textContent = C.score.marks;
    dialFill.style.strokeDashoffset = String(1 - C.score.marks / C.score.outOf);
    return;
  }

  gsap.registerPlugin(ScrollTrigger);

  // ---- Frame loading: the first few straight away, the rest in the background
  var sequences = {};
  function sequence(dir) {
    if (sequences[dir]) return sequences[dir];
    var seq = { images: new Array(n), loaded: new Array(n).fill(false) };
    function load(i) {
      return new Promise(function (done) {
        var im = new Image();
        im.decoding = 'async';
        im.onload = function () { seq.loaded[i] = true; done(); };
        im.onerror = done;
        im.src = frameUrl(dir, i);
        seq.images[i] = im;
      });
    }
    var first = [];
    for (var i = 0; i < Math.min(C.frames.eager, n); i++) first.push(load(i));
    seq.ready = Promise.all(first);
    var next = C.frames.eager;
    var idle = window.requestIdleCallback || function (fn) { return setTimeout(fn, 60); };
    function more() {
      if (next >= n) return;
      var batch = [];
      for (var k = 0; k < C.frames.batch && next < n; k++, next++) batch.push(load(next));
      Promise.all(batch).then(function () { idle(more); });
    }
    seq.ready.then(function () { idle(more); });
    sequences[dir] = seq;
    return seq;
  }

  var current = null;      // the sequence in use (desktop or mobile)
  var wanted = 0;          // frame the scroll position asks for
  var drawn = -1;
  var queued = false;

  function nearestLoaded(i) {
    for (var d = 0; d < n; d++) {
      if (i - d >= 0 && current.loaded[i - d]) return i - d;
      if (i + d < n && current.loaded[i + d]) return i + d;
    }
    return -1;
  }

  function sizeCanvas() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var r = canvas.getBoundingClientRect();
    canvas.width = Math.round(r.width * dpr);
    canvas.height = Math.round(r.height * dpr);
    drawn = -1;
    requestDraw();
  }

  function draw() {
    queued = false;
    if (!current) return;
    var i = nearestLoaded(wanted);
    if (i < 0 || i === drawn) return;
    var im = current.images[i];
    var cw = canvas.width, ch = canvas.height;
    var s = Math.min(cw / im.naturalWidth, ch / im.naturalHeight);
    var w = im.naturalWidth * s, h = im.naturalHeight * s;
    ctx.clearRect(0, 0, cw, ch);
    ctx.drawImage(im, (cw - w) / 2, (ch - h) / 2, w, h);
    drawn = i;
    if (!root.classList.contains('canvas-ready')) root.classList.add('canvas-ready');
    if (i !== wanted) setTimeout(requestDraw, 120); // the wanted frame may still be loading
  }

  function requestDraw() { if (!queued) { queued = true; requestAnimationFrame(draw); } }

  window.addEventListener('resize', sizeCanvas);

  // Beat 1's sketches draw themselves on load (there is no scroll yet to drive them)
  function sketchPaths(id) { return story.querySelectorAll('[data-sketch="' + id + '"] path'); }
  function sketchEl(id) { return story.querySelector('[data-sketch="' + id + '"]'); }

  var skyColors = gsap.utils.interpolate(['#9cc9ee', '#f6b07a', '#e9896a', '#46407a', '#232a5c', '#232a5c']);

  // ---- One timeline per screen size; gsap.matchMedia rebuilds it when the size class changes
  var mm = gsap.matchMedia();
  mm.add({ mobile: '(max-width: 767px)', desktop: '(min-width: 768px)' }, function (context) {
    var mobile = context.conditions.mobile;
    story.style.height = (mobile ? C.scroll.mobile : C.scroll.desktop) + 'vh';
    current = sequence(mobile ? C.frames.mobile : C.frames.desktop);
    current.ready.then(sizeCanvas);
    applyScene(C.scenes[0]);

    gsap.set(beats.slice(1), { autoAlpha: 0, y: 40 });
    gsap.set(beats[0], { autoAlpha: 1, y: 0 });
    gsap.set(finale, { autoAlpha: 0 });

    // Beat 1 sketches: time-based draw-in on load
    C.beats[0].sketches.forEach(function (id) {
      gsap.set(sketchEl(id), { autoAlpha: 1 });
      gsap.fromTo(sketchPaths(id), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 1.6, ease: 'power1.inOut', stagger: 0.12, delay: 0.3 });
    });

    var frame = { i: 0 };
    var tl = gsap.timeline({
      defaults: { ease: 'none' },
      scrollTrigger: { trigger: story, start: 'top top', end: 'bottom bottom', scrub: C.scrub, invalidateOnRefresh: true }
    });

    // The image sequence runs across the whole story
    tl.to(frame, { i: n - 1, duration: 1, onUpdate: function () { wanted = Math.round(frame.i); requestDraw(); } }, 0);
    tl.to(hint, { autoAlpha: 0, duration: 0.03 }, 0.01);

    C.beats.forEach(function (b, k) {
      var el = beats[k];
      // background blends into this beat's colours just before it starts
      if (k > 0) {
        var s = C.scenes[k];
        tl.to(root, { '--bg': s.bg, '--ink': s.ink, '--muted': s.muted, '--sketch': s.sketch, duration: 0.06 }, b.start - 0.04);
        tl.fromTo(el, { autoAlpha: 0, y: 40 }, { autoAlpha: 1, y: 0, duration: 0.05, ease: 'power2.out' }, b.start + 0.01);
      }
      if (k < C.beats.length - 1) tl.to(el, { autoAlpha: 0, y: -40, duration: 0.05, ease: 'power2.in' }, b.end - 0.05);

      // line sketches for this beat: draw in at its start, fade before the next
      b.sketches.forEach(function (id) {
        if (k > 0) {
          tl.fromTo(sketchEl(id), { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.01 }, b.start);
          tl.fromTo(sketchPaths(id), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.1, stagger: 0.012 }, b.start + 0.005);
        }
        tl.to(sketchEl(id), { autoAlpha: 0, duration: 0.04 }, b.end - 0.05);
      });
    });

    // Beat 4: score dial fills like a clock; the sky goes from day to night
    var b4 = C.beats[C.beats.length - 1];
    tl.fromTo(finale, { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: 0.05, ease: 'power2.out' }, b4.start + 0.02);
    var score = { v: 0 };
    tl.to(score, { v: 1, duration: 0.14, ease: 'power1.out', onUpdate: function () {
      dialFill.style.strokeDashoffset = String(1 - score.v * C.score.marks / C.score.outOf);
      dialMarks.textContent = Math.round(score.v * C.score.marks);
    } }, b4.start + 0.04);
    var sky = { p: 0 };
    tl.to(sky, { p: 1, duration: b4.end - b4.start - 0.06, onUpdate: function () {
      var ang = Math.PI * (1 - sky.p);            // sun travels the dome from left to right
      skyFill.style.fill = skyColors(sky.p);
      sun.setAttribute('cx', 110 + 82 * Math.cos(ang));
      sun.setAttribute('cy', 110 - 82 * Math.sin(ang) + sky.p * 20);
      sun.style.opacity = String(1 - Math.min(1, Math.max(0, (sky.p - 0.5) / 0.25)));
      night.style.opacity = String(Math.min(1, Math.max(0, (sky.p - 0.55) / 0.3)));
    } }, b4.start + 0.04);

    return function () { story.style.height = ''; };
  });
})();
