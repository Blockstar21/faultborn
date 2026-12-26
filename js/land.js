// The shape of the gorge as plain sums, and the one door through which every other part of the game asks about the ground: when a chapter is set somewhere else (js/places.js), that place answers instead. The sculpting tools and the game both read it, so feet always meet the ground.
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v, mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t) };
const h2 = (i, j) => { let n = Math.imul(i, 374761393) + Math.imul(j, 668265263); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296 };
export const n2 = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return ((h2(i, j) * (1 - u) + h2(i + 1, j) * u) * (1 - v) + (h2(i, j + 1) * (1 - u) + h2(i + 1, j + 1) * u) * v) * 2 - 1 };
export const RIVER_Y = -2.5, POOL_Y = 1.15, HALL = { x: 42, z: -122, r: 17, y: 6 }, POOL = { x: 0, z: -92, r: 19 }, FALL = { x: -2, z: -121 }, BRIDGE = { x0: 9.5, x1: -11, z: -36, w: 2.7 };
// where you can walk: soft capsules strung together. [x0,z0, x1,z1, r0,r1, y0,y1]
export const WAY = [[16, 24, 16, 24, 9, 9, 0, 0], [16, 22, 15.5, 6, 6, 4.6, 0, 0], [15.5, 6, 17, -14, 4.6, 5, 0, 0], [16, -29, 16, -29, 10.5, 10.5, 0, 0], [17, -14, 16, -24, 5, 7, 0, 0], [12, -36, -14, -36, 2.35, 2.35, 0, 0], [-19, -38, -19, -38, 9.5, 9.5, 0, 0], [-20, -44, -21, -58, 6, 4.8, 0, .5], [-21, -58, -15, -76, 4.8, 6, .5, 1], [POOL.x, POOL.z, POOL.x, POOL.z, POOL.r, POOL.r, .95, .95], [14, -98, 32, -113, 5.2, 5.2, 1, 6], [HALL.x, HALL.z, HALL.x, HALL.z, HALL.r, HALL.r, 6, 6]];
const cap = (c, x, z) => { const dx = c[2] - c[0], dz = c[3] - c[1], L = dx * dx + dz * dz, t = L ? clamp(((x - c[0]) * dx + (z - c[1]) * dz) / L, 0, 1) : 0; return [Math.hypot(x - c[0] - dx * t, z - c[1] - dz * t) - mix(c[4], c[5], t), t] };
const onBridge = (x, z) => Math.abs(z - BRIDGE.z) < BRIDGE.w && x < BRIDGE.x0 && x > BRIDGE.x1;
// where the story is just now: null is the gorge
export let AT = null; export const setPlace = p => { AT = p };
export function walk(x, z) { if (AT) return AT.walk(x, z); let d = 1e9; for (const c of WAY) { const q = cap(c, x, z)[0]; if (q < d) d = q } return d }
// push a point back onto the walkable ground; returns how far it was outside
export function keep(p, r = .4) { const d = walk(p.x, p.z) + r; if (d <= 0) return 0; const e = .05, gx = walk(p.x + e, p.z) - walk(p.x - e, p.z), gz = walk(p.x, p.z + e) - walk(p.x, p.z - e), l = Math.hypot(gx, gz) || 1; p.x -= gx / l * d; p.z -= gz / l * d; return d }
export const riverX = z => 3.2 * Math.sin(z * .045 + .6) * ss(-20, 20, Math.abs(z + 36)) - 1.0, riverW = z => 5.4 + 1.2 * Math.sin(z * .07);
export const river = (x, z) => AT ? 99 : z < -73.5 ? 9 + (-73.5 - z) * .4 : Math.abs(x - riverX(z)) - riverW(z);
// the level of the path itself, blended where stretches meet
function base(x, z) { let s = 0, w = 0; for (let i = 0; i < WAY.length; i++) { if (i === 5) continue; const c = WAY[i], [d, t] = cap(c, x, z); const q = Math.max(d, -1) + 1.8, k = 1 / (q * q * q * q); s += k * mix(c[6], c[7], t); w += k } return s / w }
export const fallD = (x, z) => AT ? 99 : Math.hypot(x - FALL.x, (z - FALL.z + 5) * .9) - 8.5; // the plunge pool
export function land(x, z) { if (AT) return AT.land(x, z); const w = walk(x, z); let b = base(x, z); const hall = Math.hypot(x - HALL.x, z - HALL.z); const pd = Math.hypot(x - POOL.x, z - POOL.z); if (hall < HALL.r + 3) b = mix(HALL.y - .12, b, ss(HALL.r, HALL.r + 3, hall));
  const rough = n2(x * .16, z * .16) * .16 + n2(x * .5, z * .5) * .05; let h = b + rough * ss(-8, 1, w) * (hall < HALL.r ? 0 : 1);
  // the pool: ankle deep where you fight, with dry shelves of stone standing out of it
  if (pd < POOL.r + 3) { const shelf = ss(.18, .42, n2(x * .13 + 5, z * .13)) * .42; h = mix(.93 + n2(x * .3, z * .3) * .05 + shelf + ss(12, 19, pd) * .30, h, ss(POOL.r - 1.5, POOL.r + 3, pd)) }
  const r = river(x, z), up = ss(1.0, 9, r); const T = Math.max(0, w - .8); const cl = (T < 1.4 ? T * T * .30 : .6 + (T - 1.4) * .85) * .55; const big = 24 + 9 * n2(x * .021 + 3, z * .021) + 6 * n2(x * .06, z * .06 + 9), k = ss(1.5, 11, T + n2(x * .11, z * .11) * 2.0); let c = cl * (1 - k * .5) + big * k; c += ss(9, 40, T) * (15 + 10 * n2(x * .03, z * .03 + 40)); const step = n2(x * .05 + 11, z * .05) * 2 + c / 5.2, fr = step - Math.floor(step); c += (ss(.25, .75, fr) - fr) * 3.4 * k; c *= ss(44, 26, z + (x - 10) * .12) * (1 - .62 * Math.exp(-((x - 46) ** 2 + (z + 88) ** 2) / 700)); h += c * up; if (z > 34) h -= (z - 34) * .35;
  // the river bed and its banks
  if (r < 5 && z > -80) { const bed = RIVER_Y - 1.5 + n2(x * .3, z * .3) * .25, t = ss(-2.4, 3.4, r + n2(x * .35, z * .35) * .7); h = mix(bed, h, t) } if (z > -80 && z < -70 && Math.abs(x) < 9) h = mix(h, Math.min(h, mix(.72, RIVER_Y - 1, ss(-75.5, -72.5, z))), ss(9, 5, Math.abs(x)));
  const f = fallD(x, z); if (f < 3) h = mix(-2.2, h, ss(-3.5, 2.6, f)); const lip = Math.abs(x - FALL.x); if (z < FALL.z - 1 && lip < 9) h = mix(Math.min(h, 25.5), h, ss(3.2, 9, lip)); return h }
