// Everything you are likely to tweak by hand lives here: copy, colours,
// timings and the frame sequence. hero-story.js reads this object.
window.HERO_CONFIG = {
  brand: 'IPA Institute',


  // Image sequence drawn on the canvas. Frames are named f_0001.webp, f_0002.webp, ...
  frames: {
    count: 150,                       // how many frames are in each folder
    desktop: 'hero-frames/desktop/',  // 1600 px wide
    mobile: 'hero-frames/mobile/',    // 800 px wide, used under 768 px
    eager: 20,                        // frames loaded straight away; the rest load in the background
    batch: 10                         // background batch size
  },

  // How long the pinned story lasts, in viewport heights.
  scroll: { desktop: 400, mobile: 250 },
  scrub: 0.5,                         // seconds the frame lags behind the scrollbar (smoothing)

  // Background per beat; the page blends between them as you scroll.
  // ink: text colour on that background. sketch: line-drawing colour.
  scenes: [
    // Light app colours only (SuperKalam-style): white into pale IPA blue, no dark scenes.
    { bg: '#ffffff', ink: '#151a3d', muted: '#5b6290', sketch: '#8a93c4' }, // white
    { bg: '#f6f8ff', ink: '#151a3d', muted: '#5b6290', sketch: '#8a93c4' }, // faint blue
    { bg: '#eef2fe', ink: '#151a3d', muted: '#5b6290', sketch: '#7f89c0' }, // pale blue
    { bg: '#e6ecfd', ink: '#151a3d', muted: '#4f5680', sketch: '#7f89c0' }  // IPA tint
  ],
  waveColor: '#2347d6',               // the "poured ink" band along the top (IPA brand blue)
  waveSeconds: 8,                     // one full wave loop

  // Story beats. start and end are fractions of the scroll (0 to 1).
  // sketches: ids of the line drawings that draw in for this beat (see index.html).
  beats: [
    { start: 0.00, end: 0.24, sketches: ['school', 'books'] },
    { start: 0.25, end: 0.49, sketches: ['penstand', 'plane'] },
    { start: 0.50, end: 0.74, sketches: ['lamp', 'clock'] },
    { start: 0.75, end: 1.00, sketches: [] }
  ],
  // The headlines and lines themselves are plain text in index.html, so they
  // stay readable without JavaScript. Edit them there.

  // Beat 4: the score dial fills to this score.
  score: { marks: 7, outOf: 10 }
};
