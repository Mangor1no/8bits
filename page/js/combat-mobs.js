// Keeper of the Light preview page: the shadow folk, the people whom the Night has taken: how they move and strike.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// All of them are drawn by hand and smaller than Lio (art/src/handdrawn/shades), and each kind fights in its own way: `fight` in shadows.json, written with its drawings, so that the page and the game (folk.gd) read the
// same numbers. A move is a row of beats. A beat first tells: its wind-up is drawn (wind), and red on the floor shows what will be hit. Then it does it (does), with its drawings (play):
//   strike  whoever is in the red is hit; it goes so many px on with it (go)      leap    it flies to the red (air ms, up px high) and strikes as it lands
//   dive    it runs along under the floor till it is under him (speed)            guard   it comes at him behind its shield: from the front next to nothing gets through
//   throws  it lets go of what it has (what: how that looks in the air), which flies to the red by itself (air, up) and smashes there; again: how often it goes on from there, and how. slow: whoever is caught in it can hardly walk for so
//           many ms (a Step frees him, and so does a blow on who threw it); haul: and is pulled in, [ms after the throw, how much of the way] each time
//   walks   the ground goes up in n places in a row (shape: row), one after the other, `late` ms apart      runs    it runs the whole lane in so many ms (run), and hits whom it passes; trail: an effect that goes with it
//   hunts   it runs at him with a ring round it, as far as it will reach          bursts  it blows up where it is and is gone with it; foes: what that does to the others      rests   it does nothing: now is the time
//   shoots  something flies along each of the red lanes (v px/s) and hits whom it passes: what (its picture) or bolt (an arrow); back: at the end it hangs there for so many ms and comes home, and hits again
//   rolls   rings run out from it, n of them, `gap` ms apart, each in so many ms (roll): whoever a ring runs over is hit; inside the first of them (first) one is safe
// Of a strike: fast (whoever of them is near enough hears it, and is faster for so many ms). Of a rain (walks): round (so far round him they come down), after (ms: the first of them), falls (what one sees coming).
// Where a disc lies (at): so many px before it, on Lio ('lio'), or where he will be when it lands if he runs on as he does ('lead'). last (of a kind, not of a beat): struck down first, what it carried goes up after so many ms.
// Of any beat: hidden (it is still under the floor as it tells), stays (what it leaves there hurts whoever steps in it), steady (no blow breaks it off), fx: an effect with directions hangs round it, any other lies on the red.
const MB_RISES = 620, MB_AFTER = 240;                // ms: it comes up out of the ground; they begin one after the other, so far apart
const MB_FLINCH = { most: 2, within: 1300, braced: 1500, rest: 380 };       // a blow breaks what it is about to do; two of them in so many ms, and it is braced against the next ones for so long
const MB_ROOM = 10, MB_ARM = 0.85, MB_LEADS = 60;    // px between two of them; nearer to him than so much of its reach, it steps back; px: so far ahead of him they aim at the most
const mbFolk = kind => !!SHADOW_FIGHT[kind]?.folk;
const mbQuick = e => (e.fastUntil ?? 0) > cb.g ? 1.35 : 1;                   // (who hears the drum)
const mbTurn = (e, h) => { e.aim = angTo(e, h); e.face = uv(e.aim); };
function mbLearn() {                                 // what shadows.json says of them (main)
  for (const [k, S] of Object.entries(SHADOWS)) {
    if (S.fight) SHADOW_FIGHT[k] = { ...S.fight, arch: S.fight.role, folk: true };
    if (S.name && SHADOW_FIGHT[k]) SHADOW_FIGHT[k].name = S.name;                                  // (one name for it everywhere: art/src/builders/tags.py)
  }
}
const mbSheet = e => SHADOWS[e.shadow].looks?.[e.id % SHADOWS[e.shadow].looks.length] ?? SHADOWS[e.shadow].sheet;                     // not all of a kind look alike
const mbLooks = b => [b.fx, b.what, b.trail, b.falls, b.stays?.fx, b.fast?.fx, ...(b.again ?? []).map(n => n.fx)].flat();
function mbNeeds(e) {                                // its pictures and those of its blows, or the first of each would go by unseen
  const S = SHADOWS[e.shadow], beats = mbF(e).moves.flatMap(m => m.beats), fx = [mbF(e).rises ?? 'mob-rise', 'mob-hit', mbF(e).ends ?? 'mob-burn', mbF(e).last?.fx, ...beats.flatMap(mbLooks), ...(beats.some(b => b.does === 'guard') ? ['mob-clang'] : [])];
  return [mbSheet(e), ...Object.values(S.anims).map(a => a[3]), ...fx.flatMap(n => Object.values(VFX[n]?.sheets ?? {}).filter(Boolean).map(FX))].filter(Boolean).map(img);
}

