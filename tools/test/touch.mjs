// Every way a phone can lose the moment a thumb lifts. After each one the hero must stand still, and the next touch must work.
import { app, run, tap, cv, W, H } from './play.mjs'; const g = app.game, I = app.input, L = I.L; let bad = 0; const ok = (n, v, x = '') => { console.log((v ? 'pass ' : 'FAIL ') + n, x); if (!v) bad++ };
// events travel up from what was touched to the page, as in a browser
const send = (t, type, o, up = true) => { const e = { type, target: t, preventDefault() { }, stopPropagation() { }, ...o }; if (t) t.dispatchEvent(e); if (up && t !== globalThis) globalThis.dispatchEvent(e) };
const live = new Map(); let id = 100; const list = () => [...live.values()].map(q => ({ identifier: q.id, clientX: q.x, clientY: q.y }));
const ptr = (type, q, o = {}) => ({ pointerId: q.id, clientX: q.x, clientY: q.y, pointerType: 'touch', button: 0, buttons: /up|cancel/.test(type) ? 0 : 1, isPrimary: !!q.first, ...o });
const down = (x, y) => { const q = { id: ++id, x, y, first: !live.size }; live.set(q.id, q); send(cv, 'pointerdown', ptr('down', q)); send(cv, 'touchstart', { touches: list() }); return q };
const move = (q, x, y) => { q.x = x; q.y = y; send(cv, 'pointermove', ptr('move', q)); send(cv, 'touchmove', { touches: list() }) };
const lift = (q, how = 'normal') => { live.delete(q.id); if (how === 'normal') { send(cv, 'pointerup', ptr('up', q)); send(cv, 'touchend', { touches: list() }) } if (how === 'cancel') { send(cv, 'pointercancel', ptr('cancel', q)); send(cv, 'touchcancel', { touches: list() }) } if (how === 'elsewhere') send(null, 'pointerup', ptr('up', q)); if (how === 'touch only') send(cv, 'touchend', { touches: list() }); if (how === 'capture') send(cv, 'lostpointercapture', ptr('up', q)) };
const S = I.home, RX = W * .6, RY = H * .45, P = () => g.player; g.ally = h => { h.want.set(0, 0, 0); h.act.bolt = h.act.grab = h.act.guard = h.act.burst = false };
const fresh = () => { app.start('practice'); run(.1); for (const f of [...g.foes]) f.remove(); g.foes.length = 0; I.T.clear(); I.reset(); live.clear(); P().pos.set(16, 0, -25); g.yaw = Math.PI; g.pitch = -.05; run(.3) };
const left = () => { const q = down(S.x, S.y); move(q, S.x - 25, S.y); move(q, S.x - 45, S.y); run(.3); return q };
const drift = (t = .8) => { run(.5); const a = P().pos.clone(); run(t); return P().pos.distanceTo(a) }; const still = n => { const d = drift(); ok(n, d < .05, d.toFixed(2) + ' m') };
const T = (n, f) => { fresh(); try { f(n) } catch (e) { ok(n, false, e.message) } };
const goes = (n, q) => { P().pos.set(16, 0, -25); const d = drift(.4); ok(n, d > .8, d.toFixed(2) + ' m'); return q }; const hide = v => { document.hidden = v; document.visibilityState = v ? 'hidden' : 'visible'; document.dispatchEvent({ type: 'visibilitychange' }) };
T('a normal lift stops the hero', n => { const q = goes('the stick walks left', left()); lift(q); still(n) });
T('the phone cancels the touch', n => { lift(left(), 'cancel'); still(n) });
T('away to another app and back, lift never reported', n => { const q = left(); hide(true); live.delete(q.id); run(.2); hide(false); if (app.ui.cur) app.resume(); still(n); const z = goes('  and the next thumb steers again', left()); lift(z); still('  and lets go again') });
T('the page loses focus, lift never reported', n => { const q = left(); live.delete(q.id); send(globalThis, 'blur', {}); still(n) });
T('the lift lands on something else', n => { lift(left(), 'elsewhere'); still(n) });
T('only the plain touch lift arrives', n => { lift(left(), 'touch only'); still(n) });
T('the browser takes the touch away', n => { lift(left(), 'capture'); still(n) });
T('sound start fails as the thumb lifts', n => { const q = left(), w = app.wake; app.wake = () => { throw Error('sound') }; try { lift(q) } catch (e) { } app.wake = w; still(n) });
T('lift lost while the other thumb looks', n => { const q = left(), r = down(RX, RY); live.delete(q.id); move(r, RX + 4, RY); still(n); ok('  the look thumb is kept', [...I.T.values()].some(t => t.k === 'look')); const z = goes('  a new thumb steers at once', left()); lift(z); lift(r); still('  and lets go') });
T('nothing at all is reported, then one tap', n => { const q = left(); live.delete(q.id); const r = down(RX, RY); lift(r); still(n) });
T('nothing at all is reported, then a new thumb', n => { const q = left(); live.delete(q.id); const z = down(S.x, S.y); send(cv, 'pointermove', ptr('move', z, { clientX: S.x, clientY: S.y - 45 })); z.y = S.y - 45; run(.5); const a = P().pos.clone(); run(.5); ok(n + ' goes where the new thumb points', Math.abs(P().pos.x - a.x) < .2 && P().pos.distanceTo(a) > .8, (P().pos.x - a.x).toFixed(2)); lift(z); still('  and lets go') });
T('pause with the thumb held, lift lost, resume', n => { const q = left(); app.pause(); run(.1); live.delete(q.id); app.resume(); still(n) });
T('thumb held through a restart keeps steering', n => { const q = left(); app.start('practice'); run(.3); for (const f of [...g.foes]) f.remove(); g.foes.length = 0; move(q, S.x - 46, S.y); move(q, S.x - 80, S.y); goes(n, q); lift(q); still('  and lets go') });
for (const b of ['bolt', 'grab', 'guard']) for (const how of ['touch only', 'elsewhere', 'capture', 'away', 'tap']) T(b + ' button, ' + how, n => { const q = down(L[b].x, L[b].y); run(.3); const held = I.I[b]; if (how === 'away') { hide(true); live.delete(q.id); hide(false); if (app.ui.cur) app.resume() } else if (how === 'tap') { live.delete(q.id); lift(down(RX, RY)) } else lift(q, how); run(.2); ok(n, held && !I.I[b]) });
T('both thumbs and a strike together', n => { const q = left(), r = down(L.bolt.x, L.bolt.y); move(q, S.x - 47, S.y); const y0 = g.yaw; for (let i = 1; i < 9; i++) { move(r, L.bolt.x - i * 5, L.bolt.y); run(1 / 60) } ok(n, I.I.bolt && I.I.mx < -.5 && Math.abs(g.yaw - y0) > .1, I.I.mx.toFixed(2)); lift(r); run(.1); ok('  letting go of strike keeps the stick', !I.I.bolt && I.I.mx < -.5); lift(q); still('  and the stick lets go') });
T('a held thumb is not dropped', n => { const q = left(); for (let i = 0; i < 5; i++) { const r = down(RX, RY); move(r, RX + 5, RY); lift(r); run(.3) } P().pos.set(16, 0, -25); run(.2); ok(n, I.I.mx < -.5, I.I.mx.toFixed(2)); lift(q); still('  and lets go') });
T('a second finger on the left does not steal the stick for good', n => { const q = left(), r = down(S.x + 30, S.y + 10); run(.1); lift(r); move(q, S.x - 46, S.y); run(.1); ok(n, I.I.mx < -.5, I.I.mx.toFixed(2)); lift(q); still('  and lets go') });
T('a cancelled touch does not press a menu button', n => { app.pause(); run(.1); const b = app.ui.items[0], q = down(b.x + b.w / 2, b.y + b.h / 2); lift(q, 'cancel'); run(.1); ok(n, app.ui.cur === 'pause', app.ui.cur) });
T('turning the phone', n => { const q = left(); live.delete(q.id); globalThis.dispatchEvent({ type: 'orientationchange' }); still(n) });
console.log(bad ? bad + ' failed' : 'all passed'); process.exit(bad ? 1 : 0)
