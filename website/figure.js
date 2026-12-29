// SPDX-License-Identifier: GPL-2.0-or-later
// The figure at the top of the page: a right triangle whose two free points can be pulled.
const $ = id => document.getElementById(id);
const U = 100, MIN = 1, MAX = 3;
// a^2+b^2 -> what MicroCAS answers to sqrt(a^2+b^2): [before the root, under it]
const EXACT = { 2: ['', 2], 5: ['', 5], 8: [2, 2], 10: ['', 10], 13: ['', 13], 18: [3, 2] };
const still = matchMedia('(prefers-reduced-motion: reduce)');
const set = { up: 2, base: 3 };
let shown = { ...set }, frame;

function draw({ up, base }) {
  const a = up * U, b = base * U;
  $('tri').setAttribute('d', `M0 0V${-a}L${b} 0z`);
  $('sq-base').setAttribute('d', `M0 0H${b}V${b}H0z`);
  $('sq-up').setAttribute('d', `M0 0V${-a}H${-a}V0z`);
  $('sq-hyp').setAttribute('d', `M0 ${-a}L${b} 0 ${b + a} ${-b} ${a} ${-a - b}z`);
  $('pull-up').setAttribute('transform', `translate(0 ${-a})`);
  $('pull-base').setAttribute('transform', `translate(${b} 0)`);
  for (const [id, x, y] of [['n-up', -a / 2, -a / 2], ['n-base', b / 2, b / 2], ['n-hyp', (a + b) / 2, -(a + b) / 2]]) {
    $(id).setAttribute('x', x);
    $(id).setAttribute('y', y);
  }
}

function move(from, ms) {
  cancelAnimationFrame(frame);
  if (still.matches) return draw(shown = { ...set });
  const start = performance.now();
  const step = now => {
    const t = Math.min(1, (now - start) / ms), k = t === 1 ? 1 : 1 - 2 ** (-10 * t);
    shown = { up: from.up + (set.up - from.up) * k, base: from.base + (set.base - from.base) * k };
    draw(shown);
    if (t < 1) frame = requestAnimationFrame(step);
  };
  frame = requestAnimationFrame(step);
}

function choose(name, value) {
  value = Math.max(MIN, Math.min(MAX, Math.round(value)));
  if (value === set[name]) return;
  set[name] = value;
  const { up, base } = set, sum = up * up + base * base, [times, under] = EXACT[sum];
  $('n-up').textContent = up * up;
  $('n-base').textContent = base * base;
  $('n-hyp').textContent = sum;
  $('f-typed').textContent = `sqrt(${up}^2+${base}^2)`;
  const root = document.createElement('span');
  root.className = 'root';
  root.innerHTML = `<span class="vh">√</span>${under}`;
  $('f-exact').replaceChildren(String(times), root);
  $(`pull-${name}`).setAttribute('aria-valuenow', value);
  move(shown, 450);
}

for (const name of ['up', 'base']) {
  const point = $(`pull-${name}`);
  point.addEventListener('pointerdown', event => point.setPointerCapture(event.pointerId));
  point.addEventListener('pointermove', event => {
    if (!point.hasPointerCapture(event.pointerId)) return;
    const at = new DOMPoint(event.clientX, event.clientY).matrixTransform(point.ownerSVGElement.getScreenCTM().inverse());
    choose(name, (name === 'up' ? -at.y : at.x) / U);
  });
  point.addEventListener('keydown', event => {
    const by = { ArrowUp: 1, ArrowRight: 1, ArrowDown: -1, ArrowLeft: -1 }[event.key];
    if (!by) return;
    event.preventDefault();
    choose(name, set[name] + by);
  });
}

move({ up: 0.4, base: 0.4 }, 1400);
