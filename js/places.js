// The four places the chapters are set in, as plain sums. The sculpting tools and the game both read them, so feet always meet the ground.
// A place says how high it is, where you can walk, and what can change while you play: water that falls, bridges that rise, a garden that wakes.
import { clamp, mix, ss, n2 } from './land.js';
const cap = (c, x, z) => { const dx = c[2] - c[0], dz = c[3] - c[1], L = dx * dx + dz * dz, t = L ? clamp(((x - c[0]) * dx + (z - c[1]) * dz) / L, 0, 1) : 0; return [Math.hypot(x - c[0] - dx * t, z - c[1] - dz * t) - mix(c[4], c[5], t), t] };
// soft capsules [x0,z0, x1,z1, r0,r1, y0,y1, part]. A stretch with a part number only counts once that part is open
class Place {
  constructor(o) { Object.assign(this, o); this.open = []; this.reset() }
  reset() { this.open.length = 0; this.level = this.level0 ?? -99; this.setup?.() }
  can(c) { return c[8] === undefined || this.open[c[8]] }
  walk(x, z) { let d = 1e9; for (const c of this.way) { if (!this.can(c)) continue; const q = cap(c, x, z)[0]; if (q < d) d = q } if (this.holes) for (const [a, b, r] of this.holes) d = Math.max(d, r - Math.hypot(x - a, z - b)); return d }
  // the same, whatever is open: what the ground was shaped to
  full(x, z) { let d = 1e9; for (const c of this.way) { const q = cap(c, x, z)[0]; if (q < d) d = q } return d }
  base(x, z) { let s = 0, w = 0; for (const c of this.way) { const [d, t] = cap(c, x, z), q = Math.max(d, -1) + 1.8, k = 1 / (q * q * q * q); s += k * mix(c[6], c[7], t); w += k } return s / w }
  ground(x, z) { return this.land(x, z) }
  water() { return -99 }
  deep(x, z, y) { const w = this.water(x, z); return w > -90 && w - this.land(x, z) > 1.15 && y < w + .05 ? w : this.fall !== undefined && y < this.fall && this.land(x, z) < this.fall - 9 ? this.fall : null }
  step(p) { return 'earth' }
}
const rough = (x, z, k = 1) => (n2(x * .16, z * .16) * .14 + n2(x * .5, z * .5) * .05) * k;

