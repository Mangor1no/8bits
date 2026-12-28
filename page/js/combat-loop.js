// Keeper of the Light preview page: the demo bot, the frame loop, the field and the orcs.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---- the bot that plays the demo
function cbBot(onlyStep) {
  const h = cb.hero, M = cbMoves(), melee = cbMelee();
  const threat = cb.enemies.find(e => e.swing && !e.swing.bell && e.swing.hit - cb.g < 120 && e.swing.hit - cb.g > 30 && Math.hypot(e.swing.x - h.x, e.swing.y - h.y) < 18);
  const bossHit = cb.enemies.find(e => e.boss && e.act && !e.dead && (!e.act.struck || ['cleaves', 'quake'].includes(e.act.kind)) && e.act.hit - cb.g < 130 && e.act.hit - cb.g > 20 && cbBossIn(e, e.act, h.x, h.y))
    || cb.objs.find(o => o.gbBolt && !o.gone && Math.hypot(o.x - h.x, o.y - h.y) < 22)
    || cb.enemies.find(e => e.shadow && e.act && e.act.hit && !e.dead && !e.act.struck && e.act.hit - cb.g < 130 && e.act.hit - cb.g > 20 && e.act.inArea && e.act.inArea(h.x, h.y));
  const ground = cb.objs.find(o => o.thorn && !o.burst && o.dmg && o.hit - cb.g < 130 && o.hit - cb.g > 20 && o.inArea(h.x, h.y));
  if ((threat || bossHit || ground) && cb.steps > 0 && cb.g - cb.lastStep > 400) { cb.move = [0, 0]; cbStep(); return; }
  if (onlyStep) { cb.move = [0, 0]; return; }
  if (glBot(h) || bdBot(h) || lcBot(h) || sgBot(h) || bwBot(h) || avBot(h) || iwBot(h) || bkBot(h) || ssBot(h) || cgBot(h) || mdBot(h) || lnBot(h) || vgBot(h) || dsBot(h) || twBot(h) || cdBot(h) || kgBot(h) || ldBot(h) || gcBot(h) || nhBot(h) || hvBot(h) || slBot(h) || htBot(h)) return;
  const e = cbNearest(h, 999);
  if (!e) { cb.move = [0, 0]; return; }
  const want = (h.mode === 'titan' ? 20 : melee ? 18 : 72) + (e.r || 0), d = dist(h, e), [ux, uy] = uv(angTo(h, e));
  const strafe = Math.sin(cb.g / 900) * 0.6;
  cb.move = d > want + 8 ? [ux - uy * strafe * 0.4, uy + ux * strafe * 0.4] : d < want - 16 ? [-ux + -uy * strafe, -uy + ux * strafe] : [-uy * strafe * 0.5, ux * strafe * 0.5];
  if (cb.g >= cb.botArtAt && !h.mode) {             // the four Arts in turn, skipping any still cooling down
    const i = cb.botArt % 4, ready = cb.g >= (cb.cds[M.arts[i].id] || 0);
    if (!ready) cb.botArt++;
    else if (d < T(5) || !melee) { cb.botArt++; cb.botArtAt = cb.g + 2600; cbArt(i); return; }
  }
  if (d <= (melee ? 34 : T(7)) + (e.r || 0) && cb.g >= cb.botNext) {
    cb.botNext = cb.g + 230;
    if (++cb.botCharge % 7 === 0) { cbDown(); cbAt(cb.g + 640, cbUp); cb.botNext = cb.g + 900; }
    else if (!cb.down) cbTap();
  }
}