// ---- what is red on the floor
function mbFan(x, y, aim, r, half) {
  const [ux, uy] = uv(aim), deg = Math.atan2(uy / LC_LEAN, ux) * 180 / Math.PI;
  return avMark([x - r, y - r * LC_LEAN, x + r, y + r * LC_LEAN], (px, py) => { const d = lcFar(x, y, px, py); return d <= r && (d <= 9 || Math.abs(angDiff(Math.atan2((py - y) / LC_LEAN, px - x) * 180 / Math.PI, deg)) <= half); }, (px, py, k) => lcFar(x, y, px, py) <= r * k);
}
function mbWay(e, ang, px) {                         // so far it can go that way before something is in it
  const [ux, uy] = uv(ang); let d = 0;
  while (d < px && !blocked(e.x + ux * (d + 2), e.y + uy * (d + 2), 2)) d += 2;
  return Math.min(d, px);
}
function mbSpot(x, y) { return [bdHeld(x, CB.L + 14, CB.R - 14), bdHeld(y, CB.TOP + 18, CB.H - 10)]; }
function mbAimed(a) {                                // where he is, or (lead) where he will be
  const h = cb.hero, [mx, my] = a.b.at === 'lead' ? cb.move : [0, 0], px = Math.min(MB_LEADS, 0.064 * (Math.max(0, a.hit - cb.g) + (a.b.air ?? 0))); return [h.x + mx * px, h.y + my * px];
}
function mbMany(parts, k) {                          // several marks that are one; k(i): how much later than the whole that one is full
  return { parts, landed: null, holds: (x, y) => parts.some(p => p.holds(x, y)), draw: c => { for (const p of parts) p.draw(c); }, get fill() { return parts[0]?.fill ?? 0; }, set fill(f) { parts.forEach((p, i) => { p.fill = f * k(i); }); } };
}
function mbBands(x, y, ends, r) {                    // broad lines from one place to several, with one edge round them all
  const to = ends.map(([gx, gy]) => { const dx = gx - x, dy = (gy - y) / LC_LEAN; return [dx, dy, Math.hypot(dx, dy) || 1]; }), xs = [x, ...ends.map(g => g[0])], ys = [y, ...ends.map(g => g[1])];
  const on = (px, py, k) => { const qx = px - x, qy = (py - y) / LC_LEAN; return to.some(([dx, dy, len]) => { const s = (qx * dx + qy * dy) / len; return s >= 0 && s <= len * k && Math.abs(qx * dy - qy * dx) / len <= r; }); };
  return avMark([Math.min(...xs) - r, Math.min(...ys) - r, Math.max(...xs) + r, Math.max(...ys) + r], (px, py) => on(px, py, 1), on);
}
function mbRound(e, r) {                             // a ring that goes with it
  const M = avDisc(120, 152, r); return { landed: null, fill: 0, holds: (x, y) => lcFar(e.x, e.y, x, y) <= r, draw(c) { c.save(); c.translate(Math.round(e.x) - 120, Math.round(e.y) - 152); M.draw(c); c.restore(); } };
}
function mbMarks(e, a) {                             // where this beat will strike, as it stands and looks now
  const b = a.b, h = cb.hero, [ux, uy] = uv(a.ang), go = mbWay(e, a.ang, Math.min(b.go ?? 0, Math.max(0, dist(e, h) - 15))), x = e.x + ux * go, y = e.y + uy * go; let m = null;
  a.to = [x, y];
  if (b.shape === 'fan') m = mbFan(x, y, a.ang, b.r, b.half);
  else if (b.shape === 'disc') {
    a.spot = typeof b.at === 'string' ? mbSpot(...mbAimed(a)) : b.at ? mbSpot(x + ux * b.at, y + uy * b.at * 0.8) : [x, y];
    m = avDisc(...a.spot, b.r); if (b.does === 'leap') { const [lx, ly] = uv(angTo(e, { x: a.spot[0], y: a.spot[1] })), s = b.short ?? 11; a.to = [a.spot[0] - lx * s, a.spot[1] - ly * s * 0.8]; }          // (beside him, on its own side)
  } else if (b.shape === 'lane') { const n = mbWay(e, a.ang, b.len); if (b.go === undefined) a.to = [e.x + ux * n, e.y + uy * n]; m = avLane(e.x, e.y, e.x + ux * n, e.y + uy * n, b.w); }          // (go: only so far with it; else it runs all of it)
  else if (b.shape === 'row') { const far = mbWay(e, a.ang, b.first + b.step * (b.n - 1)), row = []; for (let d = b.first; d <= far + 4 || !row.length; d += b.step) row.push(Object.assign(avDisc(e.x + ux * d, e.y + uy * d, b.r), { x: e.x + ux * d, y: e.y + uy * d })); m = mbMany(row, i => b.tell / (b.tell + i * b.late)); }
  else if (b.shape === 'lanes') {
    const ends = []; for (let i = 0; i < b.n; i++) { const g = a.ang + (i - (b.n - 1) / 2) * b.spread, n = mbWay(e, g, b.len), [vx, vy] = uv(g); ends.push([e.x + vx * n, e.y + vy * n, g]); }
    m = Object.assign(mbBands(e.x, e.y, ends, b.w), { ends });
  } else if (b.shape === 'cross') {                   // two lines that cross each other there
    const [sx, sy] = a.spot = mbSpot(...mbAimed(a)), arm = k => { const [vx, vy] = uv(b.turn + 90 * k), g = Math.atan2(vy * LC_LEAN, vx) * 180 / Math.PI, n = mbWay({ x: sx, y: sy }, g, b.len * Math.hypot(vx, vy * LC_LEAN)), [ux, uy] = uv(g); return [sx + ux * n, sy + uy * n]; };
    m = mbBands(sx, sy, [0, 1, 2, 3].map(arm), b.w);
  } else if (b.shape === 'ring') { const from = b.first - b.w; m = avMark([x - b.r, y - b.r * LC_LEAN, x + b.r, y + b.r * LC_LEAN], (px, py) => { const d = lcFar(x, y, px, py); return d >= from && d <= b.r; }, (px, py, k) => lcFar(x, y, px, py) >= b.r - (b.r - from) * k); }
  else if (b.shape === 'rain') {                      // the first on him, the others round him, in no order
    a.scatter ??= [[0, 0], ...Array.from({ length: b.n - 1 }, (_, i) => { const [ux, uy] = uv(a.g0 % 360 + (i * 360 + 90 * Math.random()) / (b.n - 1)), d = b.round * (1 - 0.25 * Math.random()); return [ux * d, uy * d * LC_LEAN]; }).sort(() => Math.random() - 0.5)];
    const [sx, sy] = mbAimed(a); m = mbMany(a.scatter.map(([dx, dy]) => { const [px, py] = mbSpot(sx + dx, sy + dy); return Object.assign(avDisc(px, py, b.r), { x: px, y: py }); }), i => b.tell / (b.tell + b.after + i * b.late));
  }
  if (m) m.fill = a.mark?.fill ?? 0;
  a.mark = m; a.looked = [e.x, e.y, a.ang, ...mbAimed(a)];
}

