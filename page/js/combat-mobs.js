// Keeper of the Light preview page: the shadow folk, the people whom the Night has taken: how they move and strike.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// All of them are drawn by hand and smaller than Lio (art/src/handdrawn/shades), and each kind fights in its own way: `fight` in shadows.json, written with its drawings, so that the page and the game (folk.gd) read the
// same numbers. A move is a row of beats. A beat first tells: its wind-up is drawn (wind), and red on the floor shows what will be hit. Then it does it (does), with its drawings (play):
//   strike  whoever is in the red is hit; it goes so many px on with it (go)      leap    it flies to the red (air ms, up px high) and strikes as it lands
//   dive    it runs along under the floor till it is under him (speed)            guard   it comes at him behind its shield: from the front next to nothing gets through
//   throws  it lets go of what it has (what: how that looks in the air), which flies to the red by itself (air, up) and smashes there; again: how often it goes on from there, and how. slow: whoever is caught in it can hardly walk for so
//           many ms (a Step frees him, and so does a blow on who threw it); haul: and is pulled in, [ms after the throw, how much of the way] each time
// Of any beat: hidden (it is still under the floor as it tells), stays (what it leaves there hurts whoever steps in it), steady (no blow breaks it off), fx: an effect with directions hangs round it, any other lies on the red.
const MB_RISES = 620, MB_AFTER = 240;                // ms: it comes up out of the ground; they begin one after the other, so far apart
const MB_FLINCH = { most: 2, within: 1300, braced: 1500, rest: 380 };       // a blow breaks what it is about to do; two of them in so many ms, and it is braced against the next ones for so long
const MB_ROOM = 10, MB_ARM = 0.85;                   // px between two of them; nearer to him than so much of its reach, it steps back
const mbFolk = kind => !!SHADOW_FIGHT[kind]?.folk;
const mbQuick = e => (e.fastUntil ?? 0) > cb.g ? 1.35 : 1;                   // (who hears the drum)
const mbTurn = (e, h) => { e.aim = angTo(e, h); e.face = uv(e.aim); };
function mbLearn() {                                 // what shadows.json says of them (main)
  for (const [k, S] of Object.entries(SHADOWS)) if (S.fight) SHADOW_FIGHT[k] = { ...S.fight, arch: S.fight.role, folk: true };
}
const mbSheet = e => SHADOWS[e.shadow].looks?.[e.id % SHADOWS[e.shadow].looks.length] ?? SHADOWS[e.shadow].sheet;                     // not all of a kind look alike
function mbNeeds(e) {                                // its pictures and those of its blows, or the first of each would go by unseen
  const S = SHADOWS[e.shadow], beats = mbF(e).moves.flatMap(m => m.beats), fx = ['mob-rise', 'mob-hit', 'mob-burn', ...beats.flatMap(b => [b.fx, b.what, b.stays?.fx, ...(b.again ?? []).map(n => n.fx)]).flat(), ...(beats.some(b => b.does === 'guard') ? ['mob-clang'] : [])];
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
function mbMarks(e, a) {                             // where this beat will strike, as it stands and looks now
  const b = a.b, h = cb.hero, [ux, uy] = uv(a.ang), go = mbWay(e, a.ang, Math.min(b.go ?? 0, Math.max(0, dist(e, h) - 15))), x = e.x + ux * go, y = e.y + uy * go; let m = null;
  a.to = [x, y];
  if (b.shape === 'fan') m = mbFan(x, y, a.ang, b.r, b.half);
  else if (b.shape === 'disc') {
    a.spot = b.at === 'lio' ? mbSpot(h.x, h.y) : mbSpot(x + ux * (b.at ?? 0), y + uy * (b.at ?? 0) * 0.8);
    m = avDisc(...a.spot, b.r); if (b.does === 'leap') { const [lx, ly] = uv(angTo(e, { x: a.spot[0], y: a.spot[1] })), s = b.short ?? 11; a.to = [a.spot[0] - lx * s, a.spot[1] - ly * s * 0.8]; }          // (beside him, on its own side)
  } else if (b.shape === 'lane') { const n = mbWay(e, a.ang, b.len); if (b.go === undefined) a.to = [e.x + ux * n, e.y + uy * n]; m = avLane(e.x, e.y, e.x + ux * n, e.y + uy * n, b.w); }          // (go: only so far with it; else it runs all of it)
  if (m) m.fill = a.mark?.fill ?? 0;
  a.mark = m; a.looked = [e.x, e.y, a.ang, h.x, h.y];
}

// ---- a move, beat by beat
function mbBegin(e, m) { cb.mbNext = cb.g + MB_AFTER; e.act = { kind: 'folk', A: null, m, i: 0, name: m.name }; e.cd[m.id] = cb.g + rnd(...m.every) * (e.elite ? 0.7 : 1); mbBeat(e, e.act); }
function mbBeat(e, a) {
  const b = a.b = a.m.beats[a.i];
  Object.assign(a, { g0: cb.g, hit: cb.g + b.tell / mbQuick(e) * (e.elite ? 0.85 : 1), end: Infinity, did: false, mark: null, struck: false, ang: angTo(e, cb.hero) }); e.away = !!b.hidden;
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
    if (left > (b.lock ?? 170)) { const to = angTo(e, h); if (Math.abs(angDiff(to, ang)) > 4 || Math.hypot(e.x - x, e.y - y) > 2 || b.at === 'lio' && Math.hypot(h.x - hx, h.y - hy) > 2) { a.ang = to; mbMarks(e, a); } }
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
  const [x, y] = b.shape === 'disc' ? a.spot : a.to; a.mark.landed = cb.g;
  mbFx(b, a, x, y); mbShake(b); mbHits(e, a.mark.holds, a.m.name, b, a.from[0], a.from[1]); if (b.stays) mbStays(e, a, b.stays, x, y);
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
  dive: {
    begins(e) { e.away = true; },                    // nobody can strike it there
    goes(e, a, b, step) {
      const h = cb.hero, d = Math.hypot(h.x - e.x, h.y - e.y), v = b.speed * Math.min(1, 0.3 + (cb.g - a.hit) / 250) * step / 1000; if (d < 5) { a.end = cb.g; return; }
      a.ang = angTo(e, h); cbClampMove(e, e.x + (h.x - e.x) / d * Math.min(v, d), e.y + (h.y - e.y) / d * Math.min(v, d), (x, y) => blockedFor(e, x, y));
    },
  },
  guard: {
    goes(e, a, b, step) {                            // it turns only so fast: its back is open to who gets round it
      const h = cb.hero, turn = angDiff(angTo(e, h), a.ang), most = b.turns * step / 1000, d = lcFar(e.x, e.y, h.x, h.y); e.guardUntil = a.end;
      a.ang += Math.max(-most, Math.min(most, turn)); const [ux, uy] = uv(a.ang), v = b.speed * mbQuick(e) * (cb.g < e.slowUntil ? 0.5 : 1) * step / 1000;
      if (d <= b.until && Math.abs(turn) < 50) a.end = cb.g;                     // there: on to the next
      else if (cb.g >= a.end) a.i = a.m.beats.length;                           // it never got to him
      else if (d > b.until) { e.moving = true; cbClampMove(e, e.x + ux * v, e.y + uy * v, (x, y) => blockedFor(e, x, y)); }
    },
  },
};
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
  if (t < e.rises) return ['idle', 0, e.aim, 0, Math.max(0, Math.min(1, (e.rises - 120 - t) / (MB_RISES - 220)))];
  if (a) {
    const b = a.b, before = a.m.beats[a.i - 1];
    if (t < a.hit) return b.wind ? [b.wind, b.winds ? at(b.wind, t - a.g0) % n(b.wind) : Math.min(n(b.wind) - 1, at(b.wind, t - a.g0)), a.ang, 0, 0] : before ? [before.play, n(before.play) - 1, a.ang, 0, 0] : ['idle', at('idle', t) % n('idle'), a.ang, 0, 0];
    const f = at(b.play, t - a.hit); return [b.play, b.loop ? f % n(b.play) : Math.min(n(b.play) - 1, f), a.ang, e.mbUp, 0];
  }
  const hurt = e.hits.length ? t - e.hits[e.hits.length - 1] : 1e9;
  if (hurt < n('hurt') * A.hurt[2]) return ['hurt', at('hurt', hurt), e.aim, e.mbUp, 0];
  const k = e.moving ? 'walk' : 'idle', f = at(k, t * (e.moving ? mbQuick(e) : 1) + e.seed) % n(k); return [k, e.moving && e.backs ? n(k) - 1 - f : f, e.aim, 0, 0];
}
const MB_LIES = 900, MB_BLINKS = 480;                // ms: what it was lies there; then it blinks out
function mbGone(e) { const A = SHADOWS[e.shadow].anims.death, k = cb.g - e.diedAt - 60 - A[1] * A[2] - MB_LIES; return k > MB_BLINKS || k > 0 && Math.floor(k / 60) % 2 === 0; }
function mbFalls(e) { e.away = false; e.guardUntil = 0; cbVfx('mob-burn', e.x, e.y, {}); }                    // (cbKill)
function mbRises(e, late) { e.rises = cb.g + late + MB_RISES; e.born = cb.g + late; e.nextSwing = Math.max(e.nextSwing, e.rises + 300); cbVfx('mob-rise', e.x, e.y, { delay: late }); }