// ---- one frame
function cbFrame(dt) {
  cb.real += dt;
  const gdt = cb.real < cb.stopUntil ? 0 : dt * (cb.real < cb.slowUntil ? 0.3 : 1);
  const g1 = cb.g + gdt, h = cb.hero;
  if (gdt > 0) {
    // input
    if (cbEnv && cbEnv.live && cbEnv.lio !== 'stand') cbBot(cbEnv.lio === 'step');
    else if (cbEnv) cb.move = [0, 0];
    else if (cbDemo) cbBot();
    else {
      let mx = 0, my = 0;
      if (cbKeys.has('KeyA') || cbKeys.has('ArrowLeft')) mx--; if (cbKeys.has('KeyD') || cbKeys.has('ArrowRight')) mx++;
      if (cbKeys.has('KeyW') || cbKeys.has('ArrowUp')) my--; if (cbKeys.has('KeyS') || cbKeys.has('ArrowDown')) my++;
      if (cbPointer) { const dx = cbPointer[0] - h.x, dy = cbPointer[1] - h.y, d = Math.hypot(dx, dy); if (d > 4) { mx = dx / d; my = dy / d; } }
      const L = Math.hypot(mx, my); cb.move = L ? [mx / L, my / L] : [0, 0];
    }
  }
  for (;;) {                                         // events in order, each at its own time
    cb.events.sort((a, b) => a.g - b.g);
    if (!cb.events.length || cb.events[0].g > g1) break;
    const e = cb.events.shift();
    cb.g = Math.max(cb.g, e.g);
    e.fn();
    if (cb.real < cb.stopUntil) break;               // a hit froze time: the rest waits
  }
  if (cb.real >= cb.stopUntil) cb.g = Math.max(cb.g, g1);
  const step = cb.real < cb.stopUntil ? 0 : gdt;
  if (!step) return;
  // Lio moves: full speed, 70% in a combo, 50% charging, still while an Art roots him
  if (h.slide) { cbSettle(); if (cb.dashTick) cb.dashTick(); } else cb.dashTick = null;
  const run = 64 / 1000;
  let sp = h.mode === 'titan' ? 0.8 : h.mode === 'blizzard' ? 0.8 : cb.charging ? cbFlow().move_while_charging : h.seq ? cbFlow().move_while_attacking : 1;
  if (cb.g < h.rootUntil || h.slide || cb.g < cb.timestopUntil) sp = 0;
  if (cb.real < (h.stopUntil || 0)) sp = 0;         // his own hit stop
  if (h.held && cb.g < h.held.until) { h.x = h.held.by.x; h.y = h.held.by.y + 2; sp = 0; }
  if (cb.current && cb.g >= cb.current.from && cb.g < cb.current.until && !h.held) {
    const [ux, uy] = uv(cb.current.ang), v = cb.current.v * step; cbClampMove(h, h.x + ux * v, h.y + uy * v, (x, y) => blocked(x, y, 4));
  }
  if (h.knock && cb.g < h.knock.until) {              // thrown back by a boss's hit: fast, then easing off; he can't steer until it ends
    const K = h.knock, k = (K.until - cb.g) / K.ms, v = K.v * k * k * 2 * step / K.ms, [ux, uy] = uv(K.ang);
    cbClampMove(h, h.x + ux * v, h.y + uy * v, (x, y) => blocked(x, y, 4)); sp = 0;
  }
  const [mx, my] = cb.move;
  h.moving = sp > 0 && Math.hypot(mx, my) > 0.2;
  if (h.moving) {
    const walled = (x, y) => avWalled(x, y) || cgWalled(x, y), heaped = walled(h.x, h.y); cbClampMove(h, h.x + mx * run * sp * step, h.y + my * run * sp * step, (x, y) => blocked(x, y, 4) || !heaped && walled(x, y));       // (nor through the Troll's heaps of snow, or the Golem's anvil)
    if (!h.seq && !cb.charging) { h.aim = Math.atan2(my, mx) * 180 / Math.PI; h.face = dirOf8(h.aim); }
  }
  if (h.mode === 'titan' && cb.g >= h.modeUntil) {
    h.mode = null; cbLog('  the mech crumbles');
    if (h.titanSurged) { cbImpact('titan-drop', h.x, h.y - 14); cb.shake = { from: cb.real, ms: 300, amp: 5 }; for (const e of alive()) if (dist(e, h) < T(3)) cbHit(e, { what: 'Titan blows up', dmg: 300, tier: 'crushing', el: 'ember', kb: 1.5, src: [h.x, h.y] }); }
    h.crumble = cb.g;
  }
  // the dummies
  const frozenTime = cb.g < cb.timestopUntil;
  if (cb.g >= (cb.tokensAt || 0)) {                 // fair crowds: the three nearest shadows may attack (five of those that a boss has called), the rest circle
    cb.tokensAt = cb.g + 400; const turn = cb.enemies.some(e => e.boss) ? 5 : 3;
    alive().filter(e => e.shadow).sort((p, q) => dist(p, h) - dist(q, h)).forEach((e, k) => { e.token = k < turn || !!e.act; });
  }
  for (const e of cb.enemies) {
    if (e.dead) continue;
    if (frozenTime) { if (e.swing) e.swing.hit += step; e.nextSwing += step; if (e.act) { e.act.g0 += step; e.act.hit += step; e.act.end += step; } continue; }          // (its move stands still too, and goes on from there: it had run on unseen, past what it was about to do)
    if (cb.real < (e.stopUntil || 0)) { if (e.swing) e.swing.hit += step; e.nextSwing += step; if (e.kb) e.kb.until += step; if (['cleaves', 'quake', 'trek', 'song', 'mire', 'drift', 'watch', 'duel', 'dunes', 'forge', 'lava', 'council', 'crowd', 'square', 'wattle', 'library', 'burden', 'party', 'thousand', 'rampart', 'veto', 'bargain', 'throne'].includes(e.act?.kind)) e.act.g0 += step; else if (e.act?.kind === 'herd') { e.act.g0 += step; e.act.hit += step; } continue; }   // its own hit stop
    if (e.yank) { const k = Math.min(1, (cb.g - e.yank.g0) / e.yank.ms); e.x = e.yank.fx + (e.yank.tx - e.yank.fx) * k; e.y = e.yank.fy + (e.yank.ty - e.yank.fy) * k; if (k >= 1) e.yank = null; continue; }
    if (e.carried) continue;
    if (e.kb && cb.g < e.kb.until) {                 // knocked back: walls and other enemies stop it (a Crash if it can)
      const nx = e.x + e.kb.vx * step / 1000, ny = e.y + e.kb.vy * step / 1000;
      const other = e.kb.crash && alive().find(o => o !== e && Math.hypot(o.x - nx, o.y - ny) < 11);
      if (noRoom(e, nx, ny) || other) { if (e.kb.crash) cbCrash(e, other, e.kb.from); e.kb = null; }
      else { e.x = nx; e.y = ny; }
      continue;
    }
    if (e.venom > 0 && !e.scripted && cb.g - e.lastVenomTick >= 500) { e.lastVenomTick = cb.g; e.hp -= e.venom * 8; cb.nums.push({ v: e.venom * 8, x: e.x + 6, y: e.y - 36, g0: cb.g, el: 'venom', big: false }); if (e.hp <= 0) cbKill(e, {}); continue; }
    if (e.boss) {                                    // a boss shrugs off control: held 0.4 s at most, then 2.5 s when nothing holds it
      e.lift = null;
      const held = Math.max(e.frozenUntil, e.stunUntil, e.pinnedUntil, e.statueUntil);
      if (held > cb.g && !e.ccEnd && cb.g >= (e.ccImmuneUntil || 0)) { e.ccEnd = cb.g + 400; e.ccImmuneUntil = e.ccEnd + 2500; }
      if (held > cb.g && (!e.ccEnd || cb.g >= e.ccEnd)) e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0;
      if (e.ccEnd && cb.g >= e.ccEnd) e.ccEnd = null;
    }
    if (cb.g < e.frozenUntil || cb.g < e.stunUntil || cb.g < e.pinnedUntil || cb.g < e.statueUntil || e.lift) {
      if (e.lift && cb.g - e.lift.g0 > e.lift.ms) e.lift = null;
      if (e.swing) e.swing.hit += step;
      if (e.act) { e.act.g0 += step; e.act.hit += step; e.act.end += step; }   // a held boss holds its attack too
      continue;
    }
    if (e.boss) { gbStep(e, step); continue; }
    if (cbEnv && !cbEnv.live) continue;              // the Arts showcase's foes stand where they were put
    if (e.shadow) { cbShadowStep(e, step); continue; }
    if (e.swing) { if (cb.g >= e.swing.hit) cbSwingLands(e); continue; }
    const target = e.tauntTo && cb.g < e.tauntUntil && !(e.tauntTo.done || e.tauntTo.until <= cb.g) ? e.tauntTo : h;
    const d = dist(e, target);
    const ang = angTo(e, target), [ux, uy] = uv(ang);
    e.face = [e.face[0] + (ux - e.face[0]) * 0.03 * step / 16, e.face[1] + (uy - e.face[1]) * 0.03 * step / 16];
    const fl = Math.hypot(e.face[0], e.face[1]) || 1; e.face = [e.face[0] / fl, e.face[1] / fl];
    if (d > 20) {
      const v = (e.big ? 14 : 20) / 1000 * (cb.g < e.slowUntil ? 0.5 : 1) * step;
      let nx = e.x + ux * v, ny = e.y + uy * v;
      for (const o of alive()) if (o !== e && Math.hypot(o.x - nx, o.y - ny) < 12) { nx -= (o.x - e.x) * 0.02; ny -= (o.y - e.y) * 0.02; }
      cbClampMove(e, nx, ny, (x, y) => blockedFor(e, x, y));
    } else if (cb.g >= e.nextSwing && (target !== h || !cbEnv && $('cbSwings').checked)) {
      e.swing = { g0: cb.g, hit: cb.g + 800, x: target.x, y: target.y, bell: target.bell ? target : null };
    }
  }
  // shots, objects, the Red Fox
  for (const s of cb.shots) if (!s.done && !frozenTime) cbShotStep(s, step);
  for (const o of cb.objs) if (o.update && cb.g < o.until && !frozenTime) o.update(step);
  if (cb.charging && !cb.fullShown && cb.g - cb.charging.from >= cbMoves().charge.full.at_ms) {
    const [sx, sy] = cbHand(), C = cbMoves().charge, at = POINTS[cbWeapon()]?.[h.face]; cb.fullShown = true;
    if (C.ready && at && h.mode !== 'titan') { cbVfx(C.ready, h.x + at[0], h.y + at[1], { his: true }); if (cbStance() === 'staff') vtSky(h.x + at[0], h.y + at[1], { w: 4.6, ms: 340 }); } else cbImpact('light-hit', sx, sy);          // a star at the point of his sword
  }
  for (const s of cb.shots) if (s.done && s.doneAt == null) s.doneAt = cb.g;
  cb.shots = cb.shots.filter(s => !s.done || (shotLooks(s) ? cb.g - s.doneAt < stStays(shotLooks(s)) : (SHOT_FX[s.look || s.name] || PROJ.projectiles[s.name].vfx) && cb.g - s.doneAt < SHOT_FADE_MS));   // a tail draws in after it stops, and an arrow's stars or a bolt's way through the air go on for a while
  cb.objs = cb.objs.filter(o => cb.g < o.until);
  cb.bolts = cb.bolts.filter(b => cb.g < b.until);
  cb.anims = cb.anims.filter(a => (a.until ? cb.g < a.until : cb.g - a.g0 < 2500) && (!a.while || a.while()));
  cb.nums = cb.nums.filter(n => cb.g - n.g0 < 900);
  cb.ghosts = cb.ghosts.filter(gh => cb.g - gh.g0 < gh.ms);
  cb.spirits = cb.spirits.filter(sp => cb.real - sp.real0 < sp.ms);
}

