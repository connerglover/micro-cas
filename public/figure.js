// SPDX-License-Identifier: GPL-2.0-or-later
// The figure at the top of the page: one per class, each with a point or two to pull.
const $ = id => document.getElementById(id);
const still = matchMedia('(prefers-reduced-motion: reduce)');

// the few MathML pieces the figures need
const n = v => `<mn>${v}</mn>`, i = v => `<mi>${v}</mi>`, o = v => `<mo>${v}</mo>`;
const row = (...parts) => `<mrow>${parts.join('')}</mrow>`;
const sup = (a, b) => `<msup>${a}${b}</msup>`, frac = (a, b) => `<mfrac>${a}${b}</mfrac>`, root = a => `<msqrt>${a}</msqrt>`;
const ink = (colour, a) => `<mstyle class="m-${colour}">${a}</mstyle>`;
const ratio = ([a, b]) => b ? frac(n(a), n(b)) : n(a);
const twelfths = t => {
  const d = [1, 2, 3, 4, 6, 12].find(d => t * d % 12 === 0), a = t * d / 12;
  return { d, a, typed: `${a > 1 ? a : ''}pi${d > 1 ? `/${d}` : ''}` };
};

// Every answer below is the one MicroCAS gives to the typed line beside it.
const SINE = {
  1: frac(root(n(6)), n(4)) + o('−') + frac(root(n(2)), n(4)), 2: frac(n(1), n(2)), 3: frac(root(n(2)), n(2)),
  4: frac(root(n(3)), n(2)), 5: frac(root(n(6)), n(4)) + o('+') + frac(root(n(2)), n(4)), 6: n(1),
};
const LENGTH = { 2: ['', 2], 5: ['', 5], 8: [2, 2], 10: ['', 10], 13: ['', 13], 18: [3, 2] };
const AREA = { 1: [1, 24], 2: [1, 3], 3: [9, 8], 4: [8, 3], 5: [125, 24], 6: [9] };
const ROOTS = { 0: [1], 1: [0, 2], 2: 2, 3: 3, 4: [-1, 3] };
const WAYS = [1, 8, 28, 56, 70, 56, 28, 8, 1];