// ---- Calloway Mill: a drowned village of round stone houses in the rain. The water stands high and comes down as the gates open
export const MILL = { tower: [28, -20, 6.2], wheel: [19.3, -20, 4.3, 1.5], houses: [[-28, -20, 4.3, .4], [-15.5, -29.5, 3.9, 2.1], [-1.5, -34.5, 4.1, 3.9], [30, -2, 4.0, 5.2], [-31, 1, 3.7, 1.3]], dam: { z: 14, x: 17, w: 2.9, y: 1.2 }, gates: [[-24.6, 13.4, 1.571], [24.6, 13.4, -1.571], [-13, -20.9, 3.1416], [9, -47.5, 3.1416]] };
export const mill = new Place({ id: 'mill', name: 'Calloway Mill', level0: .62, sky: 'rain', air: [.05, .10, .014], trail: [[0, 34], [0, 22], [0, 14], [-12, 14], [-20, 13], [-19.5, 7], [-17.5, -3], [-13, -11], [-5, -14], [4, -17], [9, -20], [9, -31], [9, -41]],
  way: [[0, 36, 0, 22, 5, 3.8, 1.7, 1.3], [0, 22, 0, 14, 3.4, 3.2, 1.25, 1.2], [-17, 14, 17, 14, 2.9, 2.9, 1.2, 1.2], [-20, 13, -20, 13, 5.4, 5.4, 1.2, 1.2], [20, 13, 20, 13, 5.4, 5.4, 1.2, 1.2], [-20, 9, -17, -4, 3.3, 3.6, 1.2, -.5, 0], [-13, -12, -13, -12, 9.2, 9.2, -.5, -.5, 0], [-6, -14, 4, -17, 4.6, 5.2, -.5, -1.6, 1], [9, -19, 9, -19, 12.2, 12.2, -1.6, -1.6, 1], [9, -30, 9, -37, 4, 3.6, -1.6, -.5, 2], [9, -41.5, 9, -41.5, 6.4, 6.4, -.5, -.5, 2]],
  shadow: { c: [0, 3, -10], rx: 52, ry: 46, far: 240 },
  land(x, z) { const w = this.full(x, z), b = this.base(x, z); const bx = x / 37, bz = (z + 14) / 37, e = Math.hypot(bx, bz) - 1, south = ss(15.5, 21, z); let low = -2.9 + n2(x * .09, z * .09) * .5 + n2(x * .3, z * .3) * .16; const hill = ss(-.10, .55, e) * (15 + 7 * n2(x * .03 + 4, z * .03) + 3 * n2(x * .09, z * .09)); low = mix(low + hill, Math.max(1.3 + rough(x, z, 2) + Math.max(0, w) * .42, low + hill), south); const paved = Math.abs(z - 14) < 5 || Math.hypot(Math.abs(x) - 20, z - 13) < 7, under = Math.abs(z - 14) < 3.2 && Math.abs(x) < 17.6 || Math.hypot(Math.abs(x) - 20, z - 13) < 5.9; let h = mix(b + rough(x, z, .55) * ss(-6, 0, w) * (paved ? 0 : 1), low, ss(paved ? -.1 : .1, paved ? .55 : 2.6, w)); for (const [a, c, r] of this.houses) { const q = Math.hypot(x - a, z - c); if (q < r + 3) h = mix(Math.max(h, -2.1), h, ss(r + .4, r + 3, q)) } return under ? h - .4 : h },
  houses: MILL.houses, ground(x, z) { const w = this.full(x, z); if (w < .2 && (Math.abs(z - 14) < 3.2 && Math.abs(x) < 18 || Math.hypot(Math.abs(x) - 20, z - 13) < 5.6)) return 1.2; return this.land(x, z) },
  water(x, z) { return this.land(x, z) < this.level + .02 ? this.level : -99 }, step(p) { return p.z > 7 && p.z < 19 ? 'stone' : 'earth' } });

// ---- The Long Span: a bridge nobody finished, strung between two towers over a sea of cloud
export const SPAN = { deck: 3.3, towers: [4, -52], decks: [[37.6, 9.5], [-1.5, -18.5, 0], [-29.5, -46.5, 1]], plats: [[0, 4, 5.8], [0, -24, 6.4], [0, -52, 6.6]], cages: [[8.6, 4], [-9.2, -24], [9.2, -24]], bell: [0, -52] };
export const deckY = z => 1.5 * (1 - ((z + 24) / 62) ** 2);
export const span = new Place({ id: 'span', name: 'The Long Span', sky: 'high', air: [.006, .004, .11], fall: -6, trail: [[0, 44], [0, 34], [0, 20], [0, 4], [0, -10], [0, -24], [0, -38], [0, -52]],
  way: [[0, 44, 0, 44, 9, 9, .2, .2], [0, 36, 0, 8, 3.2, 3.2, .4, 1.2], [0, 4, 0, 4, 5.6, 5.6, 1.2, 1.2], [0, 0, 0, -19, 3.1, 3.1, 1.3, 1.5, 0], [0, -24, 0, -24, 6.2, 6.2, 1.5, 1.5, 0], [0, -29, 0, -47, 3.1, 3.1, 1.5, 1.2, 1], [0, -52, 0, -52, 6.4, 6.4, 1.2, 1.2, 1]],
  shadow: { c: [0, 6, -8], rx: 62, ry: 44, far: 240 },
  land(x, z) { const r = Math.hypot(x * .8, (z - 47) * .9), k = ss(9.6, 14, r + n2(x * .3, z * .3) * 1.4), top = deckY(36) + .05 + rough(x, z, .7) + Math.max(0, z - 47) * .22 + Math.max(0, Math.abs(x) - 7) * .16; const cliff = ss(33, 35.5, z + n2(x * .4, 3) * .9); const l = mix(-60, mix(top, Math.max(top - 4, 6 * ss(8, 18, Math.abs(x)) + (z - 47) * .5), k), cliff); return l },
  ground(x, z) { if (z > 34.6) { const l = this.land(x, z); return l > -20 ? l : Math.abs(x) < SPAN.deck ? deckY(z) : -60 } for (const [a, b, r] of SPAN.plats) if (Math.hypot(x - a, z - b) < r + .15) return this.can([, , , , , , , , b === -24 ? 0 : b === -52 ? 1 : undefined]) ? deckY(z) : -60; if (Math.abs(x) > SPAN.deck + .1) return -60; for (const [a, b, p] of SPAN.decks) if (z < a + 1.2 && z > b - 1.2 && (p === undefined || this.open[p])) return deckY(z); return -60 }, step() { return 'stone' } });