// ---- a move, beat by beat
function mbBegin(e, m) { cb.mbNext = cb.g + MB_AFTER; e.act = { kind: 'folk', A: null, m, i: 0, name: m.name }; e.cd[m.id] = cb.g + rnd(...m.every) * (e.elite ? 0.7 : 1); mbBeat(e, e.act); }
function mbBeat(e, a) {
  const b = a.b = a.m.beats[a.i];
  Object.assign(a, { g0: cb.g, hit: cb.g + b.tell / mbQuick(e) * (e.elite ? 0.85 : 1), end: Infinity, did: false, mark: null, scatter: null, struck: false, ang: angTo(e, cb.hero) }); e.away = !!b.hidden;
  mbMarks(e, a);
}
function mbDrops(e) { e.act = null; e.away = false; e.guardUntil = 0; }      // (what is in the air then falls: mbStep)
function mbOver(e, a) {                              // on to the next beat, or it gets its breath
  if (a.i + 1 < a.m.beats.length) { a.i++; mbBeat(e, a); return; }
  mbDrops(e); e.nextSwing = cb.g + rnd(...mbF(e).rest) / mbQuick(e);
}
const mbF = e => SHADOW_FIGHT[e.shadow];
function mbAct(e, a, step) {
  const b = a.b, h = cb.hero;
  if (cb.g < a.hit) {                                // it draws back; until shortly before the blow it goes on turning to him
    const left = a.hit - cb.g, [x, y, ang, hx, hy] = a.looked;
    if (left > (b.lock ?? 170)) { const to = angTo(e, h), [nx, ny] = mbAimed(a); if (Math.abs(angDiff(to, ang)) > 4 || Math.hypot(e.x - x, e.y - y) > 2 || typeof b.at === 'string' && Math.hypot(nx - hx, ny - hy) > 2) { a.ang = to; mbMarks(e, a); } }
    e.aim = a.ang; e.face = uv(a.ang);
    if (a.mark) a.mark.fill = (cb.g - a.g0) / (a.hit + (b.air ?? 0) - a.g0);
    return;
  }
  e.aim = a.ang; e.face = uv(a.ang);
  if (!a.did) { a.did = true; a.from = [e.x, e.y]; a.end = a.hit + b.ms; MB_DOES[b.does].begins?.(e, a, b); }
  MB_DOES[b.does].goes?.(e, a, b, step);
  if (cb.g >= a.end) mbOver(e, a);
}
// Lio in what it hits: a Step through it dodges; else he is thrown so far (push below 0: he is pulled)
function mbHits(e, holds, what, b, x = e.x, y = e.y) {
  const h = cb.hero; if (!cbStrikeHero(e, holds, what, b.dmg)) return false;
  if (h.hurtAt !== cb.g) return true;
  cbVfx('mob-hit', h.x, h.y - 13, { foot: h.y + 1 }); h.inv = Math.max(h.inv, cb.g + 260);
  cb.stopUntil = Math.max(cb.stopUntil, cb.real + 45);
  if (b.push && !cb.titan) { const ang = Math.atan2(h.y - y || 0.01, h.x - x || 0.01) * 180 / Math.PI + (b.push < 0 ? 180 : 0); h.knock = { ang, v: Math.abs(b.push) * 1.5, ms: 150, until: cb.g + 150 }; }
  return true;
}
function mbFx(b, a, x, y) { for (const n of [b.fx ?? []].flat()) if (VFX[n]?.dirs) cbVfx(n, ...a.to, { dir: dir8(a.ang), air: !b.flat }); else cbVfx(n, x, y); }
const mbShake = b => { if (b.shake) cb.shake = { from: cb.real, ms: 130 + b.shake * 30, amp: b.shake }; };
function mbStrikes(e, a, b) {                        // here it lands: what is red is hit
  const [x, y] = b.shape === 'disc' || b.shape === 'cross' ? a.spot : a.to; a.mark.landed = cb.g;
  mbFx(b, a, x, y); mbShake(b); mbHits(e, a.mark.holds, a.m.name, b, a.from[0], a.from[1]); if (b.stays) mbStays(e, a, b.stays, x, y);
  if (b.fast) for (const o of alive()) if (o !== e && mbFolk(o.shadow) && lcFar(e.x, e.y, o.x, o.y) <= b.fast.r) Object.assign(o, { fastUntil: cb.g + b.fast.ms, fastFx: b.fast.fx });
}
const MB_HAULS = 34;                                  // px: so near to him
const mbNetted = h => cb.g < (h.slowed?.until ?? 0) && cb.lastStep < h.slowed.from;                 // he can hardly walk: combat-loop.js
function mbThrows(e, a, b) {                         // it flies, smashes where the red is, and goes on from there if it still can
  const what = a.m.name, V = VFX[b.what], lead = a.hit - a.g0, [x0, y0] = [e.x + uv(a.ang)[0] * 6, e.y + uv(a.ang)[1] * 4], way = uv(angTo({ x: x0, y: y0 }, { x: a.spot[0], y: a.spot[1] })); let all = lead + b.air;
  const hops = [{ ...b, to: a.spot, mark: a.mark, from: [x0, y0], high: b.high ?? 22, whole: all }]; a.mark = null;
  for (const n of b.again ?? []) { const p = hops[hops.length - 1].to, to = mbSpot(p[0] + way[0] * n.on, p[1] + way[1] * n.on * 0.8); all += n.air; hops.push({ push: b.push, ...n, to, mark: avDisc(...to, n.r), from: p, high: 0, whole: all }); }
  let ms = 0, i = 0, since = 0, X = x0, Y = y0, Z = 0, lies = null, caught = null;
  const free = () => { caught = null; cb.hero.slowed = null; };
  const o = bdAdd({ ground: true, x: x0, y: y0, until: Infinity,
    update(step) {
      ms += step; const H = hops[i]; for (const n of hops) if (n.mark.landed === null) n.mark.fill = (lead + ms) / n.whole;
      if (H) {
        const k = Math.min(1, (ms - since) / H.air); X = H.from[0] + (H.to[0] - H.from[0]) * k; Y = H.from[1] + (H.to[1] - H.from[1]) * k; Z = H.high * (1 - k) + 4 * H.up * k * (1 - k);
        if (k >= 1) {
          const h = cb.hero; H.mark.landed = cb.g; since = ms; i++; mbShake(H); mbHits(e, H.mark.holds, what, H, ...H.from); for (const n of [H.fx].flat()) lies = cbVfx(n, ...H.to); if (H.stays) mbStays(e, a, H.stays, ...H.to);
          if (H.slow && h.hurtAt === cb.g) { h.slowed = { from: cb.g, until: cb.g + H.slow }; caught = { x: lies.x - h.x, y: lies.y - h.y, haul: [...(H.haul ?? [])] }; }
        }
      }
      if (caught) {                                  // what it is caught in goes with him, till he is free
        const h = cb.hero; if (!mbNetted(h) || e.act !== a) free();
        else { lies.x = h.x + caught.x; lies.y = h.y + caught.y; if (ms >= caught.haul[0]?.[0]) { const [, k] = caught.haul.shift(); if (!cb.titan) h.knock = { ang: angTo(h, e), v: bdHeld((dist(h, e) - MB_HAULS) * k, 0, 52) * 1.5, ms: 170, until: cb.g + 170 }; } }
      }
      if (i >= hops.length && !caught && ms > since + 70) o.until = cb.g;
    },
    draw(ctx) { for (const n of hops) n.mark.draw(ctx); },
    drawList() {
      const out = [], S = SHADOWS[e.shadow], f = Math.min(S.anims[b.play][1] - 1, Math.floor((cb.g - a.hit) / S.anims[b.play][2])), at = S.holds?.[b.play];
      if (at && e.act === a && a.b === b && (i < hops.length || caught)) { const [hx, hy] = at[Math.max(0, S.dirs.indexOf(dir8(e.aim)))][f], q = i < hops.length ? [X, Y - Z] : [lies.x + Math.sign(e.x - lies.x) * 24, lies.y + Math.sign(e.y - lies.y) * 8]; out.push({ y: Math.max(e.y, q[1]) + 0.1, draw: c => mbRope(c, e.x + hx, e.y + hy, ...q) }); }
      if (i < hops.length) out.push({ y: Y, draw: c => { groundShadow(c, X, Y, b.shade ?? 6, (b.shade ?? 6) * 0.4); const k = Math.floor(ms * V.fps / 1000); for (const l of ['back', 'front']) vfxFrame(c, b.what, l, V.loop ? k : Math.min(k, V.frames - 1), null, X, Y - Z); } });
      return out;
    } });
}
function mbWalks(e, a, b) {                          // one place after the other, by itself, away from it
  const row = a.mark.parts, lead = a.hit - a.g0, from = b.shape === 'rain' ? null : [e.x, e.y], what = a.m.name, after = b.after ?? 0, F = VFX[b.falls], early = F ? F.frames * 1000 / F.fps : 0; let ms = 0, i = 0, j = 0, had = false; a.mark = null;
  const o = bdAdd({ ground: true, x: e.x, y: e.y, until: Infinity, draw(c) { for (const m of row) m.draw(c); }, update(step) {
    ms += step; row.forEach((m, k) => { if (m.landed === null) m.fill = (lead + ms) / (lead + after + k * b.late); });
    while (F && j < row.length && ms >= after + j * b.late - early) { cbVfx(b.falls, row[j].x, row[j].y); j++; }
    while (i < row.length && ms >= after + i * b.late) { const m = row[i++]; m.landed = cb.g; mbFx(b, a, m.x, m.y); mbShake(b); if (!had) had = mbHits(e, m.holds, what, b, ...(from ?? [m.x, m.y])) && cb.hero.hurtAt === cb.g; }
    if (i >= row.length && cb.g - row[i - 1].landed > 70) o.until = cb.g;
  } });
}
const MB_ARROW = [[-6, 'i'], [-5, 'i'], [-4, 't'], [-3, 'z'], [-2, 'z'], [-1, 'z'], [0, 'z'], [1, 'z'], [2, 'z'], [3, 'z'], [4, 'p'], [5, 'p']], MB_TONES = { i: '#f1e8da', t: '#d5524b', z: '#c8955e', p: '#e6eefa' };
function mbArrow(ctx, x, y, ang) {                   // an arrow in the air, whichever way it flies: pixel by pixel, a dark line round it, and the air behind it
  const [ux, uy] = uv(ang), at = d => [Math.round(x + ux * d), Math.round(y + uy * d)], px = (X, Y, c) => { ctx.fillStyle = c; ctx.fillRect(X, Y, 1, 1); };
  for (let d = 8; d < 30; d += d < 18 ? 2 : 4) px(...at(-d), '#d6b8ff');
  for (const [d] of MB_ARROW) { const [X, Y] = at(d); ctx.fillStyle = '#160e22'; ctx.fillRect(X - 1, Y, 3, 1); ctx.fillRect(X, Y - 1, 1, 3); }
  for (const [d, c] of MB_ARROW) px(...at(d), MB_TONES[c]);
  const s = Math.abs(ux) > Math.abs(uy) ? [0, 1] : [1, 0]; for (const k of [1, -1]) { const [X, Y] = at(-6); px(X + s[0] * k, Y + s[1] * k, '#f1e8da'); }
}
function mbShoots(e, a, b) {                         // each flies along its own lane; at the end of it it sticks in the ground, or comes home
  const M = a.mark, V = VFX[b.what], what = a.m.name, x0 = e.x, y0 = e.y, high = b.high ?? 12; let ms = 0; a.mark = null; M.fill = 1;
  const all = M.ends.map(([x, y, g]) => ({ x, y, g, way: Math.max(8, Math.hypot(x - x0, y - y0)), X: x0, Y: y0, leg: 0, had: false, gone: false }));
  const o = bdAdd({ ground: true, x: x0, y: y0, until: Infinity, draw: c => M.draw(c),
    update(step) {
      ms += step;
      for (const p of all) if (!p.gone) {
        const out = p.way / b.v * 1000, home = ms - out - (b.back ?? 0), leg = ms < out ? 0 : home < 0 ? 1 : 2; if (leg !== p.leg) { p.leg = leg; p.had = false; if (leg === 1 && b.back) for (const n of [b.fx ?? []].flat()) cbVfx(n, p.x, p.y); }
        const k = !b.back ? Math.min(1, ms / out) : leg === 0 ? 1 - (1 - ms / out) ** 1.6 : leg === 1 ? 1 : Math.max(0, 1 - (home / out) ** 1.6), [ux, uy] = uv(p.g + (leg === 2 ? 180 : 0));
        p.X = x0 + (p.x - x0) * k; p.Y = y0 + (p.y - y0) * k;
        if (leg !== 1 && !p.had) p.had = mbHits(e, (x, y) => M.holds(x, y) && lcFar(p.X, p.Y, x, y) <= b.w, what, b, p.X - ux * 24, p.Y - uy * 24);
        if (b.back ? leg === 2 && k <= 0 : k >= 1) { p.gone = true; if (!b.back) for (const n of [b.fx ?? []].flat()) cbVfx(n, p.X, p.Y, { dir: dir8(p.g) }); }
      }
      if (all.every(p => p.gone)) o.until = cb.g;
    },
    drawList: () => all.filter(p => !p.gone).map((p, i) => ({ y: p.Y + 0.1, draw: c => {
      groundShadow(c, p.X, p.Y, 4, 2); if (b.bolt) { mbArrow(c, p.X, p.Y - high, p.g); return; }
      for (const l of ['back', 'front']) vfxFrame(c, b.what, l, Math.floor((ms + i * 90) * V.fps / 1000), null, p.X, p.Y - high);
    } })) });
}
function mbRolls(e, a, b) {                          // whom does one of its rings run over?
  const h = cb.hero, d = lcFar(e.x, e.y, h.x, h.y), at = i => (cb.g - a.hit - i * b.gap) / b.roll;
  for (let i = 0; i < b.n; i++) { const k = at(i), R = b.first + (b.r - b.first) * k; if (k >= 0 && k <= 1 && !a.rolled[i] && Math.abs(d - R) <= b.w) a.rolled[i] = mbHits(e, (x, y) => a.mark.holds(x, y) && Math.abs(lcFar(e.x, e.y, x, y) - R) <= b.w, a.m.name, b); }
  if (at(b.n - 1) > 1) a.mark = null;
}
function mbBlasts(e, what, b, x, y) { for (const o of alive()) if (o !== e && !o.boss && lcFar(x, y, o.x, o.y) <= b.r + o.r) cbHit(o, { what, dmg: b.foes, tier: 'heavy', el: 'ember', src: [x, y] }); }          // (it is no friend of theirs)
function mbLast(e, L) {                              // it is down, and what it carried lies there: that goes up a moment later
  const x = e.x, y = e.y, died = e.diedAt, m = avDisc(x, y, L.r), what = 'What it dropped'; let ms = 0;
  const o = bdAdd({ ground: true, x, y, until: Infinity, draw: c => m.draw(c), update(step) {
    ms += step; if (m.landed !== null) { if (cb.g - m.landed > 70) o.until = cb.g; return; }
    m.fill = ms / L.ms; if (ms < L.ms) return;
    m.landed = cb.g; if (e.diedAt === died) e.burst = true; cbVfx(L.fx, x, y); mbShake(L); mbHits(e, m.holds, what, L, x, y); mbBlasts(e, what, L, x, y);
  } });
}
function mbRope(ctx, x0, y0, x1, y1) {               // a line that hangs a little
  const n = Math.max(2, Math.round(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0))));
  for (const [dy, tone] of [[1, '#2a2234'], [0, '#bfb3b5']]) { ctx.fillStyle = tone; for (let i = 0; i <= n; i++) { const k = i / n; ctx.fillRect(Math.round(x0 + (x1 - x0) * k), Math.round(y0 + (y1 - y0) * k + 16 * k * (1 - k) * Math.min(1, n / 60)) + dy, 1, 1); } }
}
function mbStays(e, a, S, x, y) {                    // and this stays there for a while, and hurts whoever steps in it
  const holds = (px, py) => lcFar(x, y, px, py) <= S.r, what = a.m.name; let next = cb.g + 600; cbVfx(S.fx, x, y);
  bdAdd({ ground: true, x, y, until: cb.g + S.ms, update() { if (cb.g >= next && holds(cb.hero.x, cb.hero.y)) { next = cb.g + 700; cbStrikeHero(e, holds, what, S.dmg); } } });
}
const MB_DOES = {
  strike: {
    begins(e, a, b) { e.away = false; mbStrikes(e, a, b); },
    goes(e, a) { mbSlides(e, a, 100); },
  },
  leap: {
    goes(e, a, b) {
      if (a.struck) return;
      const k = Math.min(1, (cb.g - a.hit) / b.air), [x, y] = a.to; e.x = a.from[0] + (x - a.from[0]) * k; e.y = a.from[1] + (y - a.from[1]) * k; e.mbUp = 4 * b.up * k * (1 - k); a.mark.fill = (cb.g - a.g0) / (a.hit + b.air - a.g0);
      if (k >= 1) { a.struck = true; mbStrikes(e, a, b); }
    },
  },
  throws: { begins: mbThrows },
  walks: { begins: mbWalks },
  shoots: { begins: mbShoots },
  rolls: {
    begins(e, a, b) { a.rolled = []; a.mark.fill = 1; for (let i = 0; i < b.n; i++) cbVfx(b.fx, e.x, e.y, { delay: i * b.gap }); mbShake(b); },
    goes(e, a, b) { if (a.mark) mbRolls(e, a, b); },
  },
  rests: {},
  runs: {
    begins(e, a, b) { a.slid = 0; a.mark.fill = 1; a.trail = b.trail ? cbVfx(b.trail, e.x, e.y, { air: true, dir: dir8(a.ang) }) : null; },
    goes(e, a, b) {
      if (a.slid >= 1) return;
      const [x, y] = a.from, [gx, gy] = a.to, k = a.slid = Math.min(1, (cb.g - a.hit) / Math.max(150, b.run * Math.hypot(gx - x, gy - y) / b.len)), q = 1 - (1 - k) ** 1.4;
      cbClampMove(e, x + (gx - x) * q, y + (gy - y) * q, (px, py) => blockedFor(e, px, py)); if (a.trail) { a.trail.x = e.x; a.trail.y = a.trail.foot = e.y; }
      if (!a.struck) a.struck = mbHits(e, (px, py) => a.mark.holds(px, py) && lcFar(e.x, e.y, px, py) <= b.w + 5, a.m.name, b);
      if (k >= 1) { a.mark = null; mbShake(b); }
    },
  },
  hunts: {
    begins(e, a, b) { a.mark = mbRound(e, b.r); },
    goes(e, a, b, step) { if (mbComes(e, a, b, step)) a.end = cb.g; },          // (and if it never gets there, it goes up all the same)
  },
  bursts: { begins(e, a, b) { mbStrikes(e, a, b); mbBlasts(e, a.m.name, b, e.x, e.y); e.burst = true; cbKill(e, {}); } },
  dive: {
    begins(e) { e.away = true; },                    // nobody can strike it there
    goes(e, a, b, step) {
      const h = cb.hero, d = Math.hypot(h.x - e.x, h.y - e.y), v = b.speed * Math.min(1, 0.3 + (cb.g - a.hit) / 250) * step / 1000; if (d < 5) { a.end = cb.g; return; }
      a.ang = angTo(e, h); cbClampMove(e, e.x + (h.x - e.x) / d * Math.min(v, d), e.y + (h.y - e.y) / d * Math.min(v, d), (x, y) => blockedFor(e, x, y));
    },
  },
  guard: {
    goes(e, a, b, step) { e.guardUntil = a.end; if (mbComes(e, a, b, step)) a.end = cb.g; else if (cb.g >= a.end) a.i = a.m.beats.length; },          // (it never got to him)
  },
};
function mbComes(e, a, b, step) {                    // it comes at him, and turns only so fast: its back is open to who gets round it. Is it there?
  const h = cb.hero, turn = angDiff(angTo(e, h), a.ang), most = b.turns * step / 1000, d = lcFar(e.x, e.y, h.x, h.y);
  a.ang += Math.max(-most, Math.min(most, turn)); if (d <= b.until && Math.abs(turn) < 50) return true;
  if (d > b.until && cb.g < a.end) { const [ux, uy] = uv(a.ang), v = b.speed * mbQuick(e) * (cb.g < e.slowUntil ? 0.5 : 1) * step / 1000; e.moving = true; cbClampMove(e, e.x + ux * v, e.y + uy * v, (x, y) => blockedFor(e, x, y)); }
  return false;
}
function mbClangs(e, src, h) {                       // a blow on its shield (cbHit)
  const [ux, uy] = uv(angTo(e, src)); cbVfx('mob-clang', e.x + ux * 8, e.y - 11 + uy * 5, { foot: e.y + 2 }); h.tier = 'light'; h.kb = h.stun = 0; h.still = true;
}
function mbSlides(e, a, ms) {                        // it goes on with its blow: fast, then braking
  const k = Math.min(1, (cb.g - a.hit) / ms), q = 1 - (1 - k) * (1 - k);
  if ((a.slid ?? -1) >= 1 && k >= 1) return; a.slid = k;
  cbClampMove(e, a.from[0] + (a.to[0] - a.from[0]) * q, a.from[1] + (a.to[1] - a.from[1]) * q, (x, y) => blockedFor(e, x, y));
}