export const bridgeY = x => .10 + .85 * (1 - ((x + .75) / 11.5) ** 2);
export function steps(x, z) { if (AT) return null; const c = WAY[10], [d, t] = cap(c, x, z); if (d > .2) return null; const N = 20, v = t * N, i = Math.floor(v); return 1.1 + (i + ss(.86, 1, v - i)) / N * 4.92 }
// what feet stand on
export function ground(x, z) { if (AT) return AT.ground(x, z); if (Math.abs(z - BRIDGE.z) < BRIDGE.w + .35 && x < BRIDGE.x0 + 2.2 && x > BRIDGE.x1 - 2.2) return Math.max(bridgeY(x), x > BRIDGE.x0 || x < BRIDGE.x1 ? land(x, z) : -9); if (Math.hypot(x - HALL.x, z - HALL.z) < HALL.r + .6) return HALL.y; const s = steps(x, z); if (s !== null && s < 6) return Math.max(s, .9); return land(x, z) }
// somewhere a body or a barrel is lost for good: the river, deep flood water, or the drop under a bridge. Gives the height it goes in at
export const deep = (x, z, y) => AT ? AT.deep(x, z, y) : water(x, z) < -2 && y < RIVER_Y + .1 ? RIVER_Y : null;
export const water = (x, z) => AT ? AT.water(x, z) : fallD(x, z) < 1 || Math.hypot(x - POOL.x, z - POOL.z) < POOL.r + 4 ? POOL_Y : z > -76 && river(x, z) < 3 ? RIVER_Y : -99;