// at: the numbers now; pulls: for each number its name, limits, place, and value under the pointer
const FIGURES = {
  algebra: {
    about: 'A parabola cut by a line at the two answers', at: [3],
    pulls: [{ name: 'Depth of the curve', min: 0, max: 4, upright: true, place: ([d]) => [550, 430 + 85 * d], value: (x, y) => (y - 430) / 85 }],
    paint([d]) {
      const low = 430 + 85 * d, w = 150 * Math.sqrt(d), wide = 150 * Math.sqrt(d + 4.8);
      const bowl = `M${550 - wide} 22Q550 ${2 * low - 22} ${550 + wide} 22`;
      return `<path class="yellow" d="${bowl}z"/><path class="blue" d="M${550 - w} 430Q550 ${430 + 170 * d} ${550 + w} 430z"/>
        <path class="line" d="${bowl}M60 430H1040"/><circle class="red" cx="${550 - w}" cy="430" r="22"/><circle class="red" cx="${550 + w}" cy="430" r="22"/>`;
    },
    say([d]) {
      const c = 1 - d, r = ROOTS[d], x = i('x') + o('=');
      const neg = v => v < 0 ? o('−') + n(-v) : n(v);
      const answers = Array.isArray(r) ? r.map(v => x + neg(v)) : [x + n(1) + o('−') + root(n(r)), x + n(1) + o('+') + root(n(r))];
      const tail = c ? o(c > 0 ? '+' : '−') + n(Math.abs(c)) : '';
      return [`solve(x^2-2x${c > 0 ? '+' : ''}${c || ''}=0,x)`,
        sup(i('x'), n(2)) + o('−') + n(2) + i('x') + tail + o('=') + n(0), o('⇒') + ink('red', row(answers.join(o(','))))];
    },
  },
  geometry: {
    about: 'A right triangle with a square on each side', at: [2, 3],
    pulls: [
      { name: 'Height of the triangle', min: 1, max: 3, upright: true, place: ([a]) => [409, 566 - 94 * a], value: (x, y) => (566 - y) / 94 },
      { name: 'Base of the triangle', min: 1, max: 3, place: ([, b]) => [409 + 94 * b, 566], value: x => (x - 409) / 94 },
    ],
    paint([up, base], [a, b]) {
      const u = up * 94, v = base * 94, label = (x, y, t) => `<text x="${409 + x}" y="${566 + y}">${t}</text>`;
      return `<g transform="translate(409 566)"><path class="blue" d="M0 ${-u}L${v} 0 ${v + u} ${-v} ${u} ${-u - v}z"/><path class="black" d="M0 0V${-u}H${-u}V0z"/>
        <path class="red" d="M0 0H${v}V${v}H0z"/><path class="yellow line" d="M0 0V${-u}L${v} 0z"/></g>
        ${label((u + v) / 2, -(u + v) / 2, a * a + b * b)}${label(-u / 2, -u / 2, a * a)}${label(v / 2, v / 2, b * b)}`;
    },
    say([a, b]) {
      const [times, under] = LENGTH[a * a + b * b];
      return [`sqrt(${a}^2+${b}^2)`, root(row(sup(n(a), n(2)), o('+'), ink('red', sup(n(b), n(2))))) + o('=') + ink('blue', row(times && n(times), root(n(under))))];
    },
  },
  trigonometry: {
    about: 'A circle, an angle in it, and the upright line that is its sine', at: [5],
    pulls: [{ name: 'Angle, in twelfths of pi', min: 1, max: 11, place: ([t]) => [550 + 395 * Math.cos(t * Math.PI / 12), 425 - 395 * Math.sin(t * Math.PI / 12)],
      value: (x, y) => { const t = Math.atan2(425 - y, x - 550) * 12 / Math.PI; return t < -6 ? 11 : t; } }],
    paint([t]) {
      const x = 550 + 395 * Math.cos(t * Math.PI / 12), y = 425 - 395 * Math.sin(t * Math.PI / 12);
      return `<circle class="yellow" cx="550" cy="425" r="395"/><path class="red" d="M550 425H945A395 395 0 0 0 ${x} ${y}z"/>
        <path class="blue" d="M550 425H${x}V${y}z"/><path class="line" d="M155 425H945"/><path class="line sine" d="M${x} 425V${y}"/>`;
    },
    say([t]) {
      const { d, a, typed } = twelfths(t), top = row(a > 1 ? n(a) : '', i('π'));
      return [`sin(${typed})`, i('sin') + '<mspace width=".17em"/>' + frac(top, n(d)) + o('=') + SINE[Math.min(t, 12 - t)]];
    },
  },
  calculus: {
    about: 'The space under the curve x squared, filled as far as the point', at: [4],
    pulls: [{ name: 'End of the interval, in halves', min: 1, max: 6, place: ([h]) => [100 + 150 * h, 800 - 21.5 * h * h], value: x => (x - 100) / 150 }],
    paint([h]) {
      const x = 100 + 150 * h, y = 800 - 21.5 * h * h;
      return `<path class="yellow" d="M100 800Q550 800 1000 26V800z"/><path class="red" d="M100 800Q${100 + 75 * h} 800 ${x} ${y}V800z"/>
        <path class="line" d="M40 800H1060M100 800Q550 800 1000 26M${x} 800V${y}"/>`;
    },
    say([h]) {
      const b = h % 2 ? [h, 2] : [h / 2];
      return [`integrate(x^2,x,0,${b.join('/')})`, `<msubsup>${o('∫')}${n(0)}${ratio(b)}</msubsup>` + sup(i('x'), n(2)) + i('d') + i('x') + o('=') + ink('red', ratio(AREA[h]))];
    },
  },
  probability: {
    about: 'Nine columns: the ways to choose none, one, two and so on up to eight things out of eight', at: [3],
    pulls: [{ name: 'How many to choose out of 8', min: 0, max: 8, place: ([k]) => [110 + 110 * k, 740 - 10 * WAYS[Math.round(k)]], value: x => (x - 110) / 110 }],
    paint([k]) {
      const now = Math.round(k);
      return WAYS.map((w, j) => `<path class="${j === now ? 'red' : j % 2 ? 'blue' : 'yellow'}" d="M${58 + 110 * j} 740v${-10 * w}h104v${10 * w}z"/><text class="under" x="${110 + 110 * j}" y="792">${j}</text>`).join('')
        + '<path class="line" d="M40 740H1060"/>';
    },
    say([k]) {
      return [`nCr(8,${k})`, row(o('('), `<mfrac linethickness="0">${n(8)}${n(k)}</mfrac>`, o(')')) + o('=') + ink('red', n(WAYS[k]))];
    },
  },
};