// ---- how it gets there
function mbApart(e, step) {                          // no two of them stand on one spot, nor on him
  let x = 0, y = 0; const v = 0.045 * step;
  for (const o of alive()) if (o !== e && o.shadow && !SHADOW_FIGHT[o.shadow].fly) { const dx = e.x - o.x, dy = (e.y - o.y) / LC_LEAN, d = Math.hypot(dx, dy) || 1, r = e.r + o.r + MB_ROOM; if (d < r) { x += (dx || (e.id < o.id ? -1 : 1)) / d; y += dy / d; } }
  const h = cb.hero, d = lcFar(h.x, h.y, e.x, e.y); if (d < 12) { x += (e.x - h.x || 0.5) / (d || 1); y += (e.y - h.y) / LC_LEAN / (d || 1); }
  if (x || y) cbClampMove(e, e.x + x * v, e.y + y * v * LC_LEAN, (px, py) => blockedFor(e, px, py));
}
function mbStep(e, step) {
  const F = mbF(e), h = cb.hero, a = e.act; e.backs = false;
  if (cb.g < e.fastUntil && cb.g >= (e.fastShown ?? 0)) { e.fastShown = cb.g + 460; e.fastBeat = cbVfx(e.fastFx, e.x, e.y); }
  if (e.fastBeat) { e.fastBeat.x = e.x; e.fastBeat.y = e.fastBeat.foot = e.y; }          // (one sees who has heard the drum)
  if (cb.g < e.rises) { mbTurn(e, h); return; }
  if (e.mbUp && !a) e.mbUp = Math.max(0, e.mbUp - 0.2 * step);                   // struck out of the air
  if (!e.away && !e.mbUp) mbApart(e, step);
  const last = e.hits.length ? e.hits[e.hits.length - 1] : -1e9;
  if (a) {
    if (last > (a.felt ?? a.g0) && cb.g < a.hit + (a.b.air ?? 0) && !F.big && !e.elite && !(e.braced > cb.g) && !a.b.steady) {        // a blow breaks it off
      a.felt = last; e.flinched = (e.flinched ?? []).filter(t => cb.g - t < MB_FLINCH.within).concat(cb.g);
      if (e.flinched.length > MB_FLINCH.most) { e.braced = cb.g + MB_FLINCH.braced; e.flinched = []; } else { mbDrops(e); e.nextSwing = cb.g + MB_FLINCH.rest; return; }
    }
    mbAct(e, a, step); return;
  }
  if (cb.g - last < 200 && !F.big) return;           // it reels
  const taunted = e.tauntTo && cb.g < e.tauntUntil && !(e.tauntTo.done || e.tauntTo.until <= cb.g), to = taunted ? e.tauntTo : h, d = lcFar(e.x, e.y, to.x, to.y), quick = mbQuick(e);
  if (cbFoesSwing() && !taunted && e.token && cb.g >= e.nextSwing && cb.g >= (cb.mbNext ?? 0)) {
    const m = F.moves.find(m => cb.g >= (e.cd[m.id] ?? 0) && d <= m.far && d >= (m.near ?? 0) && !(m.when && !MB_WHEN[m.when](e)));
    if (m) { mbBegin(e, m); return; }
  }
  const v = F.speed * quick;
  if (F.keep) {                                      // who fights from afar keeps so far from him, and goes round him meanwhile
    const [near, far] = F.keep, away = angTo(to, e);
    if (d < near) { const [ux, uy] = uv(away + e.orbit * 30); cbShadowMove(e, e.x + ux * 20, e.y + uy * 20, v, step); }
    else if (d > far) cbShadowMove(e, to.x, to.y, v, step);
    else { const [ox, oy] = uv(away + e.orbit * 14), R = (near + far) / 2; if (blocked(to.x + ox * R, to.y + oy * R, 4)) e.orbit = -e.orbit; cbShadowMove(e, to.x + ox * R, to.y + oy * R, v * 0.6, step); }
    return;
  }
  if (!e.token && !taunted) {                        // not its turn: round him, at a distance
    const [ox, oy] = uv(angTo(to, e) + e.orbit * 22), R = T(3.2); cbShadowMove(e, to.x + ox * R, to.y + oy * R * 0.8, v * 0.65, step); return;
  }
  const reach = Math.max(12, Math.min(...F.moves.filter(m => !m.every[1] || !m.near).map(m => m.far)) - 7);
  if (d > reach) { cbShadowMove(e, to.x, to.y, v, step); return; }
  if (d < reach * MB_ARM) { const [ux, uy] = uv(angTo(to, e)); cbShadowMove(e, e.x + ux * 20, e.y + uy * 20, v * 0.7, step); e.backs = true; }          // its eyes stay on him
  mbTurn(e, to);
}
const MB_WHEN = {};