// ---- Lindqvist Glassworks: inside the great brick cone, at night, round a furnace that must not go out
export const CONE = { r: 17.4, furnace: 4.3, kilns: [.785, 2.356, 3.927, 5.498], kr: 16.9 };
export const coneR = y => y < 7 ? mix(18.2, 17.3, ss(0, 7, y)) : mix(17.3, 3.4, Math.pow(clamp((y - 7) / 23, 0, 1), 1.12));
export const cone = new Place({ id: 'cone', name: 'Lindqvist Glassworks', sky: 'kiln', holes: [[0, 0, 4.5]], air: [.075, 0, .006], trail: [[0, 44], [0, 30], [0, 19], [9, 9], [10, -6], [0, -11], [-10, -6], [-9, 9]],
  way: [[0, 45, 0, 18, 3.3, 3.3, 0, 0], [0, 0, 0, 0, CONE.r - .9, CONE.r - .9, 0, 0]], shadow: { c: [0, 8, 8], rx: 34, ry: 30, far: 160 },
  land(x, z) { const w = this.full(x, z); return w > 1.0 ? 34 : w > .75 ? (w - .75) * 136 : 0 }, ground(x, z) { return this.land(x, z) }, step() { return 'stone' } });

// ---- The Finch Garden: a round walled garden on a hill, held under a winter that should have ended
export const GARDEN = { r: 23.5, tree: [0, 0], roots: [[-13, 9.5], [13.4, 7], [-11, -13], [11.5, -12.5]], hedges: [[8.6, .55, 1.15], [8.6, 2.05, 2.75], [8.6, 3.60, 4.25], [8.6, 5.05, 5.75]] };
export const garden = new Place({ id: 'garden', name: 'The Finch Garden', sky: 'frost', holes: [[0, -18.2, 4.0], ...GARDEN.hedges.flatMap(([r, a, b]) => [0, 1, 2, 3, 4, 5].map(i => [Math.cos(mix(a, b, i / 5)) * r, Math.sin(mix(a, b, i / 5)) * r, .5]))], air: [0, .006, .040], trail: [[0, 46], [0, 32], [0, 22], [0, 12], [0, 5.4], [-5.4, 0], [-12.5, 0], [-11, -11], [0, -12.4], [0, -5.4], [5.4, 0], [12.5, 0], [12, 9]],
  way: [[0, 47, 0, 24, 3.4, 3.2, -.9, .1], [0, 0, 0, 0, GARDEN.r - .8, GARDEN.r - .8, .1, .1]], shadow: { c: [0, 4, 6], rx: 44, ry: 38, far: 200 },
  land(x, z) { const r = Math.hypot(x, z), w = this.full(x, z), out = ss(24.6, 27.5, r); let h = this.base(x, z) + rough(x, z, .8); h += 1.0 * ss(6.4, 1.2, r); for (const [a, b] of GARDEN.roots) { const q = Math.hypot(x - a, z - b); h += .45 * ss(3.6, .8, q) } const T = Math.max(0, w - .6); const hills = Math.min(T * .16, 1.2) + ss(3, 34, T) * (11 + 6 * n2(x * .03 + 9, z * .03)) + n2(x * .08, z * .08) * .8 * ss(1, 6, T) - ss(26, 60, z) * 3; return h + hills * out }, step() { return 'earth' } });
export const PLACES = { mill, span, cone, garden };