// ---- drawing
function cbDigits(ctx, n, x, y, col, s) {
  const str = String(n), w = (str.length * 4 - 1) * s;
  let cx = Math.round(x - w / 2);
  for (const ch of str) {
    const g = DIGITS[ch]; if (!g) { cx += 4 * s; continue; }
    for (const pass of [0, 1]) for (let r = 0; r < 5; r++) for (let c = 0; c < 3; c++) if (g[r][c] === '1') {
      ctx.fillStyle = pass ? col : '#0c1529';
      if (pass) ctx.fillRect(cx + c * s, y + r * s, s, s);
      else ctx.fillRect(cx + c * s - 1, y + r * s - 1, s + 2, s + 2);
    }
    cx += 4 * s;
  }
}
function cbField(ctx) {
  const g = $('ground').value, L = CB.L, R = CB.R;
  ctx.fillStyle = '#14101a'; cbFill(ctx);
  if (g.startsWith('temple')) {                     // baked from the CraftPix Ruined Temple pack (build.py craftpix), with what stands round it (art/src/lib/wide.py)
    const im = img(`arena/${g === 'temple' ? 'temple' : 'temple-dusk'}.png`);
    if (ready(im)) { ctx.drawImage(im, -280, -48); return; }
  }
  ctx.fillStyle = g === 'grass' ? '#627c54' : g === 'dark' ? '#2c2436' : '#c8d0c4';
  ctx.fillRect(L, 0, R - L, CB.H);
  if (g === 'grass') { ctx.fillStyle = '#6e8a5e'; for (let k = 0; k < 240; k++) { const x = L + (k * 97) % (R - L), y = (k * 61 + (k * k) % 37) % CB.H; ctx.fillRect(x, y, 1, 2); ctx.fillRect(x + 2, y + 1, 1, 1); } }
  // the arena wall: a stone rim, taller at the top
  ctx.fillStyle = '#3a3546'; ctx.fillRect(L, 0, R - L, CB.TOP + 10); ctx.fillRect(L, 0, 8, CB.H); ctx.fillRect(R - 8, 0, 8, CB.H); ctx.fillRect(L, CB.H - 4, R - L, 4);
  ctx.fillStyle = '#5a5568'; ctx.fillRect(L, CB.TOP + 4, R - L, 6); ctx.fillRect(L + 6, CB.TOP + 4, 2, CB.H); ctx.fillRect(R - 8, CB.TOP + 4, 2, CB.H);
  ctx.fillStyle = '#7a7590'; for (let x = 0; x < R - L; x += 12) ctx.fillRect(L + x + ((x / 12) % 2) * 6, CB.TOP + 4, 5, 1);
}
function cbPillar(ctx, [x, y, w, h]) {
  const g = $('ground').value;
  if (g.startsWith('temple')) {                     // a broken column standing on the pillar's spot
    const im = img(`arena/column-${x < CB.MID ? 'a' : 'b'}${g === 'temple' ? '' : '-dusk'}.png`);
    if (ready(im)) { ctx.drawImage(im, Math.round(x + w / 2 - im.width / 2), y - im.height + 3); return; }
  }
  ctx.fillStyle = '#0c1529'; ctx.fillRect(x - 1, y - h - 13, w + 2, h + 14);
  ctx.fillStyle = '#5a5568'; ctx.fillRect(x, y - 12, w, 12);                 // its face
  ctx.fillStyle = '#7a7590'; ctx.fillRect(x, y - h - 12, w, h);              // its top
  ctx.fillStyle = '#9a95b0'; ctx.fillRect(x, y - h - 12, w, 1);
  ctx.fillStyle = '#4a4558'; for (let k = 0; k < 3; k++) ctx.fillRect(x + 3 + k * 8, y - 9 + (k % 2) * 4, 4, 1);
}
// an orc (built from LPC layers by build.py mobs, lpc_assets ORCS): 64 x 64 cells, rows = animation x the 8 directions
const ORC = { cell: 64, ax: 32, ay: 43, top: { small: 34, big: 40 }, dirs: ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right'],
  anims: { idle: [0, 4, 300], walk: [1, 8, 100], attack: [2, 8, 70], hurt: [3, 6, 60], death: [4, 8, 100] } };