// ---- which of its drawings is up: [action, drawing, the way it looks, so far off the ground, so deep in it (0 to 1)]
function mbShow(e, t) {
  const A = SHADOWS[e.shadow].anims, a = e.act, n = k => A[k][1], at = (k, ms) => Math.max(0, Math.floor(ms / A[k][2]));
  if (e.dead) return ['death', Math.min(n('death') - 1, at('death', t - e.diedAt - 60)), e.aim, Math.max(0, e.mbUp - 0.2 * Math.max(0, t - e.diedAt - 60)), 0];
  if (t < e.rises) { const k = Math.max(0, Math.min(1, (e.rises - 120 - t) / (MB_RISES - 220))), from = mbF(e).lands; return from ? ['walk', at('walk', t) % n('walk'), e.aim, k * k * from, 0] : ['idle', 0, e.aim, 0, k]; }          // (a goose comes down out of the air)
  if (a && a.b) {
    const b = a.b, before = a.m.beats[a.i - 1];
    if (t < a.hit) return b.wind ? [b.wind, b.winds ? at(b.wind, t - a.g0) % n(b.wind) : Math.min(n(b.wind) - 1, at(b.wind, t - a.g0)), a.ang, 0, 0] : before ? [before.play, n(before.play) - 1, a.ang, 0, 0] : ['idle', at('idle', t) % n('idle'), a.ang, 0, 0];
    const f = at(b.play, t - a.hit); return [b.play, b.loop ? f % n(b.play) : Math.min(n(b.play) - 1, f), a.ang, e.mbUp, 0];
  }
  if (a && a.kind === 'herd') return t < a.hit ? ['run_windup', Math.min(n('run_windup') - 1, at('run_windup', t - a.g0)), a.ang, 0, 0] : ['run', at('run', t - a.hit) % n('run'), a.ang, 0, 0];          // (the Bramblebeast's: cbHerd)
  const hurt = e.hits.length ? t - e.hits[e.hits.length - 1] : 1e9;
  if (hurt < n('hurt') * A.hurt[2]) return ['hurt', at('hurt', hurt), e.aim, e.mbUp, 0];
  const k = e.moving ? 'walk' : 'idle', f = at(k, t * (e.moving ? mbQuick(e) : 1) + e.seed) % n(k); return [k, e.moving && e.backs ? n(k) - 1 - f : f, e.aim, 0, 0];
}
function mbShade([long, wide], deg) {                // the shadow of a long body: as broad as it is long from the side, and the other way round from ahead
  const a = Math.round(deg / 45) * Math.PI / 4, c = Math.abs(Math.cos(a)), s = Math.abs(Math.sin(a)); return [Math.round(Math.hypot(long * c, wide * s)), Math.round(0.35 * Math.hypot(wide * c, long * s) + 0.6)];
}
const MB_LIES = 900, MB_BLINKS = 480;                // ms: what it was lies there; then it blinks out
function mbGone(e) { if (e.burst) return true; const A = SHADOWS[e.shadow].anims.death, k = cb.g - e.diedAt - 60 - A[1] * A[2] - MB_LIES; return k > MB_BLINKS || k > 0 && Math.floor(k / 60) % 2 === 0; }
function mbFalls(e) { e.away = false; e.guardUntil = 0; if (e.burst) return; cbVfx(mbF(e).ends ?? 'mob-burn', e.x, e.y, {}); if (mbF(e).last) mbLast(e, mbF(e).last); }                    // (cbKill)
function mbRises(e, late) { e.rises = cb.g + late + MB_RISES; e.born = cb.g + late; e.nextSwing = Math.max(e.nextSwing, e.rises + 300); cbVfx(mbF(e).rises ?? 'mob-rise', e.x, e.y, { delay: late }); }