let figure, shown, frame;
const paint = () => {
  $('shapes').innerHTML = figure.paint(shown, figure.at);
  figure.pulls.forEach((pull, j) => $(`pull-${j}`).setAttribute('transform', `translate(${pull.place(shown)})`));
};

function move(from, ms) {
  cancelAnimationFrame(frame);
  const start = performance.now();
  const step = now => {
    const t = still.matches ? 1 : Math.min(1, Math.max(0, now - start) / ms), k = t === 1 ? 1 : 1 - 2 ** (-10 * t);
    shown = figure.at.map((to, j) => from[j] + (to - from[j]) * k);
    paint();
    if (t < 1) frame = requestAnimationFrame(step);
  };
  step(start);
}

function say() {
  const [typed, ...math] = figure.say(figure.at);
  $('f-typed').textContent = typed;
  $('f-exact').innerHTML = math.map(part => `<math display="block">${part}</math>`).join('');
  figure.pulls.forEach((pull, j) => $(`pull-${j}`).setAttribute('aria-valuenow', figure.at[j]));
  $('pull-0').setAttribute('aria-valuetext', typed);
  $('pull-1').setAttribute('aria-valuetext', typed);
}

function open(name, ms) {
  figure = FIGURES[name];
  $('f-about').textContent = figure.about;
  for (const j of [0, 1]) {
    const pull = figure.pulls[j], point = $(`pull-${j}`);
    point.setAttribute('display', pull ? 'inline' : 'none');
    if (!pull) continue;
    point.setAttribute('aria-label', pull.name);
    point.setAttribute('aria-orientation', pull.upright ? 'vertical' : 'horizontal');
    point.setAttribute('aria-valuemin', pull.min);
    point.setAttribute('aria-valuemax', pull.max);
  }
  say();
  move(figure.pulls.map(pull => pull.min), ms);
}

function choose(j, value) {
  const { min, max } = figure.pulls[j];
  value = Math.max(min, Math.min(max, Math.round(value)));
  if (value === figure.at[j]) return;
  figure.at[j] = value;
  say();
  move(shown, 450);
}

for (const j of [0, 1]) {
  const point = $(`pull-${j}`);
  point.addEventListener('pointerdown', event => point.setPointerCapture(event.pointerId));
  point.addEventListener('pointermove', event => {
    if (!point.hasPointerCapture(event.pointerId)) return;
    const at = new DOMPoint(event.clientX, event.clientY).matrixTransform(point.ownerSVGElement.getScreenCTM().inverse());
    choose(j, figure.pulls[j].value(at.x, at.y));
  });
  point.addEventListener('keydown', event => {
    // the algebra point goes deeper as its number grows, so its arrows follow the eye
    const down = figure === FIGURES.algebra ? 1 : -1;
    const by = { ArrowUp: -down, ArrowRight: 1, ArrowDown: down, ArrowLeft: -1 }[event.key];
    if (!by) return;
    event.preventDefault();
    choose(j, figure.at[j] + by);
  });
}

$('figures').addEventListener('change', event => open(event.target.value, 900));
// a reload may bring back another choice
open(document.querySelector('[name=class]:checked').value, 1400);