let cbFoeOff = null;
function drawOrc(ctx, e, t) {
  if (e.x !== e.lastX || e.y !== e.lastY) { e.walkUntil = cb.g + 120; e.lastX = e.x; e.lastY = e.y; }
  const s = e.swing, hurtAt = e.hits.length ? e.hits[e.hits.length - 1] : -1e9;
  let anim = 'idle', f = Math.floor(t / ORC.anims.idle[2]), deg = Math.atan2(e.face[1], e.face[0]) * 180 / Math.PI;
  if (e.dead) { anim = 'death'; f = Math.min(7, Math.floor((cb.g - e.diedAt) / ORC.anims.death[2])); }
  else if (s) { anim = 'attack'; deg = angTo(e, s); f = Math.min(1, Math.floor((t - s.g0) / (s.hit - s.g0) * 2)); }
  else if (t - (e.swungAt ?? -1e9) < 6 * ORC.anims.attack[2]) { anim = 'attack'; f = 2 + Math.floor((t - e.swungAt) / ORC.anims.attack[2]); }
  else if (t - hurtAt < 6 * ORC.anims.hurt[2]) { anim = 'hurt'; f = Math.floor((t - hurtAt) / ORC.anims.hurt[2]); }
  else if (cb.g < (e.walkUntil || 0)) { anim = 'walk'; f = Math.floor(t / ORC.anims.walk[2]); }
  const [row, n] = ORC.anims[anim], d = ORC.dirs.indexOf(dir8(deg)), c = ORC.cell;
  blit(ctx, e.big ? 'enemies/orc-big.png' : 'enemies/orc.png', (f % n) * c, (row * 8 + d) * c, c, c, 0, 0);
}
