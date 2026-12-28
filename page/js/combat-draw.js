// Keeper of the Light preview page: drawing the fight: bosses, the cleansing, the hero, the Combat tab.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

let BOSSES = {};                                     // bosses.json and BOSS_FIGHT together (main)
const DIR_DEG = { east: 0, 'south-east': 45, south: 90, 'south-west': 135, west: 180, 'north-west': 225, north: 270, 'north-east': 315 };
const cbBossDeg = (B, deg) => B.dirs.length === 1 ? B.dirs[0]          // the sheet's direction nearest the angle (1, 4 or 8 of them)
  : B.dirs.reduce((best, d) => Math.abs(angDiff(deg, DIR_DEG[d])) < Math.abs(angDiff(deg, DIR_DEG[best])) ? d : best, B.dirs[0]);
// a fight begins once its pictures are here, the boss's and Lio's: a release loads them all anew, and over a slow line his whole entrance went by unseen. When none has come for 8 s, it begins without
const cbWaits = (fight, weapon) => !!fight && fight.enemies.some(e => {
  const now = performance.now(), missing = [...e.needs ?? [], ...heroSheets(weapon).map(img)].filter(im => !ready(im)).length;
  if (missing !== e.missing) Object.assign(e, { missing, since: now });
  return missing > 0 && now - e.since < 8000;
});
function cbBoss(kind) {
  const B = BOSSES[kind], e = cbEnemy(0), needs = [], load = path => needs.push(img(path));
  for (const sheet of [B.sheet, ...Object.values(B.anims).map(a => a[3])]) if (sheet) load(sheet);   // now, or it vanishes at its first strike while they load; the first one, too: who hides at the start needs it only as he comes out
  if (B.was) load(B.cleansed.sheet);
  if (B.shadowL) load(FX(PROJ.impacts['step-dust'].sheet));      // (gbDust)
  if (B.briar || B.hedges) Object.values(BRIAR).forEach(load);
  for (const A of B.abilities) if (A.shape === 'cleaves' || A.tears) [...Object.values(SE_PIC), FX(PROJ.impacts['step-dust'].sheet)].forEach(load); else if (A.shows === 'blade') load(GB_BLADE); else if (A.shows === 'crescent') load(BK_PIC.flare);
  if (B.pool) Object.values(GL_PIC).forEach(load);
  if (B.night) Object.values(BD_PIC).forEach(load);
  if (B.fog) Object.values(LC_PIC).forEach(load);
  if (B.sea) Object.values(SG_PIC).forEach(load);
  if (B.mire) Object.values(BW_PIC).forEach(load);
  if (B.winter) Object.values(AV_PIC).forEach(load);
  if (B.watch) Object.values(IW_PIC).forEach(load);
  if (B.duel) [...Object.values(BK_PIC), ...Object.values(BK_FRIENDS)].forEach(load);
  if (B.desert) Object.values(SS_PIC).forEach(load);
  if (B.forge) [...Object.values(CG_PIC), SS_PIC.gob].forEach(load);
  if (B.lava) [...Object.values(MD_PIC), CG_PIC.rift, CG_PIC.blaze].forEach(load);
  if (B.council) Object.values(LN_PIC).forEach(load);
  if (B.crowd) Object.values(VG_PIC).forEach(load);
  if (B.square) [...Object.values(DS_PIC), DS_BOOK].forEach(load);
  if (B.wattle) Object.values(TW_PIC).forEach(load);
  if (B.library) Object.values(CD_PIC).forEach(load);
  if (B.burden) [...Object.values(KG_PIC), ...KG_LENT].forEach(load);
  if (B.party) [...Object.values(LD_PIC), ...LD_FRIENDS, LD_BOY].forEach(load);
  if (B.thousand) [...Object.values(GC_PIC), LD_PIC.word, FX(PROJ.impacts['step-dust'].sheet)].forEach(load);
  if (B.rampart) nhSheets().forEach(load);
  if (B.veto) hvSheets().forEach(load);
  if (B.bargain) slSheets().forEach(load);
  if (B.throne) htSheets().forEach(load);
  for (const A of B.abilities || []) for (const k of A.kinds || []) if (SHADOWS[k]) for (const s of [SHADOWS[k].sheet, ...Object.values(SHADOWS[k].anims).map(a => a[3])]) if (s) load(s);     // what it summons
  return Object.assign(e, { boss: kind, needs, x: CB.MID, y: 92, hp: B.hp, max: B.hp, shownHp: B.hp, big: true, r: B.r, aim: 90, phase: 1,
    act: null, nextMove: 1400, moving: false, hurtShownAt: -1e9, cd: {}, gbLift: 0, away: !!(B.sea || B.mire || B.winter || B.watch || B.duel || B.desert || B.forge || B.lava || B.council || B.crowd || B.square || B.wattle || B.library || B.burden || B.party || B.thousand || B.rampart || B.veto || B.bargain || B.throne) }, B.at ? { x: B.at[0], y: B.at[1] } : {});
}
// is (x, y) inside what this attack will hit?
function cbBossIn(e, a, x, y) {
  if (a.kind === 'cleaves' || a.kind === 'quake') return !!a.mark && a.mark.landed === null && a.mark.holds(x, y);
  if (['slam', 'glass', 'bed', 'trek', 'song', 'mire', 'drift', 'watch', 'duel', 'dunes', 'forge', 'lava', 'council', 'crowd', 'square', 'wattle', 'library', 'burden', 'party', 'thousand', 'rampart', 'veto', 'bargain', 'throne'].includes(a.kind)) return false;     // what a slam does is on the ground (cbThornGround); the Mirror Knight's moves see to that themselves (glStep), and so do Pip's (bdStep), the Caravan's (lcStep), the Siren's (sgStep), the Bog Wyrm's (bwStep), the Avalanche Troll's (avStep), the Ice Warden's (iwStep), the Black Knight's (bkStep), the Scorpion's (ssStep), the Golem's (cgStep), the Drake's (mdStepOn) and the Echo's (lnStepOn)
  if (a.A && ['missiles', 'wave', 'circles', 'lines', 'summon', 'beam', 'wall', 'mark', 'guard', 'orbit', 'safe', 'ripple', 'dark', 'tether', 'clones', 'spokes', 'half', 'current'].includes(a.kind)) return false;   // their objects strike
  if (a.r0 && Math.hypot((x - a.x) / a.r0, (y - a.y) / (a.r0 * 0.62)) <= 1) return false;   // a donut's safe middle
  if (a.kind === 'cone') {
    const d = Math.hypot(x - a.x, y - a.y);          // (no safe spot between its feet)
    return d <= 10 || d <= a.reach && Math.abs(angDiff(Math.atan2(y - a.y, x - a.x) * 180 / Math.PI, a.ang)) <= a.half;
  }
  if (a.kind === 'charge') {                         // near the segment it runs along
    const [ux, uy] = uv(a.ang), px = x - a.x, py = y - a.y, k = Math.max(0, Math.min(a.len + a.w, px * ux + py * uy));   // and where it lands
    return Math.hypot(px - ux * k, py - uy * k) <= a.w;
  }
  return Math.hypot((x - a.x) / a.r, (y - a.y) / (a.r * 0.62)) <= 1;      // the howl's ring, flattened like the ground
}
// it strikes: Lio is hit unless he stepped (or is stepping) out of it
function cbBossStrikes(e, a, what, dmg) {
  const h = cb.hero, S = cbMoves().step, since = cb.g - cb.lastStep;
  const inside = cbBossIn(e, a, h.x, h.y), from = since <= S.untouchable_ms && cb.stepFrom && cbBossIn(e, a, cb.stepFrom.x, cb.stepFrom.y);
  if (!inside && !from) return false;
  if (since <= S.untouchable_ms) {
    if (since <= S.perfect_window_ms) cbPerfect(e, { x: h.x, y: h.y }); else cbLog(`${S.name.padEnd(15)}  dodged ${what}`);
    return false;
  }
  if (cb.g < h.inv) { cbLog(`${what.padEnd(15)}  missed (untouchable)`); return false; }
  h.hurtAt = cb.g;
  cb.nums.push({ v: dmg, x: h.x, y: h.y - 34, g0: cb.g, el: 'hurt', big: true });
  cbHeroStruck(e, a, dmg);
  cbLog(`${what.padEnd(15)}  hit Lio for ${dmg}`);
  return true;
}
function cbHeroStruck(e, a, dmg) {                   // the weight of a boss's hit: a freeze, a flash on Lio, and he is thrown
  const h = cb.hero, heavy = dmg >= 50;
  let ang = angTo(e, h);
  if (a && a.kind === 'charge') {                    // a charge throws him aside, off its path, and forward with it
    const side = Math.sign(Math.sin((angTo(a, h) - a.ang) * Math.PI / 180)) || 1;
    ang = a.ang + side * 75;
  }
  const charge = a && a.kind === 'charge', launch = a && a.A && a.A.launch;
  const v = launch ? 90 : charge ? 46 : heavy ? 30 : 18, ms = launch ? 620 : charge ? 320 : heavy ? 260 : 200;
  h.knock = { ang, v, ms, until: cb.g + ms };
  if (launch) {                                      // tossed: up, over, and down hard
    h.toss = { g0: cb.g, ms, hgt: 34 };
    cbAt(cb.g + ms, () => { cbImpact('smash-hit', cb.hero.x, cb.hero.y - 4); cb.shake = { from: cb.real, ms: 160, amp: 2 }; });
  }
  h.inv = Math.max(h.inv, cb.g + 260);                // one swing can't land twice
  cb.stopUntil = Math.max(cb.stopUntil, cb.real + (heavy ? 95 : 65));
  cb.shake = { from: cb.real, ms: heavy ? 260 : 180, amp: heavy ? 4 : 3 };
  cbImpact(heavy && !cb.bed && !cb.trek && !cb.song && !cb.marsh && !cb.drift && !cb.watch && !cb.duel && !cb.dunes && !cb.forge && !cb.lava && !cb.council && !cb.crowd && !cb.square && !cb.wattle && !cb.library && !cb.burden && !cb.party && !cb.thousand && !cb.rampart && !cb.veto && !cb.bargain && !cb.throne ? 'smash-hit' : 'slash-hit', h.x, h.y - 12);     // (no blue stones in Pip's night, nor in the fog, nor out of water, mud, snow, ice, sand or fire, nor in a duel, a council hall, a street or a square, nor from thorns, nor out of ink)
}
// its telegraphs on the ground: red, filling in as the attack comes
function cbBossTelegraph(ctx, e) {
  const a = e.act; if (!a || e.dead) return;
  if (a.A && a.A.roam && cb.g >= a.hit && cb.g < a.end - (a.A.after ?? 450)) {   // the whirl: a red ring that goes where it goes
    ctx.save(); ctx.strokeStyle = '#e0503a'; ctx.fillStyle = 'rgba(224,80,58,0.18)';
    ctx.beginPath(); ctx.ellipse(e.x, e.y, a.r, a.r * 0.62, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.restore(); return;
  }
  if (cb.g >= a.hit) return;
  const from = a.flank && !a.running ? a.hit - a.A.lockMs : a.g0, f = Math.max(0, Math.min(1, (cb.g - from) / (a.hit - from)));
  ctx.save(); ctx.strokeStyle = '#e0503a'; ctx.fillStyle = 'rgba(224,80,58,0.3)'; ctx.lineWidth = 1;
  if (a.kind === 'slam' || (a.A && gbTele(ctx, e, a, f))) { ctx.restore(); return; }
  if (a.kind === 'cone') {
    const r0 = a.half * Math.PI / 180, c = a.ang * Math.PI / 180;
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.arc(a.x, a.y, a.reach, c - r0, c + r0); ctx.closePath(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.arc(a.x, a.y, a.reach * f, c - r0, c + r0); ctx.closePath(); ctx.fill();
  } else if (a.kind === 'charge') {
    ctx.translate(a.x, a.y); ctx.rotate(a.ang * Math.PI / 180);
    const len = a.len + a.w; ctx.strokeRect(0, -a.w + 0.5, len, a.w * 2); ctx.fillRect(0, -a.w, len * f, a.w * 2);
  } else {
    ctx.beginPath(); ctx.ellipse(a.x, a.y, a.r, a.r * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(a.x, a.y, a.r * f, a.r * 0.62 * f, 0, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
}
function cbDrawBoss(ctx, e) {
  if (e.dead) cbDrawCleanse(ctx, e); else gbDraw(ctx, e);
}
// beaten: the smoke burns off from the outside in with gold sparks, a flash, and the creature it was is left sitting there
function cbDrawCleanse(ctx, e) {
  if (BOSSES[e.boss].was || BOSSES[e.boss].cleansed.shatters) { cbDrawFall(ctx, e); return; }
  const B = BOSSES[e.boss], C = B.cleansed, k = cb.g - e.diedAt, c = B.cell;
  const x = Math.round(e.x), y = Math.round(e.y), d = e.view ?? B.dirs.indexOf(cbBossDeg(B, e.aim));
  if (B.rampart) { nhHeap(ctx, e); return; }            // there was nobody in it
  if (B.duel || B.square || B.burden || B.party || B.thousand || B.veto || B.bargain || B.throne) return;        // (the blizzard has him already: bkEndsSo; and she has gone, as all of them have: dsEndsSo; and nobody saw this one go: kgEndsSo; and he stands there already: ldBoy; and there is no giant any more: gcEndsSo; and of him nothing is left but light: htEndsSo)
  if (C.gone) {                                      // not cleansed: it walks off into its own smoke
    if (k < 1600) { const [r0, n, ms, sh] = gbRows(B, e, 'idle'); ctx.globalAlpha = 1 - k / 1600; blit(ctx, sh || B.sheet, (Math.floor(k / ms) % n) * c, (r0 + Math.max(0, d)) * c, c, c, x - B.ax, y - B.ay - Math.round(k / 80)); ctx.globalAlpha = 1; }
    for (let i = 0; i < 18 && k < 2000; i++) { const s = ((k / 1200) + hash01(i) * 0.6) % 1, a = hash01(i + 40) * Math.PI * 2, r = 6 + s * 26;
      ctx.fillStyle = `rgba(${i % 2 ? '74,56,102' : '42,31,61'},${(0.8 * (1 - s) * (1 - k / 2000)).toFixed(2)})`; ctx.fillRect(Math.round(x + Math.cos(a) * r), Math.round(y - 20 + Math.sin(a) * r * 0.6 - s * 20), 2, 2); }
    return;
  }
  if (k < 1300) {
    const off = gbOff[c] || (gbOff[c] = Object.assign(document.createElement('canvas'), { width: c, height: c }));
    const oc = off.getContext('2d'), q = Math.min(1, k / 1100);
    oc.clearRect(0, 0, c, c); oc.globalCompositeOperation = 'source-over';
    const I = gbRows(B, e, 'idle'); blit(oc, I[3] || B.sheet, 0, (I[0] + d) * c, c, c, 0, 0);
    oc.globalCompositeOperation = 'source-atop'; oc.globalAlpha = 0.25 + 0.75 * q; oc.fillStyle = q > 0.7 ? '#fff6d8' : '#ffd45a'; oc.fillRect(0, 0, c, c); oc.globalAlpha = 1;
    ctx.globalAlpha = k < 1000 ? 1 : 1 - (k - 1000) / 300;
    ctx.drawImage(off, x - B.ax + (k < 900 ? Math.round(Math.sin(k / 30)) : 0), y - B.ay);
    ctx.globalAlpha = 1;
  }
  if (k < 1600) {                                    // sparks rising, smoke flying off
    for (let i = 0; i < 26; i++) {
      const s = ((k / 900) + hash01(i) * 0.6) % 1, a = hash01(i + 40) * Math.PI * 2, r = 6 + s * 30;
      const gold = i % 3 !== 0;
      ctx.fillStyle = gold ? `rgba(255,${200 + (i % 3) * 20},90,${(1 - s).toFixed(2)})` : `rgba(74,56,102,${(0.8 * (1 - s)).toFixed(2)})`;
      ctx.fillRect(Math.round(x + Math.cos(a) * r), Math.round(y - 22 + Math.sin(a) * r * 0.6 - (gold ? s * 26 : 0)), gold && i % 5 ? 1 : 2, gold && i % 5 ? 1 : 2);
    }
  }
  if (k >= 1000 && k < 1400) {                       // the flash
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 1 - (k - 1000) / 400; ctx.fillStyle = '#fff6d8';
    ctx.beginPath(); ctx.ellipse(x, y - 18, 30, 26, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  }
  if (k >= 1100) {                                   // Biscuit, idle, facing Lio
    ctx.globalAlpha = Math.min(1, (k - 1100) / 300);
    if (C.anim) { const [r0, n, ms, sh] = B.anims[C.anim]; blit(ctx, sh || B.sheet, (Math.floor(k / ms) % n) * c, (r0 + (B.anims[C.anim].dirs === 1 ? 0 : Math.max(0, d))) * c, c, c, x - B.ax, y - B.ay); }
    else if (C.still) { const [sheet, w, h, n = 1, ms = 150] = C.still; blit(ctx, sheet, (Math.floor(k / ms) % n) * w, 0, w, h, x - Math.round(w / 2), y - h + 2); }
    else if (C.sheet) {
      // a cleansed creature's sheet has its own frame (w, h, anchor) and directions (no back view for most)
      const [fw, fh, ax, ay] = C.frame || [W, H, AX, AY], dirs = C.dirs || ['down', 'left', 'right', 'up'];
      const row = Math.max(0, dirs.indexOf(dirOf(angTo(e, cb.hero))));
      groundShadow(ctx, x, y);
      blit(ctx, C.sheet, (Math.floor(k / 140) % 8) * fw, row * fh, fw, fh, x - ax, y - ay);
    }
    ctx.globalAlpha = 1;
  }
}
// a boss whose fall is drawn (bosses.json: was, reveal): it falls, lies there a moment, and burns away as it lies; what it was
// stands in the last of the blaze, all light at first, shakes itself off and wags. The times are the game's (boss.gd)
const CB_CRASH = 4, CB_LIES = 300, CB_LIT = 83;
function cbDrawFall(ctx, e) {
  const B = BOSSES[e.boss], [, n0, ms0] = B.anims.death, [r1, n1, ms1, sh1] = B.anims.dissolve, c = B.cell;
  const k = Math.max(0, cb.g - e.diedAt), burn = k - n0 * ms0 - CB_LIES, i = Math.floor(burn / ms1), free = B.was ? burn - B.reveal * ms1 : -1;
  const x = Math.round(e.x), y = Math.round(e.y), d = Math.max(0, e.view ?? B.dirs.indexOf(cbBossDeg(B, e.aim)));
  const fell = Math.min(n0 - 1, Math.floor(k / ms0));
  const show = (path, col, row, w, h, dx, dy, colour) => {     // one frame, all in one colour if one is given
    if (!colour) { blit(ctx, path, col * w, row * h, w, h, dx, dy); return; }
    const off = gbOff[c] || (gbOff[c] = Object.assign(document.createElement('canvas'), { width: c, height: c })), oc = off.getContext('2d');
    oc.globalCompositeOperation = 'source-over'; oc.clearRect(0, 0, c, c); blit(oc, path, col * w, row * h, w, h, 0, 0);
    oc.globalCompositeOperation = 'source-atop'; oc.fillStyle = colour; oc.fillRect(0, 0, c, c); ctx.drawImage(off, dx, dy);
  };
  if (free >= 0) {
    const P = PAGE_DATA.cast.people.find(p => p.name === B.was), [w, h] = P.frame, I = P.anims.wag || P.anims.idle, S = P.anims.shake || I, t = free - CB_LIT;
    if (!e.freed) {                                  // turned to Lio, never its back; and never hidden by him, right in front of it
      const dx = cb.hero.x - e.x, dy = cb.hero.y - e.y, side = dx > 0 ? -22 : 22;
      e.at = B.library ? [CD_STAND[0] - CD_BEHIND[0], CD_STAND[1] - CD_BEHIND[1]] : B.fog ? lcClear(e) : B.desert ? ssClear(e) : B.forge ? cgClear(e) : (B.move !== 'rooted' || B.lava) && !B.cleansed.lies && dy > 0 && dy < 34 && Math.abs(dx) < 20 && [[0, -Math.min(34 - dy, 18)], [dx + side, 0], [dx - side, 0]]
        .map(q => q.map(Math.round)).find(q => !blocked(e.x + q[0], e.y + q[1], 8)) || [0, 0];       // further back, or beside him
      e.freed = !B.cleansed.side && dy - e.at[1] >= Math.abs(dx - e.at[0]) ? 'down' : dx < e.at[0] ? 'left' : 'right';
    }
    const f = Math.floor(Math.max(0, t) / S[2]), [a, col] = f < S[1] ? [S, f] : [I, Math.floor((t - S[1] * S[2]) / I[2]) % I[1]];
    for (const [ox, oy, ...r] of B.cleansed.feet ?? [[0, 0, ...(w > 64 ? [w * 5 / 16, 4] : [])]]) groundShadow(ctx, x + e.at[0], y + e.at[1], r[0], r[1], ox, oy);       // (a tree's roots are wide, and it has only its front; feet: there are several of them)
    show(P.sheet, col, a[0] + Math.max(0, P.dirs.indexOf(e.freed)), w, h, x + e.at[0] - P.anchor[0], y + e.at[1] - P.anchor[1], t < 0 ? '#ffea94' : null);
  } else if (i < (B.was ? B.reveal - 2 : 3) && !B.sea && !B.mire && !B.crowd) groundShadow(ctx, x, y, ...(B.council ? [31, 13] : B.lava ? mdShade(e, DIR_DEG[B.dirs[d]]) : B.shadowL ? beastShadow(B, DIR_DEG[B.dirs[d]], ...(burn < 0 ? ['death', fell] : ['dissolve', i])) : [B.shadowW, B.shadowW * 0.3]));      // until the flames close over it
  if (burn < 0) { const [r, , , sh] = e.flips && fell < 3 ? B.anims.right : B.anims.death; show(sh || B.sheet, fell, r + d, c, c, x - B.ax, y - B.ay - Math.round(B.lava ? e.gbLift : 0), cb.g < e.flashUntil ? '#ffffff' : null); }                // (flips: the Scorpion lay on its back: off that first)
  else if (i < n1) show(sh1 || B.sheet, i, r1 + d, c, c, x - B.ax, y - B.ay);
  if (!B.was && i >= 6) cbSparks(ctx, x, y, burn - 6 * ms1);
}
// one who was only a reflection leaves nobody: gold sparks, which go to Lio and sink into his hands (mirror_knight.gd: Sparks)
function cbSparks(ctx, x, y, t) {
  const N = 18, hx = cb.hero.x, hy = cb.hero.y - 11, tones = ['#fff6dc', '#ffd45a', '#cc904a']; let sunk = 0;
  for (let i = 0; i < N; i++) {
    const k = (t - i * 26) / 640; if (k >= 1) { sunk++; continue; }
    for (const tail of [2, 1, 0]) {
      const v = Math.max(0, k - tail * 0.045), u = v * v * (3 - 2 * v), up = Math.sin(Math.PI * u), ax = x - 30 + 60 * hash01(i), ay = y - 52 + 54 * hash01(i + 40);
      ctx.fillStyle = tones[tail]; ctx.fillRect(Math.round(ax + (hx - ax) * u + Math.sin(i * 2.4) * 16 * up), Math.round(ay + (hy - ay) * u - (14 + i % 5 * 4) * up), tail ? 1 : 2, tail ? 1 : 2);
    }
  }
  if (sunk && t < 640 + N * 26 + 250) for (let r = 1 + Math.floor(cb.g / 83) % 3, i = -r; i <= r; i++) { ctx.fillStyle = tones[Math.abs(i) < 2 ? 0 : 1]; ctx.fillRect(Math.round(hx) + i, Math.round(hy), 1, 1); ctx.fillRect(Math.round(hx), Math.round(hy) + i, 1, 1); }
}
// the boss bar along the bottom of the field: its name, its HP (a pale trail where it was), a notch where its next phase begins, and where a duel is over
function cbBossBar(ctx) {
  const e = cb.enemies.find(o => o.boss); if (!e || cb.burden?.empty) return;               // (nor is there one in the dark: '...Lio...')
  const B = BOSSES[e.boss], w = 150, x = Math.round(CB.MID - w / 2), y = CB.H - 12;
  const gone = e.dead ? Math.min(1, Math.max(0, 1 - (cb.g - e.diedAt) / 1500)) : 1; if (!gone) return;
  ctx.globalAlpha = gone;
  ctx.font = 'bold 7px ui-monospace, monospace'; ctx.textAlign = 'center';
  ctx.fillStyle = '#0c1529'; ctx.fillText(B.name.toUpperCase(), CB.MID + 1, y - 3);
  ctx.fillStyle = e.phase === 2 ? '#ff8a3d' : '#e8e0f0'; ctx.fillText(B.name.toUpperCase(), CB.MID, y - 4);
  ctx.textAlign = 'start';
  ctx.fillStyle = '#0c1529'; ctx.fillRect(x - 1, y - 1, w + 2, 6);
  ctx.fillStyle = '#e8e0f0'; ctx.fillRect(x, y, Math.max(0, Math.round(w * e.shownHp / e.max)), 4);
  ctx.fillStyle = '#c0302a'; ctx.fillRect(x, y, Math.max(0, Math.round(w * e.hp / e.max)), 4);
  ctx.fillStyle = '#e8564a'; ctx.fillRect(x, y, Math.max(0, Math.round(w * e.hp / e.max)), 1);
  ctx.fillStyle = '#0c1529'; for (const at of [B.phase2?.at ?? 0.5, B.phase3?.at, (B.duel || B.square || B.burden) && B.script.at, B.party && cb.party?.on && !e.scripted && cb.party.leavesAt / e.max]) if (at) ctx.fillRect(x + Math.round(w * at), y - 1, 1, 6);
  ctx.globalAlpha = 1;
}
function cbDrawDummy(ctx, e) {
  if (e.boss) { cbDrawBoss(ctx, e); return; }
  if (e.shadow) { cbDrawShadow(ctx, e); return; }
  const g = cb.g, orc = cbFoe() === 'orc';
  if (orc && !cbFoeOff) { cbFoeOff = document.createElement('canvas'); cbFoeOff.width = cbFoeOff.height = ORC.cell; }
  const off = orc ? cbFoeOff : cbOff, oc = off.getContext('2d'), [ax, ay] = orc ? [ORC.ax, ORC.ay] : [AX, AY];
  if (e.dead) { const k = (g - e.diedAt) / (orc ? 1100 : 500), fade = orc ? Math.max(0, (k - 0.7) / 0.3) : k; if (k >= 1) return; ctx.globalAlpha = 1 - fade; }
  oc.clearRect(0, 0, off.width, off.height); oc.globalCompositeOperation = 'source-over';
  const frozen = g < e.frozenUntil || g < e.statueUntil;
  if (orc) drawOrc(oc, e, frozen ? e.freezeAt : g);
  else drawDummy(oc, AX, AY, frozen ? [] : e.hits, frozen ? e.freezeAt : g, e.hitDir);
  const tint = g < e.flashUntil ? ['#ffffff', VFX_TONE.hitFlash] : g < e.statueUntil ? ['#d8f2ff', 0.75] : frozen ? ['#a8ecff', 0.6] : g < e.pinnedUntil ? ['#c8e0ff', 0.12]
    : e.static && g < e.staticUntil ? ['#c684ff', 0.05 * e.static] : g < e.dazzleUntil ? ['#ffd45a', 0.3] : e.venom ? ['#70b434', Math.min(0.24, 0.08 * e.venom)]
    : e.burn ? ['#f05a1c', Math.min(0.26, 0.03 * e.burn)] : e.rend ? ['#c02a2a', Math.min(0.45, 0.08 * e.rend)]
    : e.chill ? ['#a8ecff', 0.15 * e.chill] : e.big && !orc ? ['#5a3a20', 0.35] : null;
  if (tint) { oc.globalCompositeOperation = 'source-atop'; oc.globalAlpha = tint[1]; oc.fillStyle = tint[0]; oc.fillRect(0, 0, off.width, off.height); oc.globalAlpha = 1; }
  const lift = e.lift ? cbLiftH(e) : 0;
  if (lift) { ctx.fillStyle = 'rgba(12,21,41,0.35)'; ctx.fillRect(Math.round(e.x) - 6, Math.round(e.y) - 1, 12, 3); }
  ctx.drawImage(off, Math.round(e.x - ax), Math.round(e.y - ay - lift));
  ctx.globalAlpha = 1;
  if (e.dead) return;
  const top = orc ? ORC.top[e.big ? 'big' : 'small'] + 5 : 44;
  const w = e.big ? 22 : 16, x = Math.round(e.x - w / 2), y = Math.round(e.y - top - lift);   // its HP
  ctx.fillStyle = '#0c1529'; ctx.fillRect(x - 1, y - 1, w + 2, 4);
  ctx.fillStyle = '#e0503a'; ctx.fillRect(x, y, Math.max(0, Math.round(w * e.hp / e.max)), 2);
  if (g < e.tauntUntil) { ctx.fillStyle = '#ffd45a'; ctx.fillRect(x + w + 2, y - 3, 1, 3); ctx.fillRect(x + w + 2, y + 1, 1, 1); }
}
function cbHeroPose() {
  const h = cb.hero, g = h.held?.by.still ?? cb.g, M = cbMoves(), all = DRAWN.has(cbStance());         // (frozen in ice he doesn't stir). all: he has a drawing for everything
  let action = h.moving ? 'run' : 'idle', f = Math.floor(g / (h.moving ? 90 : 140)) % (h.moving ? 8 : 10), dir = h.face;
  if (cb.charging) {
    const e = g - cb.charging.t0; action = M.charge.action;
    if (!all) f = e < 360 ? Math.floor(e / 90) : 2 + Math.floor((e - 360) / 90) % 2;
    else if (h.moving) { action = 'hold'; f = Math.floor(g / 90) % 8; } else f = e < 180 ? Math.floor(e / 90) : 2 + Math.floor((e - 180) / 167) % 2;
  } else if (h.seq) {
    let acc = h.t0, done = true, turn = 0;
    for (const [a, i, ms, by = 0] of h.seq) { if (g < acc + ms) { action = a; f = i; turn = by; done = false; break; } acc += ms; }
    if (done) h.seq = null; else if (turn) dir = dirOf8(DEG[dir] + 45 * turn);
    if (h.moving && ACT['run_' + action] && (all || action === 'attack')) action = 'run_' + action;
  } else if (all && g - cb.lastStep < (h.moving ? 220 : 300)) { const s = g - cb.lastStep; action = 'step'; f = s < 40 ? 0 : s < 110 ? 1 : s < 180 ? 2 : s < 240 ? 3 : 4; }
  if (h.mode === 'blizzard') { action = h.moving ? 'run_back' : 'back'; f = 4; dir = DIR8[Math.floor(Math.max(0, g - h.stormAt) / 40) % 8]; }      // (one eighth of his turn to a drawing of the storm)
  if (g - h.hurtAt < 300) { action = 'hurt'; f = Math.min(4, Math.floor((g - h.hurtAt) / 60)); }
  return [action, f, dir];
}
function cbDrawHero(ctx, x, y, alpha = 1, tint = null, pose = cbHeroPose()) {
  const h = cb.hero, [action, f, dir] = pose;
  const d4 = dirOf(h.aim);                           // the mech has four directions
  if (h.mode === 'titan') {                          // the forge mech instead of him
    const e = cb.g - h.titan0;
    if (e < 600) { summonFrame(ctx, 'forge-golem', 'rise', Math.floor(e / 100), d4, x, y); return; }
    const sm = cb.g - h.titanSmash;
    if (sm < 420) summonFrame(ctx, 'forge-golem', 'smash', Math.floor(sm / 70), d4, x, y);
    else summonFrame(ctx, 'forge-golem', h.moving ? 'walk' : 'idle', Math.floor(cb.g / 110), d4, x, y);
    return;
  }
  if (h.crumble && cb.g - h.crumble < 600) summonFrame(ctx, 'forge-golem', 'crumble', Math.floor((cb.g - h.crumble) / 100), d4, x - 14, y);
  if (!tint && alpha === 1) { drawHero(ctx, cbWeapon(), action, dir, f, x, y, { aura: $('aura').checked && !h.held?.by.out, power: $('power').checked && !h.held?.by.out, noShadow: !!(sgDeep() || bwDeep()) }); return; }
  const oc = cbOff.getContext('2d');
  oc.clearRect(0, 0, W, H); oc.globalCompositeOperation = 'source-over';
  drawHero(oc, cbWeapon(), action, dir, f, AX, AY, { aura: false, power: false, noShadow: true });
  if (tint) { oc.globalCompositeOperation = 'source-atop'; oc.globalAlpha = tint[1]; oc.fillStyle = tint[0]; oc.fillRect(0, 0, W, H); oc.globalAlpha = 1; oc.globalCompositeOperation = 'source-over'; }
  if (alpha === 1) groundShadow(ctx, x, y);
  ctx.globalAlpha = alpha; ctx.drawImage(cbOff, Math.round(x - AX), Math.round(y - AY)); ctx.globalAlpha = 1;
}
function cbSpirit(ctx, sp) {                         // a mentor's spirit: their own idle frames, as a glowing silhouette
  const k = (cb.real - sp.real0) / sp.ms, a = k < 0.15 ? k / 0.15 : k > 0.75 ? (1 - k) / 0.25 : 1;
  const im = img(sp.path); if (!ready(im)) return;
  const oc = cbOff.getContext('2d');
  oc.clearRect(0, 0, W, H); oc.globalCompositeOperation = 'source-over';
  oc.drawImage(im, (Math.floor(cb.real / 140) % 10) * W, 0, W, H, 0, 0, W, H);
  oc.globalCompositeOperation = 'source-atop'; oc.globalAlpha = 0.65; oc.fillStyle = cbMoves().gauge.colour; oc.fillRect(0, 0, W, H);
  oc.globalAlpha = 1; oc.globalCompositeOperation = 'source-over';
  const x = Math.round(sp.x - AX), y = Math.round(sp.y - AY - 6 * a);
  ctx.globalAlpha = 0.75 * a;
  ctx.drawImage(cbOff, x, y);
  ctx.globalAlpha = 1;
}
function cbAnimFrame(a) {
  const ms = 1000 / a.fps, k = Math.floor((cb.g - a.g0) / ms);
  if (k < 0) return -1;
  const n = a.to - a.from + 1;
  if (a.loop) return a.from + k % n;
  if (k >= n) return a.hold ? a.to : -1;
  return a.from + k;
}
function cbShows(ctx, on, x, y, light) {                  // Lio's edge in Flick's warm light, on the boss that hides him: as in the game (outline.gdshader)
  if (!cb.heroAt || Math.abs(cb.heroAt[0] - x - on.width / 2) > (on.width + W) / 2 || Math.abs(cb.heroAt[1] - AY + H / 2 - y - on.height / 2) > (on.height + H) / 2) return;
  const hx = cb.heroAt[0] - AX, hy = cb.heroAt[1] - AY, oc = cbOff.getContext('2d'), [action, f, dir] = cbHeroPose(), p = glPad('edge', W, H);
  oc.globalCompositeOperation = 'source-over'; oc.globalAlpha = 1; oc.clearRect(0, 0, W, H); drawHero(oc, cbWeapon(), action, dir, f, AX, AY, { aura: false, power: false, noShadow: true });
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) p.drawImage(cbOff, dx, dy);
  p.globalCompositeOperation = 'destination-out'; p.drawImage(cbOff, 0, 0); p.globalCompositeOperation = 'source-in'; p.fillStyle = light; p.fillRect(0, 0, W, H);
  p.globalCompositeOperation = 'destination-in'; p.drawImage(on, x - hx, y - hy); ctx.drawImage(p.canvas, hx, hy);
}
// Time stands still: all but Lio goes grey, by blending over what has been drawn so far, once. (A filter on the context is paid for with every single
// picture: a quarter of a second for one drawing of a place with many things in it.)
function cbGreys(c) {
  c.save(); c.globalAlpha = 1;
  for (const [how, tone] of [['saturation', '#808080'], ['multiply', '#cccccc']]) { c.globalCompositeOperation = how; c.fillStyle = tone; cbFill(c); }
  c.restore();
}
const cbFront = [0, 1].map(cbSheetOf);
function cbGreyFront(ctx, items) {                   // and so does what stands in front of him, on a sheet of its own
  const [F, G] = cbFront; for (const c of [F, G]) { c.setTransform(1, 0, 0, 1, -STAGE.X, 0); c.clearRect(STAGE.X, 0, STAGE.W, STAGE.H); }
  F.imageSmoothingEnabled = false; for (const it of items) it.draw(F);
  G.drawImage(F.canvas, STAGE.X, 0); cbGreys(F); F.save(); F.globalCompositeOperation = 'destination-in'; F.drawImage(G.canvas, STAGE.X, 0); F.restore(); ctx.drawImage(F.canvas, STAGE.X, 0);
}
function cbDraw() {
  const ctx = cbCtx, g = cb.g, h = cb.hero, M = cbMoves(); cb.heroAt = null;
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, -STAGE.X, 0);          // everything is drawn in the arena's own measures
  const grey = g < cb.timestopUntil;
  cbField(ctx);
  glPool(ctx);
  bdNight(ctx);
  lcFloor(ctx);
  sgWater(ctx);
  bwFloor(ctx);
  avFloor(ctx);
  iwFloor(ctx);
  bkFloor(ctx);
  ssFloor(ctx);
  cgFloor(ctx);
  mdFloor(ctx);
  lnFloor(ctx);
  vgFloor(ctx);
  dsFloor(ctx);
  twFloor(ctx);
  cdFloor(ctx);
  kgFloor(ctx);
  ldFloor(ctx);
  gcFloor(ctx);
  nhFloor(ctx);
  hvFloor(ctx);
  slFloor(ctx); htFloor(ctx);
  if (cb.dim && g < cb.dim.until) {                  // an Art dims the field so its light reads
    const k = Math.min(1, (g - cb.dim.from) / 200, (cb.dim.until - g) / 300);
    ctx.globalAlpha = cb.dim.amt * VFX_TONE.dim * Math.max(0, k); ctx.fillStyle = '#05070c'; cbFill(ctx); ctx.globalAlpha = 1;
  }
  const vx = a => a.follow ? h.x : a.x, vy = a => a.follow ? h.y : a.y;
  for (const a of cb.anims) if (a.vfx) vfxFrame(ctx, a.name, 'back', cbVfxK(a), a.dir, vx(a), vy(a), a);
  for (const s of cb.shots) { const p = PROJ.projectiles[s.name]; if (p.vfx) waveFrame(ctx, p, ['back'], s.deg, s.x, s.y, g - s.t0, s.doneAt ? 1 - (g - s.doneAt) / SHOT_FADE_MS : 1); }
  // on the ground
  for (const a of cb.anims) if (!a.imp && !a.vfx && a.ground) { const f = cbAnimFrame(a); if (f >= 0) effectFrame(ctx, a.name, 'front', f, a.row, a.follow ? h.x : a.x, a.follow ? h.y : a.y); }
  for (const o of cb.objs) if (o.ground && o.draw) o.draw(ctx);
  glGround(ctx);
  for (const e of cb.enemies) if (e.swing && !e.dead) {                  // the telegraph: a ring filling in
    const s = e.swing, f = Math.min(1, (g - s.g0) / (s.hit - s.g0));
    ctx.strokeStyle = '#e0503a'; ctx.fillStyle = 'rgba(224,80,58,0.35)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.ellipse(Math.round(s.x) + 0.5, Math.round(s.y) + 0.5, 14, 6, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(Math.round(s.x), Math.round(s.y), 14 * f, 6 * f, 0, 0, Math.PI * 2); ctx.fill();
  }
  for (const e of cb.enemies) if (e.boss) cbBossTelegraph(ctx, e); else if (e.shadow) cbShadowTelegraph(ctx, e);
  // everything standing, back to front
  const list = [];
  for (const p of PILLARS) if (!p.lava && !p.hall) list.push({ y: p[1], draw: c => (cb.trek ? lcDim : bdDim)(c, p[0] + 12, p[1], q => cbPillar(q, p)) });
  for (const e of cb.enemies) list.push({ y: e.y + (e.before || 0), draw: c => cbDrawDummy(c, e) });          // (before: it is in front of who stands so much nearer)
  stStands(list); fgStands(list);
  const past = a => a.vfx && a.his && !a.under && !a.follow && a.foot < h.y - 6;                 // one of his own that goes off further back than he stands: he is in front of it
  list.push({ y: h.y - 0.01, hero: true, draw: c => { for (const a of cb.anims) if (past(a)) vfxFrame(c, a.name, 'front', cbVfxK(a), a.dir, vx(a), vy(a), a); } });
  for (const o of cb.objs) { if (o.drawList) list.push(...o.drawList()); else if (o.sortY && o.draw) list.push({ y: o.sortY(), draw: c => o.draw(c) }); }
  const tk = h.toss && g - h.toss.g0 < h.toss.ms ? (g - h.toss.g0) / h.toss.ms : -1;
  const ride = (h.ride && g - h.ride.g0 < h.ride.ms ? 10 : 0) + (tk >= 0 ? Math.round(h.toss.hgt * 4 * tk * (1 - tk) + (h.toss.low ?? 0) * (1 - tk) + (h.toss.up ?? 0) * tk) : 0);          // (low, up: he sets off, or arrives, on something: mdThrows)
  const hidden = h.hidden && g >= h.hidden.from && g < h.hidden.to;
  list.push({ y: h.y, hero: true, draw: c => {
    for (const a of cb.anims) if (!a.imp && !a.vfx && a.follow && !a.ground) { const f = cbAnimFrame(a); if (f >= 0) effectFrame(c, a.name, 'back', f, a.row, h.x, h.y); }
    if (tk >= 0 && !hidden) groundShadow(c, h.x, h.y, Math.round(7 - 3 * Math.sin(tk * Math.PI)), 2.5);   // in the air: his shadow stays on the ground
    const deep = sgDeep(ride) || bwDeep(ride);       // in the Siren's water, or the marsh's: so much lower, and cut off at its line
    if (deep && !hidden) { c.save(); c.beginPath(); c.rect(Math.round(h.x) - 70, Math.round(h.y) - 100, 140, 103); c.clip(); cbDrawHero(c, Math.round(h.x), Math.round(h.y) + deep); c.restore(); }
    else if (!hidden) { bdDim(c, h.x, h.y, q => cbDrawHero(q, Math.round(h.x), Math.round(h.y - ride))); if (h.mode !== 'titan') cb.heroAt = [Math.round(h.x), Math.round(h.y - ride)]; }
    for (const a of cb.anims) if (!a.imp && !a.vfx && a.follow && !a.ground) { const f = cbAnimFrame(a); if (f >= 0) effectFrame(c, a.name, 'front', f, a.row, h.x, h.y); }
  } });
  for (const gh of cb.ghosts) list.push({ y: gh.y, ghost: true, draw: c => { const k = (g - gh.g0) / gh.ms; if (k >= 0) cbDrawHero(c, gh.x, gh.y, k < 0.6 ? 0.8 : 0.8 * Math.ceil((1 - k) * 7.5) / 3, ['#e8402c', 0.8], gh.pose); } });
  list.sort((a, b) => a.y - b.y);
  if (!grey) for (const it of list) it.draw(ctx);
  else {                                             // he keeps his colours, and so do his after-images; each still stands before or behind the others
    let run = [], ground = true;
    const greys = () => { if (ground) { for (const it of run) it.draw(ctx); cbGreys(ctx); ground = false; } else if (run.length) cbGreyFront(ctx, run); run = []; };
    for (const it of list) if (it.hero || it.ghost) { greys(); it.draw(ctx); } else run.push(it);
    greys();
  }
  lcOver(ctx);
  sgOver(ctx);
  dsOver(ctx);
  for (const sp of cb.spirits) cbSpirit(ctx, sp);
  for (const a of cb.anims) if (!a.imp && !a.vfx && !a.ground && !a.follow) { const f = cbAnimFrame(a); if (f >= 0) effectFrame(ctx, a.name, 'front', f, a.row, a.x, a.y); }
  for (const o of cb.objs) if (o.over && o.draw) o.draw(ctx);
  glOver(ctx);
  // the Chain of Dawn's links, back to his shield hand
  const chainLinks = (x0, y0, x1, y1) => {          // a chain of light: a glow along it, then gold links
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(240,170,60,0.35)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,236,170,0.55)'; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
    const n = Math.floor(Math.hypot(x1 - x0, y1 - y0) / 3), sh = Math.floor(g / 40);
    for (let i = 0; i < n; i++) { const k = i / n; ctx.fillStyle = (i + sh) % 4 === 0 ? '#ffffff' : i % 2 ? '#ffe070' : '#d08c24'; ctx.fillRect(Math.round(x0 + (x1 - x0) * k), Math.round(y0 + (y1 - y0) * k), 2, 2); }
  };
  const [hx0, hy0] = [h.x, h.y - 14];
  for (const s of cb.shots) if (s.chain) chainLinks(hx0, hy0, s.x, s.y);
  for (const e of cb.enemies) if (e.yank) chainLinks(hx0, hy0, e.x, e.y - 14);
  for (const s of cb.shots) {
    const p = PROJ.projectiles[s.name], [ux, uy] = uv(s.deg), k = Math.floor((g - s.t0) / (1000 / p.fps));
    const fd = p.rows === 1 ? (p.fixed_dir ?? 0) : s.deg, [fx, fy] = uv(fd);
    if (shotLooks(s)) shotDraws(ST_SHOTS[s.name] ? s.name : s.look || s.name)(ctx, ST_SHOTS[s.name] ? s.name : s.look || s.name, s.deg, s.x, s.y, Math.max(0, s.travelled - (s.late || 0)), g - s.t0, s.v, s.doneAt ? g - s.doneAt : null, s.flash);
    else if (p.rows === 1) projFrame(ctx, s.name, fd, k, s.x - fx * p.lead, s.y - fy * p.lead);
    else shotFrame(ctx, s.name, s.deg, k, s.x, s.y, s.travelled, g - s.t0, s.look, s.doneAt ? 1 - (g - s.doneAt) / SHOT_FADE_MS : 1);
    void ux; void uy;
  }
  vtStatics(ctx);
  for (const b of cb.bolts) cbDrawBolt(ctx, b, g);
  for (const a of cb.anims) if (a.imp) {
    const f = Math.floor((g - a.g0) / (1000 / PROJ.impacts[a.name].fps)), x = Math.round(a.x), y = Math.round(a.y);
    if (a.name === 'step-dust' && (sgWetAt(x, y) || bwWetAt(x, y))) bdTint(ctx, x - 40, y - 40, 80, 80, '#8ee4de', p => impactFrame(p, a.name, f, x, y)); else impactFrame(ctx, a.name, f, a.x, a.y);       // (out of the water, no dust)
  }
  stMarks(ctx, 'front'); stMarks(ctx, 'light');
  for (const a of cb.anims) if (a.vfx && !a.under && !past(a)) vfxFrame(ctx, a.name, 'front', cbVfxK(a), a.dir, vx(a), vy(a), a);
  for (const a of cb.anims) if (a.vfx) vfxFrame(ctx, a.name, 'light', cbVfxK(a), a.dir, vx(a), vy(a), a);
  for (const o of cb.objs) if (o.lights) for (const [n, k, x, y, d = null] of o.lights()) vfxFrame(ctx, n, 'light', k, d, x, y, { his: o.his });
  if (cb.charging && ['staff', 'crossbow'].includes(cbStance()) && h.mode !== 'titan' && POINTS[cbWeapon()]?.[h.face]) (cbStance() === 'staff' ? vtCharge : fgCharge)(ctx, h.x, h.y, POINTS[cbWeapon()][h.face], g - cb.charging.from, g, h.face);
  else if (cb.charging && M.charge.effect) { const [sx, sy] = cbHand(); effectFrame(ctx, M.charge.effect, 'front', Math.floor(g / 66) % 8, 0, sx, sy); }
  for (const n of cb.nums) {
    const e = g - n.g0; if (e > 800) continue;
    const s = n.big && $('cbFeel').value === 'new' ? 2 : 1, pop = e < 80 && s === 2 ? 3 : s;
    cbDigits(ctx, n.v, n.x, Math.round(n.y - Math.min(14, e * 0.04)), n.el === 'hurt' ? '#ff6a5a' : ELEMENT[n.el] || '#ffffff', pop);
  }
  if (cb.dark && g >= cb.dark.from && g < cb.dark.until) { ctx.globalAlpha = 0.35; ctx.fillStyle = '#0c1529'; cbFill(ctx); ctx.globalAlpha = 1; }
  // the Art moment: the field dims, he is outlined, the name slides in
  if (cb.moment && cb.real < cb.moment.until + 400) {
    const live = cb.real < cb.moment.until;
    if (live) {
      ctx.globalAlpha = 0.6; ctx.fillStyle = '#05070c'; cbFill(ctx); ctx.globalAlpha = 1;
      const col = M.gauge.colour;
      for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) cbDrawHero(ctx, Math.round(h.x) + dx, Math.round(h.y) + dy, 1, [col, 1]);
      cbDrawHero(ctx, Math.round(h.x), Math.round(h.y));
    }
    const k = Math.min(1, (cb.real - (cb.moment.until - cbFlow().art_moment_ms)) / 120), bx = Math.round(CB.L - 120 + 132 * k);
    ctx.globalAlpha = live ? 1 : Math.max(0, 1 - (cb.real - cb.moment.until) / 400);
    ctx.fillStyle = '#0c1529'; ctx.fillRect(bx - 2, 44, 124, 15); ctx.fillStyle = M.gauge.colour; ctx.fillRect(bx - 2, 58, 124, 1);
    ctx.font = 'bold 9px ui-monospace, monospace'; ctx.fillStyle = '#ffffff'; ctx.fillText(cb.moment.name.toUpperCase(), bx + 4, 54);
    ctx.globalAlpha = 1;
  }
  if (cb.flash && cb.real < cb.flash.until) { ctx.globalAlpha = 0.35 * VFX_TONE.flash; ctx.fillStyle = '#ffffff'; cbFill(ctx); ctx.globalAlpha = 1; }
  if (cb.tint && cb.real < cb.tint.until) { ctx.globalAlpha = 0.22 * VFX_TONE.flash; ctx.fillStyle = cb.tint.colour; cbFill(ctx); ctx.globalAlpha = 1; }
  if (cb.shake && cb.real - cb.shake.from < cb.shake.ms) {               // the finished picture shakes as a whole: beside it is its own edge, not the floor that lies under this one
    const k = 1 - (cb.real - cb.shake.from) / cb.shake.ms, a = Math.round(Math.min(VFX_TONE.shakeMax, cb.shake.amp * VFX_TONE.shake) * k), off = () => Math.round((Math.random() * 2 - 1) * a);
    if (a) ctx.drawImage(ctx.canvas, STAGE.X + off(), off());
  }
  // the HUD: gauge, Step charges, counter, the four Arts
  for (let k = 0; k < 3; k++) {
    const x = CB.L + 10 + k * 10, y = 8, on = k < cb.gauge, glow = cb.gauge === 3 && Math.floor(cb.real / 150) % 2;
    ctx.fillStyle = '#0c1529'; ctx.beginPath(); ctx.moveTo(x, y - 5); ctx.lineTo(x + 5, y); ctx.lineTo(x, y + 5); ctx.lineTo(x - 5, y); ctx.fill();
    ctx.fillStyle = on ? (glow ? '#ffffff' : M.gauge.colour) : '#2e3a48'; ctx.beginPath(); ctx.moveTo(x, y - 3); ctx.lineTo(x + 3, y); ctx.lineTo(x, y + 3); ctx.lineTo(x - 3, y); ctx.fill();
  }
  for (let k = 0; k < M.step.charges; k++) { ctx.fillStyle = k < cb.steps ? '#e8e0f0' : '#2e3a48'; ctx.fillRect(CB.L + 8 + k * 8, 16, 6, 2); }
  if (cb.counter) { ctx.fillStyle = Math.floor(cb.real / 120) % 2 ? '#ffffff' : '#e8b04b'; ctx.fillRect(CB.L + 40, 16, 14, 2); }
  M.arts.forEach((a, i) => {
    const x = CB.R - 4 - (4 - i) * 16, y = 3, left = Math.max(0, (cb.cds[a.id] || 0) - g), full = a.cooldown_s * 1000 * cbCd();
    ctx.fillStyle = '#0c1529'; ctx.fillRect(x, y, 14, 14);
    ctx.fillStyle = cb.recast[a.id] ? '#ffffff' : left ? '#2e3a48' : M.gauge.colour; ctx.fillRect(x + 1, y + 1, 12, 12);
    if (left) { ctx.fillStyle = '#5a6478'; ctx.fillRect(x + 1, y + 1 + Math.round(12 * (1 - left / full)), 12, Math.round(12 * left / full)); }
    ctx.font = 'bold 7px ui-monospace, monospace'; ctx.fillStyle = '#0c1529'; ctx.fillText(['I', 'II', 'III', 'A'][i], x + (i === 2 ? 2 : i === 1 ? 4 : 5), y + 10);
  });
  cbBossBar(ctx);
  ctx.restore();
  const sts = cb.enemies.filter(e => !e.dead).length, boss = BOSSES[cbFoe()];
  if (!cbEnv) $('cbInfo').textContent = `combo ${cb.combo + 1}/3 · ${M.gauge.name} ${cb.gauge}/3 · Step ${cb.steps}/${M.step.charges}${cb.counter ? ' · COUNTER' : ''}${h.mode ? ' · ' + h.mode : ''} · ${boss ? `${boss.name}${sts ? '' : ' cleansed'}` : `${sts} ${cbFoe() === 'orc' ? 'orcs' : 'dummies'}`}`;
}
// how a class is played, and its Arts
function cbHelpFor(M) {
  const C = M.combo, S = M.step, key = (...ks) => ks.map(k => `<kbd>${k}</kbd>`).join(' ');
  const say = rows => rows.map(([name, keys, text]) => `<div><dt>${name} ${keys}</dt><dd>${text}</dd></div>`).join('');
  return [say([
    ['Move', key('W', 'A', 'S', 'D'), 'Hold the mouse or a finger on the field to walk there.'],
    ['Attack', key('J'), `Tap for the combo: ${C.map(m => m.name).join(', ')}${C[2].crowd ? ` (${C[2].crowd.name} on a crowd)` : ''}. Hold for ${M.charge.half.name}, longer for ${M.charge.full.name}.`],
    ['Step', key('K'), `${S.name}${S.attack ? `: ${S.attack.what}` : ''}. It cancels anything, and the combo carries on. Step as a swing lands for ${S.perfect}: the next tap is a counter that crits.`],
    ['Arts', key('1', '2', '3', '4'), `Finishers, full charges and Perfect Steps fill ${M.gauge.name}. At 3 the next Art is Surged.`],
    ['Position', '', `${M.position[0].toUpperCase() + M.position.slice(1)}.`],
    ['Reaction', '', `${M.reaction.name}: ${M.reaction.trigger}.`],
  ]), say(M.arts.map((a, i) => [a.name, `${key(i + 1)} <small>${a.cooldown_s} s</small>`, `${a.does[0].toUpperCase() + a.does.slice(1)}. <i>Surged:</i> ${a.surged}.`]))];
}
function cbHelp() {
  const M = cbMoves(), [how, arts] = cbHelpFor(M);
  $('cbTitle').textContent = `How to play the ${M.class}`;
  $('cbHelpText').innerHTML = how; $('cbArts').innerHTML = arts;
  M.arts.forEach((a, i) => { $('cbArt' + i).innerHTML = `<kbd>${i + 1}</kbd> ${a.name}`; });
}
function fitCombat() {
  if (state.tab !== 'combat') return;
  fitStage($('cbCanvas'));
  if (fitCombat.wide === innerWidth) return;
  fitCombat.wide = innerWidth;
  roomFor($('cbHelpText'), Object.values(ARTS.moves).map(M => cbHelpFor(M)[0]));       // what stands under it keeps its place, whatever the class
}
function cbClassChanged() {
  const st = cbStance(), ws = CLASSES.find(c => c[1] === st)[2];
  $('cbWeapon').innerHTML = ws.map(w => `<option value="${w}">${titled(w)}</option>`).join('');
  $('cbWeapon').value = ws.includes(STANCE_PICK[st]) ? STANCE_PICK[st] : ws[ws.length - 1];
  cb = null; cbReset(); cbHelp(); cbLog(`—— ${cbMoves().class} ——`);
}
const STANCE_PICK = { knight: 'broadsword', heavy: 'great-axe', daggers: 'twin-knives', bow: 'longbow', staff: 'orb-staff', crossbow: 'arbalest' };
function setupCombat() {
  const c = $('cbCanvas');
  c.width = STAGE.W; c.height = STAGE.H;
  cbCtx = c.getContext('2d'); cbCtx.imageSmoothingEnabled = false;
  cbOff = document.createElement('canvas'); cbOff.width = W; cbOff.height = H;
  $('cbClass').innerHTML = Object.entries(ARTS.moves).map(([st, m]) => `<option value="${st}">${m.class}</option>`).join('');
  $('cbClass').value = 'knight';
  $('cbClass').onchange = cbClassChanged;
  cbClassChanged();
  const manual = () => { if (cbDemo) { cbDemo = false; $('cbDemo').classList.remove('on'); cbReset(); cbLog('—— your turn ——'); } };
  const btn = $('cbAttack');
  btn.onpointerdown = e => { e.preventDefault(); manual(); cbDown(); };
  btn.onpointerup = btn.onpointerleave = () => cbUp();
  btn.oncontextmenu = e => e.preventDefault();         // a long press charges
  $('cbStep').onclick = () => { manual(); cbStep(); };
  for (let i = 0; i < 4; i++) $('cbArt' + i).onclick = () => { manual(); cbArt(i); };
  $('cbDemo').onclick = () => { cbDemo = !cbDemo; $('cbDemo').classList.toggle('on', cbDemo); cbReset(); };
  $('cbReset').onclick = () => cbReset();
  const at = e => { const r = c.getBoundingClientRect(), z = STAGE.H / r.height; return [(e.clientX - r.left) * z + STAGE.X, (e.clientY - r.top) * z]; };
  c.onpointerdown = e => { manual(); cbPointer = at(e); c.setPointerCapture(e.pointerId); };
  c.onpointermove = e => { if (cbPointer) cbPointer = at(e); };
  c.onpointerup = c.onpointercancel = () => { cbPointer = null; };
  const MOVE = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'];
  let tabbed = false;                                  // whoever reaches a control by Tab works it with the keys; after a click they play
  window.addEventListener('pointerdown', () => { tabbed = false; }, true);
  window.addEventListener('keydown', e => {
    if (e.code === 'Tab') tabbed = true;
    if (state.tab !== 'combat' || (tabbed && (e.code === 'Space' || e.target.matches('select, input[type=range]')))) return;
    if (MOVE.includes(e.code)) { e.preventDefault(); if (!e.repeat) manual(); cbKeys.add(e.code); return; }
    if (e.repeat) return;
    if (e.code === 'KeyJ' || e.code === 'Space') { e.preventDefault(); manual(); cbDown(); }
    if (e.code === 'KeyK' || e.code === 'ShiftLeft' || e.code === 'ShiftRight') { e.preventDefault(); manual(); cbStep(); }
    const n = ['Digit1', 'Digit2', 'Digit3', 'Digit4'].indexOf(e.code);
    if (n >= 0) { e.preventDefault(); manual(); cbArt(n); }
  });
  window.addEventListener('keyup', e => {
    cbKeys.delete(e.code);
    if (state.tab === 'combat' && (e.code === 'KeyJ' || e.code === 'Space')) cbUp();
  });
  window.addEventListener('blur', () => cbKeys.clear());
}
