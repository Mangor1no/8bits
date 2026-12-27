// Keeper of the Light preview page: what every Light Art does (ART), the story Arts.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const ART = {
  // Knight
  'chain-of-dawn'(a, s) {
    const h = cb.hero, [hx, hy] = cbHand(), deg0 = cbShotDeg(hx, hy, a.range_tiles), hooked = [];
    // each chain locks onto its own enemy in front of him (nearest first); any left over fan out
    const n = s ? 5 : 3, front = alive().filter(e => dist(e, h) <= T(a.range_tiles) && Math.abs(angDiff(angTo(h, e), deg0)) <= 75)
      .sort((p, q) => dist(p, h) - dist(q, h)).slice(0, n);
    const degs = front.map(e => { const [bx, by] = body(e); return Math.atan2(by - hy, bx - hx) * 180 / Math.PI; });
    for (let k = 0; degs.length < n; k++) degs.push(deg0 + [-28, 28, -56, 56, 0][k]);
    let pulledIn = false;
    cbDim(900, 0.3);
    for (const deg of degs) {
      cbShot({ name: 'dawn-hook', x: hx, y: hy, deg, range: T(a.range_tiles), chain: true, onHit: (e, sh) => {
        cbImpact('dawn-hit', e.x, e.y - 14);
        cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'gold', m: { applies: 'Dazzle, taunt' }, src: [e.x, e.y], kb: 0 });
        if (e.big) {                                 // a big one pulls him to it
          if (pulledIn) return; pulledIn = true;
          const [ux, uy] = uv(angTo(h, e)), d = Math.max(0, dist(h, e) - 18);
          cbSlide(h.x + ux * d, h.y + uy * d, 180); cbLog('  the big one pulls him in');
          return;
        }
        const k = hooked.length; hooked.push(e);
        const [ux, uy] = uv(h.aim + [0, -50, 50, -100, 100][k % 5]);   // a pile round his feet, in front
        e.yank = { g0: cb.g, ms: 200, fx: e.x, fy: e.y, tx: h.x + ux * 17, ty: h.y + uy * 13 };
      } });
    }
    cbAt(cb.g + 470, () => {                         // they land: a shockwave of light round him
      if (!hooked.length && !pulledIn) return;
      cbImpact('bell-ring', h.x, h.y - 14);
      cb.shake = { from: cb.real, ms: 200, amp: 3 };
      for (const o of alive()) if (dist(o, h) < T(1.8)) cbHit(o, { what: 'Chains slam', dmg: a.slam_damage * 100, tier: 'heavy', el: 'gold', m: { applies: 'Dazzle' }, src: [h.x, h.y], kb: 0 });
      if (hooked.length > 1) cbLog(`  ${hooked.length} dragged in: set up for the Dawn Wheel`);
    });
  },
  'dawn-shield'(a, s) {
    const h = cb.hero, [hx, hy] = cbHand();
    const sh = { x: hx, y: hy + 14, state: 'fly', hit: new Set(), n: 0, target: cbNearest(h, T(7)), until: cb.g + 20000, px: hx, py: hy + 14 };
    sh.fx = VFX['dawn-disc'] ? cbVfx('dawn-disc', sh.x, sh.y - 14, { until: cb.g + 20000 }) : null;
    const speed = 13 * 16 / 1000;
    const goHome = () => { if (sh.state !== 'home') { sh.state = 'home'; sh.homeHit = new Set(); delete cb.recast['dawn-shield']; } };
    sh.update = (dt) => {
      if (sh.fx) {                                   // the disc of light follows it, its trail behind
        if (Math.hypot(sh.x - sh.px, sh.y - sh.py) > 0.3) sh.fx.dir = dir8(Math.atan2(sh.y - sh.py, sh.x - sh.px) * 180 / Math.PI);
        sh.px = sh.x; sh.py = sh.y; sh.fx.x = sh.x; sh.fx.y = sh.y - 14;
        if (sh.until <= cb.g) sh.fx.until = cb.g;
      }
      if (sh.state === 'fly') {
        if (!sh.target || sh.target.dead) { const [ux, uy] = uv(h.aim); sh.x += ux * speed * dt; sh.y += uy * speed * dt; if (dist(sh, h) > T(5)) sh.hang(); return; }
        const d = dist(sh, sh.target), k = Math.min(1, speed * dt / d);
        sh.x += (sh.target.x - sh.x) * k; sh.y += (sh.target.y - sh.y) * k;
        if (d < 8) {
          const e = sh.target; sh.hit.add(e); sh.n++;
          cbImpact('dawn-hit', e.x, e.y - 14);
          cbHit(e, { what: a.name, dmg: a.damage * 100, tier: 'heavy', el: 'gold', m: { applies: 'Dazzle, taunt' }, src: [sh.x - 4, sh.y] });
          sh.target = sh.n < a.bounces ? cbNearest(e, T(4), sh.hit) : null;
          if (!sh.target) sh.hang();
        }
      } else if (sh.state === 'hang') {
        if (s && cb.g >= (sh.sawAt || 0)) { sh.sawAt = cb.g + 300; for (const e of alive()) if (dist(e, sh) < 16) { cbImpact('slash-hit', e.x, e.y - 14); cbHit(e, { what: 'Shield saw', dmg: 40, tier: 'light', el: 'gold', src: [sh.x, sh.y], quiet: true }); } }
        if (cb.g >= sh.hangUntil) goHome();
      } else {
        const d = dist(sh, h), k = Math.min(1, speed * 1.4 * dt / Math.max(d, 1));
        sh.x += (h.x - sh.x) * k; sh.y += (h.y - sh.y) * k;
        for (const e of alive()) if (!sh.homeHit.has(e) && dist(e, sh) < 12) { sh.homeHit.add(e); cbImpact('dawn-hit', e.x, e.y - 14); cbHit(e, { what: 'Dawn Shield home', dmg: a.return_damage * 100, tier: 'heavy', el: 'gold', src: [sh.x, sh.y] }); }
        if (d < 6) { sh.until = 0; if (sh.fx) sh.fx.until = cb.g; }
      }
    };
    sh.hang = () => { sh.state = 'hang'; sh.hangUntil = cb.g + (s ? 4000 : a.auto_ms); cb.recast['dawn-shield'] = goHome; cbLog('  the shield hangs: Art II again calls it home'); };
    if (!sh.fx) sh.draw = ctx => projFrame(ctx, 'dawn-shield', 0, Math.floor(cb.g / 60) % 8, sh.x, sh.y - 14);
    sh.sortY = () => sh.y;
    cb.objs.push(sh);
  },
  'sanctuary-bell'(a, s) {
    const h = cb.hero, tgt = cbNearest(h, T(6)), [ux, uy] = uv(h.aim);
    let x = tgt ? tgt.x : h.x + ux * T(a.at_tiles), y = tgt ? tgt.y + 2 : h.y + uy * T(a.at_tiles);   // right on top of them
    x = Math.max(CB.L + 30, Math.min(CB.R - 30, x)); y = Math.max(CB.TOP + 40, Math.min(CB.H - 14, y));
    const g0 = cb.g, ms = 1000 / 16;
    const bell = { x, y, g0, until: g0 + a.lasts_s * 1000, ringG: -1e9, ringNext: g0 + 1000, bell: true };
    bell.ring = why => {
      bell.ringG = cb.g; cbVfx('bell-ring', x, y);
      for (const e of alive()) if (dist(e, bell) < T(2)) cbHit(e, { what: 'Bell rings', dmg: a.ring_damage * 100, tier: 'light', el: 'gold', src: [x, y], quiet: why !== 'struck' });
      if (s) cbLog('  the bell rings · Lio healed 3%'); else if (why === 'struck') cbLog('  the bell rings (struck)');
    };
    cbVfx('dawn-pillar', x, y, { delay: 2 * ms }); cbDim(1600, 0.4);
    cbAt(g0 + 4 * ms, () => {
      cb.shake = { from: cb.real, ms: 260, amp: 4 }; cb.stopUntil = Math.max(cb.stopUntil, cb.real + 80);
      cbVfx('bell-ring', x, y); cbImpact('judgement', x, y - 14);
      if (VFX['dawn-ground']) cbVfx('dawn-ground', x, y, { until: bell.until });
      for (const e of alive()) if (dist(e, bell) <= T(a.crush_tiles)) cbHit(e, { what: 'Bell lands', dmg: a.crush_damage * 100, tier: 'crushing', el: 'gold', src: [x, y - 20], stun: a.stun_ms, kb: 0 });
      for (const e of alive()) if (dist(e, bell) <= T(a.area_tiles)) { e.tauntTo = bell; e.tauntUntil = bell.until; cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'gold', src: [x, y] }); }
      cbLog('  every enemy within 3 tiles is taunted to the bell');
    });
    bell.update = () => { if (s && cb.g >= bell.ringNext) { bell.ringNext = cb.g + 1000; bell.ring('auto'); } };
    bell.blocks = (px, py, e) => e && Math.hypot(px - x, py - y) < 18;
    bell.struck = () => { if (cb.g - bell.ringG > 400) bell.ring('struck'); };
    const bv = VFX['dawn-bell'];
    const bellAt = () => {                           // it falls from the sky, then shakes when it rings
      const fall = Math.max(0, 1 - (cb.g - g0) / (4 * ms)), r = cb.g - bell.ringG;
      return [x + (r >= 0 && r < 300 ? Math.round(Math.sin(r / 25) * 2 * (1 - r / 300)) : 0), y - Math.round(160 * fall * fall)];
    };
    const bk = () => Math.floor((cb.g - g0) * (bv ? bv.fps : 16) / 1000);
    bell.draw = ctx => {
      if (bv) { const [bx, by] = bellAt(); vfxFrame(ctx, 'dawn-bell', 'back', bk(), null, bx, by); vfxFrame(ctx, 'dawn-bell', 'front', bk(), null, bx, by); return; }
      let f = Math.floor((cb.g - g0) / ms);
      if (f > 9) { const r = Math.floor((cb.g - bell.ringG) / ms); f = r >= 0 && r < 6 ? 4 + r : 13; }
      effectFrame(ctx, 'sanctuary-bell', 'front', f, 0, x, y);
    };
    bell.lights = () => bv ? [['dawn-bell', bk(), ...bellAt()]] : [];
    bell.sortY = () => y;
    cb.objs.push(bell);
  },
  'wickhaven-stand'(a, s) {
    const h = cb.hero, aim = h.aim, [ux, uy] = uv(aim), [px, py] = uv(aim + 90);
    const g0 = cb.g, march = T(a.march_tiles) * (s ? 2 : 1), marchMs = 900 * (s ? 2 : 1);
    const w = { cx: h.x + ux * 22, cy: h.y + uy * 22, g0, until: g0 + a.hold_ms + marchMs + 200, off: 0, pushed: new Set() };
    const GAP = 19, half = (a.shields - 1) / 2 * GAP;  // broad shields, shoulder to shoulder
    cbDim(a.hold_ms + marchMs + 600, 0.45);
    const rel = e => [(e.x - w.cx) * ux + (e.y - w.cy) * uy - w.off, (e.x - w.cx) * px + (e.y - w.cy) * py];
    w.update = () => {
      const k = Math.max(0, Math.min(1, (cb.g - g0 - a.hold_ms) / marchMs));
      w.off = march * k;
      for (const e of alive()) {
        const [d, l] = rel(e);
        if (Math.abs(l) > half + 8 || d < -8 || d > 12) continue;
        const nx = e.x + ux * (12 - d), ny = e.y + uy * (12 - d);   // held in front of the wall, and pushed with it; what is rooted, or on a rock, takes the crash and stays
        if (cbRooted(e) || noRoom(e, nx, ny)) { if (!w.pushed.has(e) && k > 0) { w.pushed.add(e); cbCrash(e, null, { dmg: a.damage * 100 }); } }
        else { e.x = nx; e.y = ny; }
      }
      if (!w.smites && cb.g >= g0 + a.hold_ms + marchMs - 500) {   // pillars of light fall on the line as it arrives
        w.smites = true;
        for (const i of [1, 3, 5]) cbVfx('dawn-smite', w.cx + ux * march + px * (i * GAP - half), w.cy + uy * march + py * (i * GAP - half), { delay: i * 15 });
      }
      if (k >= 1 && !w.burst) {
        w.burst = true; cb.shake = { from: cb.real, ms: 260, amp: 4 };
        for (const e of alive()) { const [d, l] = rel(e); if (Math.abs(l) < half + 12 && Math.abs(d) < 26) cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'gold', m: { applies: 'Dazzle' }, src: [e.x - ux * 10, e.y - uy * 10] }); }
        w.until = cb.g + 150;
      }
    };
    w.shields = () => Array.from({ length: a.shields }, (_, i) => [w.cx + ux * w.off + px * (i * GAP - half), w.cy + uy * w.off + py * (i * GAP - half), i]);
    const pane = VFX['dawn-pane'], pk = i => Math.floor(cb.g * (pane ? pane.fps : 10) / 1000) + i * 5;
    w.drawList = () => w.until - cb.g < 150 ? [] : w.shields().map(([x, y, i]) => ({ y, draw: ctx => {
      if (!pane) { effectFrame(ctx, 'ghost-shield', 'front', (Math.floor(cb.g / 100) + i * 3) % 8, 0, x, y); return; }
      vfxFrame(ctx, 'dawn-pane', 'back', pk(i), null, x, y); vfxFrame(ctx, 'dawn-pane', 'front', pk(i), null, x, y);
    } }));
    w.lights = () => !pane || w.until - cb.g < 150 ? [] : w.shields().map(([x, y, i]) => ['dawn-pane', pk(i), x, y]);
    cb.objs.push(w);
  },
  // Breaker
  'glacier-cleave'(a, s) {
    const h = cb.hero;
    if (VFX['glacier-cleave']) cbVfx('glacier-cleave', h.x, h.y, { dir: dir8(h.aim), follow: true }); else cbEffect('cleave', h.x, h.y, { follow: true, row: DIRS.indexOf(dirOf(h.aim)), from: 3, to: 7, fps: 20 });
    let n = 0;
    for (const e of alive()) if (dist(h, e) <= T(a.reach_tiles) + 8 && Math.abs(angDiff(angTo(h, e), h.aim)) <= a.arc_deg / 2 + 10) {
      cbImpact('smash-hit', e.x, e.y - 14); cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'frost', m: { applies: '2 Chill' }, src: [h.x, h.y], gauge: false }); n++;
    }
    const k = s ? 9 : a.pillars, span = s ? 200 : 140;
    for (let i = 0; i < k; i++) {
      const deg = h.aim - span / 2 + span * i / (k - 1), [ux, uy] = uv(deg);
      const x = h.x + ux * 34, y = h.y + uy * 30;
      if (blocked(x, y, 2)) continue;
      cb.objs.push(cbIcePillar(x, y, cb.g + i * 30, a));
    }
  },
  'frost-quake'(a, s) {
    const h = cb.hero, [ux, uy] = uv(h.aim), tgt = cbNearest(h, T(3));
    const d = tgt ? Math.max(0, Math.min(T(a.leap_tiles), dist(h, tgt) - 10)) : T(a.leap_tiles);
    cbSlide(h.x + ux * d, h.y + uy * d, 180);
    cbAt(cb.g + 180, () => {
      if (VFX['frost-slam']) cbVfx('frost-slam', h.x, h.y); else cbEffect('ground-slam', h.x, h.y, { fps: 14 });
      cb.shake = { from: cb.real, ms: 220, amp: 3 };
      for (const e of alive()) if (dist(h, e) <= T(a.area_tiles)) cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'frost', src: [h.x, h.y] });
      const n = s ? 12 : a.cracks, x0 = h.x, y0 = h.y, g0 = cb.g, seed = Math.random() * 1000;
      const cracks = Array.from({ length: n }, (_, i) => {
        const deg = h.aim + i * 360 / n; const pts = [[x0, y0]];
        for (let j = 1; j <= 6; j++) { const [cx, cy] = uv(deg + Math.sin(seed + i * 7 + j * 3) * 18); pts.push([x0 + cx * j * 10.5, y0 + cy * j * 8]); }
        return pts;
      });
      cb.objs.push({ ground: true, until: g0 + 1100, draw(ctx) {
        const grow = Math.min(1, (cb.g - g0) / 200);
        ctx.fillStyle = '#e8fbff';
        for (const pts of cracks) for (let j = 1; j < pts.length * grow; j++) {
          const [ax, ay] = pts[j - 1], [bx, by] = pts[j];
          for (let t = 0; t <= 1; t += 0.12) { const x = Math.round(ax + (bx - ax) * t), y = Math.round(ay + (by - ay) * t); ctx.fillStyle = '#2e6a9a'; ctx.fillRect(x - 1, y, 3, 1); ctx.fillStyle = '#a8ecff'; ctx.fillRect(x, y, 1, 1); }
        }
      } });
      for (const pts of cracks) for (const j of [3, 6]) if (!blocked(...pts[j])) cbVfx('frost-erupt', pts[j][0], pts[j][1], { delay: a.erupt_ms - 500 + j * 12 });
      cbAt(g0 + a.erupt_ms, () => {
        const hit = new Set();
        for (const pts of cracks) {                  // spikes all along every crack, not just where they show
          if (!VFX['frost-erupt']) for (const j of [3, 6]) if (!blocked(...pts[j])) cbImpact('avalanche-drop', pts[j][0], pts[j][1] - 14);
          for (let j = 1; j < pts.length; j++) {
            const p = { x: pts[j - 1][0], y: pts[j - 1][1] }, q = { x: pts[j][0], y: pts[j][1] };
            for (const e of alive()) if (!hit.has(e) && segDist(e, p, q)[0] < 12 + (e.r || 0)) { hit.add(e); cbHit(e, { what: 'Quake spikes', dmg: a.erupt_damage * 100, tier: 'heavy', el: 'frost', m: { applies: '2 Chill' }, src: [x0, y0] }); }
          }
        }
        cb.shake = { from: cb.real, ms: 160, amp: 2 };
      });
    });
  },
  'blizzard'(a, s) {
    const h = cb.hero;
    h.mode = 'blizzard'; h.modeUntil = cb.g + a.lasts_s * 1000;
    const st = { size: s ? 2 : 0, hits: 0, next: cb.g, until: h.modeUntil + 500 };      // (it ends itself, below; gone before that, it left him in the storm for good)
    if (VFX.blizzard) cbVfx('blizzard', h.x, h.y, { follow: true, until: h.modeUntil }); else cbEffect('whirlwind', h.x, h.y, { follow: true, loop: true, until: h.modeUntil, fps: 16 });
    st.update = () => {
      const r = a.sizes_px[st.size];
      for (const e of alive()) { const d = dist(e, h); if (d < r + 20 && d > 8 && !e.big) { const [ux, uy] = uv(angTo(e, h)); const nx = e.x + ux * 0.6, ny = e.y + uy * 0.6; if (!blockedFor(e, nx, ny)) { e.x = nx; e.y = ny; } } }
      if (cb.g >= st.next) {
        st.next = cb.g + a.tick_ms;
        for (const e of alive()) if (dist(e, h) <= r + 6) {
          cbHit(e, { what: 'Blizzard', dmg: a.damage * 100, tier: 'light', el: 'frost', src: [h.x, h.y], quiet: true });
          if (++st.hits >= a.grow_every && st.size < 2) { st.size++; st.hits = 0; cbLog(`  the storm grows (${st.size + 1}/3)`); }
        }
      }
      if (cb.g >= h.modeUntil && !st.done) {
        st.done = true; h.mode = null; st.until = 0;
        cbImpact('ice-burst', h.x, h.y - 14);
        for (const e of alive()) if (dist(e, h) <= r + 14) cbHit(e, { what: 'Blizzard burst', dmg: a.end_damage * 100, tier: a.tier, el: 'frost', kb: 2, crash: true, src: [h.x, h.y] });
      }
    };
    st.draw = ctx => {                               // the snow round him
      const r = a.sizes_px[st.size], n = 10 + st.size * 6;
      for (let k = 0; k < n; k++) {
        const ang = cb.g * 0.012 + k * 6.283 / n, rr = r * (0.6 + 0.4 * ((k * 37) % 10) / 10);
        const x = Math.round(h.x + Math.cos(ang) * rr), y = Math.round(h.y - 10 + Math.sin(ang) * rr * 0.55);
        ctx.fillStyle = k % 3 ? '#e8fbff' : '#a8ecff'; ctx.fillRect(x, y, k % 4 ? 1 : 2, k % 4 ? 1 : 2);
      }
    };
    st.over = true;
    cb.objs.push(st);
  },
  'avalanche'(a, s) {
    const g0 = cb.g, hitDown = new Set(), hitUp = new Set();
    cbDim(a.roll_ms * (s ? 2 : 1) + 900, 0.4);
    const roll = (from, to, t0, set, row) => ({ until: t0 + a.roll_ms + 100, over: true, update() {
      const k = (cb.g - t0) / a.roll_ms; if (k < 0) return;
      this.fy = from + (to - from) * Math.min(1, k);
      if (VFX['snow-front']) { this.fx ??= (cb.narrow ? [CB.MID] : [CB.MID - 190, CB.MID + 190, CB.MID]).map(x => cbVfx('snow-front', x, this.fy, { until: t0 + a.roll_ms + 100 })); this.fx.forEach((f, i) => { f.y = this.fy + (to > from ? 0 : 20) + (i === 2 ? 4 : 0); }); }          // (they overlap, or there is a gap in it)
      for (const e of alive()) if (!set.has(e) && Math.abs(e.y - this.fy) < 10) {
        set.add(e);
        cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'frost', src: [e.x, e.y - (to - from) * 0.1], note: 'buried: a statue', kb: 0 });
        if (!e.dead) { e.statueUntil = cb.g + a.statue_s * 1000; cbFreeze(e, a.statue_s * 1000); }
      }
    }, draw(ctx) {
      if (this.fy === undefined) return;
      const f = Math.floor(cb.g / 83) % 8;
      const [L, W, T] = cb.narrow ? [CB.L, CB.W, CB.TOP] : [STAGE.X, STAGE.W, 0]; ctx.globalAlpha = 0.3; ctx.fillStyle = '#eef8ff';          // (snow in the air, over all that is seen)
      if (to > from) ctx.fillRect(L, T, W, Math.max(0, this.fy - T - 20)); else ctx.fillRect(L, this.fy, W, CB.H - this.fy);
      ctx.globalAlpha = 1;
      if (!VFX['snow-front']) for (let x = CB.L + 12; x < CB.R + 20; x += 38) effectFrame(ctx, 'avalanche-front', 'front', (f + x) % 8, 0, x, Math.round(this.fy));
      void row;
    } });
    cb.objs.push(roll(CB.TOP, CB.H + 30, g0, hitDown));
    cb.shake = { from: cb.real, ms: a.roll_ms, amp: 2 };
    if (s) cb.objs.push(roll(CB.H + 30, CB.TOP, g0 + a.roll_ms + 300, hitUp));
  },
  // Assassin
  'fox-step'(a, s) {
    const h = cb.hero;
    if (s) { cb.foxFreeUntil = cb.g + 4000; cbLog('  no cooldown for 4 s'); }
    const kills0 = cb.killsSince || 0;
    const ms = cbDash({ name: a.name, tiles: a.tiles, through: true, trail: 'fox-step', impact_on_target: 'blood-hit' },
      { what: a.name, tier: a.tier, dmg: a.damage * 100, el: 'hearth' });
    cbAt(cb.g + ms + 10, () => { if ((cb.killsSince || 0) > kills0) { cb.cds['fox-step'] = cb.g; cbLog('  a kill: Fox Step RESETS'); } });
    void h;
  },
  'thousand-cuts'(a, s) {
    const h = cb.hero, targets = alive().filter(e => dist(e, h) <= T(a.reach_tiles) + 8).sort((p, q) => dist(p, h) - dist(q, h));
    if (!targets.length) { cbLog('  nobody within 3 tiles'); return; }
    const stop = a.stop_ms, cuts = a.cuts * (s ? 2 : 1);
    cb.timestopUntil = cb.g + stop; h.inv = cb.g + stop + 100; cbDim(stop + 700, 0.35);
    const step = stop / (targets.length + 1);
    targets.forEach((e, i) => cbAt(cb.g + step * (i + 1), () => {
      cb.ghosts.push({ x: h.x, y: h.y, face: h.face, g0: cb.g, ms: stop + 500 });
      const [ux, uy] = uv(angTo(h, e)), x = e.x + ux * 12, y = e.y + uy * 10;
      if (!blocked(x, y, 4)) { h.slide = null; h.x = x; h.y = y; }
      h.aim = angTo(h, e) + 180; h.face = dirOf8(angTo(h, e)); cbPlay('attack', 3, 5, 40);
    }));
    cbAt(cb.g + stop, () => {
      cbLog('  …every cut lands at once');
      for (const e of targets) { cbImpact('blood-cuts', e.x, e.y - 14); cbImpact('blood-hit', e.x, e.y - 14, 120); cbHit(e, { what: a.name, dmg: a.damage * 100 * cuts, tier: a.tier, el: 'blood', m: { applies: cuts >= 2 ? '2 Rend' : '1 Rend' }, src: [h.x, h.y] }); e.rend = Math.min(9, e.rend + cuts - 2); }
      cb.stopUntil = cb.real + 160;
      if (s) cbAt(cb.g + 400, () => { for (const gh of cb.ghosts) { const e = cbNearest(gh, T(3)); if (e) { cbImpact('slash-hit', e.x, e.y - 14); cbHit(e, { what: 'After-image', dmg: 60, tier: 'light', el: 'blood', src: [gh.x, gh.y], quiet: true }); } } });
    });
  },
  'red-fox'(a, s) {
    cb.redFox = { until: cb.g + a.lasts_s * 1000, clones: s ? 2 : 1 };
    cbImpact('shadow-step', cb.hero.x, cb.hero.y - 14);
    cb.redFox.fx = cbVfx('red-fox', cb.hero.x, cb.hero.y, { follow: true, under: true, until: cb.redFox.until });
    cbLog('  a shadow fox runs beside him: every hit lands twice');
  },
  'pack-hunt'(a, s) {
    const h = cb.hero;
    cb.moon = { until: cb.g + 3500 }; cbDim(3500, 0.5);
    let sent = 0;
    const send = (fx, fy, not) => {
      if (sent >= a.max_foxes) return;
      const e = alive().filter(o => !not.has(o)).sort((p, q) => p.hp / p.max - q.hp / q.max)[0];
      if (!e) return;
      sent++;
      const deg = Math.atan2(e.y - 14 - fy, e.x - fx) * 180 / Math.PI;
      cbShot({ name: 'spirit-fox', x: fx, y: fy, deg, range: Math.hypot(e.x - fx, e.y - 14 - fy) + 30, pierce: true, ghost: true, onHit: (o) => {
        if (o.hp / o.max < a.execute_below) {
          cbImpact('execute', o.x, o.y - 14); cb.stopUntil = cb.real + 90; cb.tint = { until: cb.real + 90, colour: '#ff2a2a' };
          cbHit(o, { what: 'EXECUTE', dmg: o.hp, tier: 'crushing', el: 'blood', src: [fx, fy] });
        } else { cbImpact('blood-hit', o.x, o.y - 14); cbHit(o, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'blood', src: [fx, fy] }); }
        if (o.dead) cbAt(cb.g + 120, () => send(o.x, o.y - 14, new Set([o])));
      } });
    };
    const n = s ? 5 : a.foxes, used = new Set();
    for (let i = 0; i < n; i++) cbAt(cb.g + i * 110, () => { const [hx, hy] = cbHand(); send(hx, hy, used); });
  },
  // Archer
  'pinning-shot'(a, s) {
    const h = cb.hero, [hx, hy] = cbHand(), carry = [];
    const shot = cbShot({ name: 'piercing-shot', x: hx, y: hy, deg: cbShotDeg(hx, hy, a.range_tiles), range: T(a.range_tiles), pierce: true, carry, onHit: (e, sh, idx) => {
      cbImpact('star-hit', e.x, e.y - 14);
      cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'star', src: [h.x, h.y], pierceIdx: idx, kb: 0 });
      if (!e.dead && !e.big && (s || carry.length === 0)) { carry.push(e); e.carried = { by: 'arrow' }; }
    }, onEnd: (sh, wall) => {
      for (const e of carry) { e.carried = null; if (e.dead) continue; e.pinnedUntil = cb.g + a.pin_ms; e.stunUntil = cb.g + a.pin_ms; cbImpact('arrow-stuck', e.x, e.y - 14); cbLog(`  PINNED${wall ? ' to the wall' : ''}: stunned 1.5 s, hits on it crit`); }
    } });
    void shot;
  },
  'split-arrow'(a, s) {
    const h = cb.hero, gens = a.generations + (s ? 1 : 0);
    const fire = (x, y, deg, gen, not) => cbShot({ name: 'volley-arrow', x, y, deg, range: T(gen ? 4 : 8), hits: new Set(not), onHit: (e, sh) => {
      cbImpact('star-spark', e.x, e.y - 14);
      cbHit(e, { what: gen ? `Split arrow ${gen}` : a.name, dmg: a.damage * 100, tier: 'light', el: 'star', src: [sh.x - 4, sh.y + 14], quiet: gen > 0 });
      if (gen < gens) for (const off of [-30, 0, 30]) fire(sh.x, sh.y, deg + off, gen + 1, [e]);
    } });
    const [hx, hy] = cbHand(); fire(hx, hy, cbShotDeg(hx, hy, 8), 0, []);
  },
  'venom-bloom'(a, s) {
    const h = cb.hero, tgt = cbNearest(h, T(6)), [ux, uy] = uv(h.aim);
    const spot = tgt ? { x: tgt.x, y: tgt.y } : { x: h.x + ux * T(4), y: h.y + uy * T(4) };
    const [hx, hy] = cbHand();
    const d = Math.hypot(spot.x - hx, spot.y - 14 - hy);
    cbShot({ name: 'venom-arrow', x: hx, y: hy, deg: Math.atan2(spot.y - 14 - hy, spot.x - hx) * 180 / Math.PI, range: d, ghost: true, onEnd: () => {
      cbImpact('venom-hit', spot.x, spot.y - 6);
      const plant = (x, y) => {
        if (blocked(x, y)) return;
        if (VFX['venom-bloom']) { cbVfx('venom-bloom', x, y, { hold: true, until: cb.g + a.lasts_s * 1000 }); cbVfx('venom-cloud', x, y + 2, { until: cb.g + a.lasts_s * 1000 }); }
        else cbEffect('venom-flower', x, y, { ground: true, loop: true, until: cb.g + a.lasts_s * 1000 });
        cb.objs.push({ x, y, ground: true, until: cb.g + a.lasts_s * 1000, next: cb.g + 200, update() {
          if (cb.g < this.next) return; this.next = cb.g + a.spit_ms;
          const rx = T(a.reach_tiles), ry = rx * 0.62;  // everything in the cloud (as wide as it is drawn), not one
          for (const e of alive()) if (((e.x - x) / (rx + (e.r || 0))) ** 2 + ((e.y - y) / (ry + (e.r || 0))) ** 2 <= 1) {
            cbImpact('venom-hit', e.x, e.y - 12); e.venom++;
            cbHit(e, { what: 'Venom cloud', dmg: a.damage * 100, tier: 'light', el: 'venom', src: [x, y], note: `Venom ${e.venom}`, quiet: e.venom > 1 });
          }
        } });
      };
      plant(spot.x, spot.y); if (s) plant(spot.x + 26, spot.y + 6);
    } });
  },
  'starfall'(a, s) {
    const h = cb.hero, [hx, hy] = cbHand();
    cbShot({ name: 'starshot', x: hx, y: hy, deg: -90, range: 400, ghost: true });
    cb.dark = { from: cb.g + 500, until: cb.g + a.delay_ms + 1600 + (s ? 900 : 0) };
    for (const x of cb.narrow ? [CB.MID] : [CB.MID - 120, CB.MID, CB.MID + 120]) cbVfx('star-rain', x, CB.H / 2 + 20, { delay: 400 });
    let extra = 0;
    const comet = e => {
      if (!e || e.dead) return;
      if (VFX['star-smite']) {                       // a pillar of starlight falls on it
        const x = e.x, y = e.y; cbVfx('star-smite', x, y);
        cbAt(cb.g + VFX['star-smite'].cues.hit * 1000, () => {
          if (e.dead) return;
          const marked = e.marked;
          cbHit(e, { what: 'Starfall', dmg: a.damage * 100 * (marked ? 1.6 : 1), tier: a.tier, el: 'star', src: [e.x, e.y - 30], crit: marked, note: marked ? 'Marked +60%' : '' });
          if (marked && extra < 6) { extra++; const o = alive()[Math.floor(Math.random() * alive().length)]; cbAt(cb.g + 150, () => comet(o)); }
        });
        return;
      }
      const x0 = e.x + 28, y0 = CB.TOP - 20, d = Math.hypot(e.x - x0, e.y - 14 - y0);
      cbShot({ name: 'starshot', x: x0, y: y0, deg: Math.atan2(e.y - 14 - y0, e.x - x0) * 180 / Math.PI, range: d, ghost: true, onEnd: () => {
        if (e.dead) return;
        const marked = e.marked;
        cbImpact('starburst', e.x, e.y - 14);
        cbHit(e, { what: 'Starfall', dmg: a.damage * 100 * (marked ? 1.6 : 1), tier: a.tier, el: 'star', src: [e.x, e.y - 30], crit: marked, note: marked ? 'Marked +60%' : '' });
        if (marked && extra < 6) { extra++; const o = alive()[Math.floor(Math.random() * alive().length)]; cbAt(cb.g + 150, () => comet(o)); }
      } });
    };
    const wave = t => cbAt(cb.g + t, () => alive().sort((p, q) => q.marked - p.marked).forEach((e, i) => cbAt(cb.g + i * 90, () => comet(e))));
    wave(a.delay_ms); if (s) wave(a.delay_ms + 900);
    void h;
  },
  // Mage: Arcane, lightning for the big hits
  'chain-lightning'(a, s) {
    const h = cb.hero, leaps = s ? 6 : a.leaps, hit = new Set(), [hx, hy] = cbHand();
    const zap = (x, y, e, k, what) => {
      cbBolt(x, y, e.x, e.y - 14, 260); cbImpact('arcane-hit', e.x, e.y - 14);
      cbHit(e, { what, dmg: (a.damage + a.grows * k) * 100, tier: a.tier, m: { applies: '1 Static' }, src: [x, y + 14] });
    };
    const ball = cb.objs.find(o => o.ball && !o.done && dist(o, h) < T(7));
    if (ball) {                                      // into the ball, and out to everything it holds
      cbLog('  Chain Lightning through the Ball Lightning');
      cbBolt(hx, hy, ball.x, ball.y - 22, 300);
      const held = alive().filter(e => dist(e, ball) < T(2.5));
      held.forEach((e, k) => cbAt(cb.g + 60 + k * 40, () => { if (!e.dead) zap(ball.x, ball.y - 22, e, 1, 'Chain through ball'); }));
      if (held.length) return;
    }
    const go = (x, y, e, k) => {
      if (!e || k >= leaps) {
        if (!k) { const [ux, uy] = uv(h.aim); cbBolt(x, y, x + ux * T(3), y + uy * T(3), 160); }     // into the air
        return;
      }
      hit.add(e); zap(x, y, e, k, k ? `Chain leap ${k}` : a.name);
      const fx = e.x, fy = e.y - 14;
      cbAt(cb.g + a.leap_ms, () => go(fx, fy, cbNearest({ x: fx, y: fy + 14 }, T(a.leap_tiles), hit), k + 1));
    };
    go(hx, hy, cbNearest(h, T(a.reach_tiles)), 0);
  },
  'storm-rune'(a, s) {
    // a rune circle drawn on the floor under the target: it slows and adds Static, then lightning falls into it.
    // Rune Burst or Lightning Lance landing on it sets it off at once. Surged: three in a row, going off one by one.
    const h = cb.hero, near = alive().sort((p, q) => dist(p, h) - dist(q, h)), [ux, uy] = uv(h.aim), R = T(a.area_tiles);
    const first = near[0] && dist(near[0], h) < T(7) ? { x: near[0].x, y: near[0].y } : { x: h.x + ux * T(4), y: h.y + uy * T(4) };
    const spots = (s ? [0, 1, 2] : [0]).map(k => ({
      x: Math.max(CB.L + R, Math.min(CB.R - R, first.x + ux * k * R * 2)),
      y: Math.max(CB.TOP + R * 0.6 + 8, Math.min(CB.H - R * 0.6, first.y + uy * k * R * 1.2)) }));
    const drawMs = VFX['rune-draw'] ? VFX['rune-draw'].duration * 1000 : 300, hotMs = 500;
    const lead = VFX['cp-thunder'] ? VFX['cp-thunder'].cues.hit * 1000 : 110;
    const runes = spots.map(({ x, y }, i) => {
      const r = { x, y, rune: true, ground: true, done: false, next: new Map(), fireAt: cb.g + a.arm_ms + i * 250 };
      r.until = r.fireAt + 800;
      r.inside = o => ((o.x - x) / R) ** 2 + ((o.y - y) / (R * 0.6)) ** 2 <= 1;
      r.anims = [cbVfx('rune-draw', x, y), cbVfx('rune', x, y, { delay: drawMs, until: r.fireAt - hotMs }),
                 cbVfx('rune-hot', x, y, { delay: r.fireAt - hotMs - cb.g, until: r.fireAt })].filter(Boolean);
      r.update = () => {
        if (r.done) return;
        for (const e of alive()) if (r.inside(e)) {
          e.slowUntil = cb.g + 200;
          if (cb.g >= (r.next.get(e) || 0)) { r.next.set(e, cb.g + a.tick_ms); cbHit(e, { what: a.name, dmg: a.tick_damage * 100, tier: 'light', m: { applies: '1 Static' }, src: [x, y], quiet: true, kb: 0 }); }
        }
        if (cb.g >= r.fireAt) r.fire();
      };
      r.struck = () => r.fire('set off by Rune Burst');
      r.fire = why => {
        if (r.done) return;
        r.done = true; r.until = cb.g + 800;
        for (const an of r.anims) an.until = cb.g;
        if (why) cbLog(`  the Storm Rune is ${why}`);
        cbVfx('rune-fire', x, y);
        cbVfx('cp-thunder', x, y);
        for (let k = 0; k < 6; k++) { const t = (k / 6) * Math.PI * 2 - Math.PI / 2; cbBolt(x + Math.cos(t) * R, y + Math.sin(t) * R * 0.6, x, y - 4, 170); }
        cbDim(700, 0.4);
        cbAt(cb.g + lead, () => {
          cb.shake = { from: cb.real, ms: 220, amp: 4 }; cb.stopUntil = Math.max(cb.stopUntil, cb.real + 90);
          const ball = cb.objs.find(o => o.ball && !o.done && r.inside(o));
          if (ball) { cbLog('  the rune bursts the Ball Lightning: a RING of lightning'); ball.burst(true); }
          for (const o of alive()) if (r.inside(o)) cbHit(o, { what: a.name, dmg: a.damage * 100, tier: a.tier, m: { applies: '2 Static' }, stun: a.stun_ms, src: [x, y] });
        });
        const nx = runes.find(o => !o.done);           // Surged: the next one goes off after it
        if (nx) nx.fireAt = Math.min(nx.fireAt, cb.g + 250);
      };
      return r;
    });
    cb.objs.push(...runes);
  },
  'ball-lightning'(a, s) {
    const h = cb.hero, tgt = cbNearest(h, T(6)), [ux, uy] = uv(h.aim), [px, py] = uv(h.aim + 90), R = T(a.pull_tiles);
    const make = (x, y) => {
      x = Math.max(CB.L + 24, Math.min(CB.R - 24, x)); y = Math.max(CB.TOP + 30, Math.min(CB.H - 14, y));
      const b = { x: h.x + ux * 12, y: h.y + uy * 12, tx: x, ty: y, ball: true, ground: true, until: cb.g + a.lasts_s * 1000, next: cb.g + a.tick_ms };
      b.anim = cbVfx('cp-arcane-orb', b.x, b.y, { until: b.until });
      b.update = (dt) => {
        if (b.mate && !b.mate.done && dist(b, b.mate) > 34) { const d = dist(b, b.mate); b.tx += (b.mate.x - b.x) / d * 0.008 * dt; b.ty += (b.mate.y - b.y) / d * 0.008 * dt; }
        const d0 = Math.hypot(b.tx - b.x, b.ty - b.y);   // it drifts out to its spot
        if (d0 > 1) { const v = Math.min(d0, 0.12 * dt); b.x += (b.tx - b.x) / d0 * v; b.y += (b.ty - b.y) / d0 * v; }
        b.anim.x = b.x; b.anim.y = b.y;
        for (const e of alive()) { const d = dist(e, b); if (d < R && d > 6 && !e.big) { e.x += (b.x - e.x) / d * 0.03 * dt; e.y += (b.y - e.y) / d * 0.03 * dt; } }
        if (cb.g >= b.next) {
          b.next = cb.g + a.tick_ms;
          alive().filter(e => dist(e, b) < R).sort((p, q) => dist(p, b) - dist(q, b)).slice(0, a.zaps).forEach(e => {
            cbBolt(b.x, b.y - 22, e.x, e.y - 14, 180);
            cbHit(e, { what: 'Ball Lightning', dmg: a.damage * 100, tier: 'light', m: { applies: '1 Static' }, src: [b.x, b.y], quiet: true, kb: 0 });
          });
          if (b.mate && !b.mate.done && b.x < b.mate.x) {   // lightning arcs between the two, and burns what it crosses
            cbBolt(b.x, b.y - 22, b.mate.x, b.mate.y - 22, 240);
            for (const e of alive()) if (segDist(e, { x: b.x, y: b.y }, b.mate)[0] < 12) cbHit(e, { what: 'Arc between balls', dmg: a.damage * 100, tier: 'light', m: { applies: '1 Static' }, src: [b.x, b.y], quiet: true, kb: 0 });
          }
        }
        if (cb.g >= b.until - 20 && !b.done) b.burst(false);
      };
      b.burst = big => {
        if (b.done) return; b.done = true; b.until = cb.g; b.anim.until = cb.g;
        cbVfx('cp-arcane-burst', b.x, b.y - 16);
        if (big) for (let k = 0; k < 8; k++) { const [cx, cy] = uv(k * 45 + 20); cbBolt(b.x, b.y - 22, b.x + cx * T(3), b.y - 8 + cy * T(3) * 0.6, 300); }
        for (const e of alive()) if (dist(e, b) < T(big ? 3 : 2))
          cbHit(e, { what: big ? 'Lightning ring' : 'Ball Lightning bursts', dmg: (big ? 2 : a.burst_damage) * 100, tier: 'crushing', m: { applies: '2 Static' }, stun: big ? 800 : 0, kb: 1, src: [b.x, b.y] });
      };
      cb.objs.push(b); return b;
    };
    const x = tgt ? tgt.x : h.x + ux * T(3), y = tgt ? tgt.y : h.y + uy * T(3);
    const b1 = make(x, y);
    if (s) { const b2 = make(x + px * T(3), y + py * T(3)); b1.mate = b2; b2.mate = b1; }
  },
  'tempest'(a, s) {
    const lead = VFX['cp-thunder'] ? VFX['cp-thunder'].cues.hit * 1000 : 110;
    const storm = t0 => cbAt(t0, () => {
      cbDim(a.storm_ms + 900, 0.85); cbLog('  the sky goes black: TEMPEST');
      const hit = new Set(), spots = alive().map(e => ({ e }));
      while (spots.length < a.strikes) spots.push({ x: CB.L + 20 + Math.random() * (CB.W - 40), y: CB.TOP + 36 + Math.random() * (CB.H - CB.TOP - 56) });
      spots.sort(() => Math.random() - 0.5).forEach((sp, i) => cbAt(cb.g + i * a.storm_ms / spots.length, () => {
        const x = sp.e ? (sp.e.dead ? sp.e.x : sp.e.x) : sp.x, y = sp.e ? sp.e.y : sp.y;
        cbVfx('cp-thunder', x, y);
        cbAt(cb.g + lead, () => {
          cb.shake = { from: cb.real, ms: 140, amp: 3 };
          for (const o of alive()) if (!hit.has(o) && Math.hypot(o.x - x, (o.y - y) / 0.6) < 22) {
            hit.add(o); cbHit(o, { what: a.name, dmg: a.damage * 100, tier: a.tier, m: { applies: '3 Static' }, stun: a.stun_ms, src: [x, y - 30] });
          }
        });
      }));
    });
    storm(cb.g); if (s) storm(cb.g + a.storm_ms + 500);
  },
  // Artificer
  'bouncing-bomb'(a, s) {
    const h = cb.hero, [hx, hy] = cbHand();
    const hop = (x, y, deg, len, n, last, child) => {
      let [ux, uy] = uv(deg);
      let tx = x + ux * len, ty = y + uy * len;
      if (blocked(tx, ty, 4)) {                       // bounce off the wall
        if (blocked(tx, y, 4)) ux = -ux; if (blocked(x, ty, 4)) uy = -uy;
        deg = Math.atan2(uy, ux) * 180 / Math.PI; tx = x + ux * len; ty = y + uy * len;
        if (blocked(tx, ty, 4)) { tx = x; ty = y; }
      }
      const g0 = cb.g, ms = 260;
      cb.objs.push({ until: g0 + ms, over: true, draw(ctx) {
        const k = Math.min(1, (cb.g - g0) / ms);
        projFrame(ctx, 'bellows-bomb', 0, Math.floor(cb.g / 60) % 8, x + (tx - x) * k, y + (ty - y) * k - 10 - 22 * 4 * k * (1 - k));
      } });
      cbAt(g0 + ms, () => {
        const big = n === last;
        cbImpact(big ? 'cp-bomb' : 'bomb-pop', tx, ty - 14);     // the last bounce: the CraftPix circle blast
        if (big) cb.shake = { from: cb.real, ms: 200, amp: 3 };
        for (const e of alive()) if (Math.hypot(e.x - tx, e.y - ty) < T(big ? a.final_blast_tiles : a.blast_tiles) + (e.r || 0)) cbHit(e, { what: big ? `${a.name} blast` : 'Bomb bounce', dmg: (big ? a.final_damage : a.damage) * 100, tier: big ? 'heavy' : 'light', m: { applies: big ? '2 Burn' : '' }, src: [tx, ty] });
        if (!big) hop(tx, ty, deg, T(a.hop_tiles), n + 1, last, child);
        else if (s && !child) for (const off of [-50, 0, 50]) hop(tx, ty, deg + off, T(1.2), 0, 0, true);
      });
    };
    hop(hx, hy + 14, h.aim, T(3), 0, a.bounces);
  },
  'ballista-turret'(a, s) {
    const h = cb.hero, [ux, uy] = uv(h.aim);
    let x = h.x + ux * 20, y = h.y + uy * 20; if (blocked(x, y, 6)) { x = h.x; y = h.y + 2; }
    const live = cb.turrets.filter(t => cb.g < t.until);
    if (live.length >= a.max) live[0].until = cb.g;
    const g0 = cb.g;
    const t = { x, y, g0, until: g0 + a.lasts_s * 1000, next: g0 + 600, dir: 'down', firing: -1e9, surged: s };
    t.update = () => {
      if (cb.g < t.next) return; t.next = cb.g + a.fire_ms;
      const e = cbNearest(t, T(7)); if (!e) return;
      const deg = Math.atan2(e.y - 14 - (y - 18), e.x - x) * 180 / Math.PI; t.dir = dirOf(deg); t.firing = cb.g;
      const sp = ARTS.summons['ballista-turret'].bolt_spawn[t.dir];
      cbShot({ name: 'ballista-bolt', x: x - 24 + sp[0], y: y - 42 + sp[1], deg, range: T(7), pierce: true, onHit: (o, sh) => { cbImpact('ember-hit', o.x, o.y - 14); o.burn++; cbHit(o, { what: 'Turret bolt', dmg: a.damage * 100, tier: 'light', src: [x, y], quiet: true }); } });
    };
    t.blocks = (px, py, e) => e && Math.hypot(px - x, py - y) < 9;
    t.draw = ctx => {
      const e = cb.g - g0;
      if (e < 600) summonFrame(ctx, 'ballista-turret', 'build', Math.floor(e / 100), t.dir, x, y);
      else if (cb.g - t.firing < 400) summonFrame(ctx, 'ballista-turret', 'fire', Math.floor((cb.g - t.firing) / 100), t.dir, x, y);
      else summonFrame(ctx, 'ballista-turret', 'idle', Math.floor(cb.g / 150), t.dir, x, y);
    };
    t.sortY = () => y;
    cb.turrets.push(t); cb.objs.push(t);
    if (cb.turrets.filter(q => cb.g < q.until).length === 2 && !cb.beam) {   // the fire beam between two turrets
      cb.beam = { until: 1e12, over: true, next: 0, update() {
        const [p, q] = cb.turrets.filter(z => cb.g < z.until);
        if (!q) { this.until = 0; cb.beam = null; return; }
        if (cb.g < this.next) return; this.next = cb.g + a.beam_tick_ms / (p.surged || q.surged ? 2 : 1);
        for (const e of alive()) if (segDist(e, p, q)[0] < 7) { e.burn++; cbHit(e, { what: 'Fire beam', dmg: 20, tier: 'light', src: [e.x, e.y - 4], quiet: true }); }
      }, draw(ctx) {
        const [p, q] = cb.turrets.filter(z => cb.g < z.until); if (!q) return;
        const n = Math.ceil(dist(p, q) / 2);
        for (let i = 0; i <= n; i++) {
          const k = i / n, x2 = Math.round(p.x + (q.x - p.x) * k), y2 = Math.round(p.y - 16 + (q.y - p.y) * k + Math.sin(cb.g / 60 + i) * 0.8);
          ctx.fillStyle = (i + Math.floor(cb.g / 70)) % 3 ? '#ff9a2a' : '#ffe08a'; ctx.fillRect(x2, y2 - 1, 2, 3);
          if (i % 2) { ctx.fillStyle = '#c8401a'; ctx.fillRect(x2, y2 + 2, 2, 1); }
        }
      } };
      cb.objs.push(cb.beam); cbLog('  two turrets: a beam of fire joins them');
    }
  },
  'chain-mines'(a, s) {
    // a cluster on the ground: one on the target (the nearest enemy, or 3 tiles ahead) and the rest round it; a blast
    // sets off the mines next to it, so the chain ripples out through the cluster
    const h = cb.hero, [ux, uy] = uv(h.aim), tgt = cbNearest(h, T(6)), mines = [];
    const cx = tgt ? tgt.x : h.x + ux * T(3), cy = tgt ? tgt.y : h.y + uy * T(3), R = T(a.spread_tiles);
    const spots = [[0, 0], ...Array.from({ length: a.mines - 1 }, (_, k) => { const [rx, ry] = uv(h.aim + 45 + k * 360 / (a.mines - 1)); return [rx * R, ry * R * 0.7]; })];
    spots.forEach(([dx, dy], i) => {
      const x = cx + dx, y = cy + dy;
      if (blocked(x, y, 2)) return;
      const g0 = cb.g + i * 60, m = { x, y, i: mines.length, ground: true, until: g0 + 20000, blown: 0 }, x0 = h.x, y0 = h.y;
      m.update = () => { if (cb.g < g0 + 500 || m.blown) return; if (alive().some(e => dist(e, m) < 14 + (e.r || 0))) chain(m, 0); };
      m.draw = ctx => { if (cb.g < g0 + 300) { const k = (cb.g - g0) / 300; if (k > 0) projFrame(ctx, 'clockwork-mine', 0, 0, x0 + (x - x0) * k, y0 + (y - y0) * k - 4 - 20 * 4 * k * (1 - k)); } else if (!m.blown || m.blown < (s ? 2 : 1)) effectFrame(ctx, 'mine-armed', 'front', Math.floor(cb.g / 125) % 8, 0, x, y); };
      mines.push(m); cb.objs.push(m);
    });
    const blast = m => {
      m.blown++; cbImpact('bomb-pop', m.x, m.y - 14);
      for (const e of alive()) if (dist(e, m) < T(a.blast_tiles) + (e.r || 0)) cbHit(e, { what: `Chain mine ${m.i + 1}`, dmg: a.damage * 100, tier: a.tier, m: { applies: '2 Burn' }, src: [m.x, m.y] });
    };
    let loops = 0;
    const chain = (m, pass) => {                     // it blows, then its neighbours, then theirs
      if (m.blown !== pass) return;
      blast(m);
      const next = mines.filter(q => q.blown === pass && dist(q, m) <= R * 1.45);
      cbAt(cb.g + a.chain_ms, () => next.forEach(q => chain(q, pass)));
      if (s && loops === 0 && mines.every(q => q.blown)) { loops = 1; cbLog('  the chain runs back'); cbAt(cb.g + 300, () => chain(m, 1)); }
      if (mines.every(q => q.blown > loops)) for (const q of mines) q.until = cb.g + 100;
    };
  },
  'forge-titan'(a, s) {
    const h = cb.hero;
    h.mode = 'titan'; h.modeUntil = cb.g + a.lasts_s * 1000; h.titan0 = cb.g; h.titanSmash = -1e9; h.titanSurged = s;
    cb.shake = { from: cb.real, ms: 250, amp: 4 };
    cbImpact('titan-drop', h.x, h.y - 14); cbDim(1400, 0.4);
    cbLog('  he climbs into the forge mech (10 s): tap = punch, hold = fire breath, Step = rocket hop');
  },
  // the Story Arts (any weapon)
  'flare-slash'(a, s) {
    const h = cb.hero;
    if (!cbMelee()) {                                // a flare arrow from the bow, a flare bolt from the staff or crossbow
      const [hx, hy] = cbHand(), deg = cbShotDeg(hx, hy, a.range_tiles), n = s ? 3 : 1;
      for (let k = 0; k < n; k++) cbShot({ name: cbStance() === 'bow' ? 'flare-arrow' : 'flare-bolt', x: hx, y: hy, deg: deg + (k - (n - 1) / 2) * 14,
        range: T(a.range_tiles), pierce: true, onHit: (e, sh) => { cbImpact('dawn-hit', sh.x, sh.y); cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'gold', src: [h.x, h.y] }); } });
      return;
    }
    cbEffect('flare-slash', h.x, h.y, { follow: true, fps: 24, row: ['down', 'left', 'right', 'up'].indexOf(dirOf(h.aim)) });
    let n = 0;
    for (const e of alive()) if (dist(h, e) <= T(a.reach_tiles) + 8 + (e.r || 0) && Math.abs(angDiff(angTo(h, e), h.aim)) <= (s ? 180 : 75)) {
      cbImpact('dawn-hit', e.x, e.y - 14); cbHit(e, { what: a.name, dmg: a.damage * 100, tier: a.tier, el: 'gold', src: [h.x, h.y], gauge: n++ === 0 });
    }
  },
  'dawnbreaker-cut'(a, s) {
    const h = cb.hero, [ux, uy] = uv(h.aim);
    cbDim(900, 0.45); cb.shake = { from: cb.real, ms: 260, amp: 4 };
    cbEffect('dawnbreaker-cut', h.x, h.y, { follow: true, fps: 18, row: ['down', 'left', 'right', 'up'].indexOf(dirOf(h.aim)) });
    for (let k = 1; k <= (s ? 4 : 3); k++) cbAt(cb.g + k * 70, () => cbVfx('dawn-smite', h.x + ux * T(k * 0.9), h.y + uy * T(k * 0.9)));   // the light rolls on ahead
    for (const e of alive()) {
      const [dl, t] = segDist(e, h, { x: h.x + ux * T(a.reach_tiles), y: h.y + uy * T(a.reach_tiles) });
      if (dl <= 22 + (e.r || 0)) cbAt(cb.g + 70 + t * 210, () => { if (!e.dead) cbHit(e, { what: a.name, dmg: a.damage * 100, tier: 'crushing', el: 'gold', src: [h.x, h.y], kb: 1 }); });
    }
  },
  beacon(a, s) {
    const h = cb.hero, ms = a.lasts_s * 1000 * (s ? 1.5 : 1);
    cb.beaconUntil = cb.g + ms;
    cbVfx('dawn-pillar', h.x, h.y); cbDim(700, 0.35);
    cbEffect('beacon', h.x, h.y, { follow: true, loop: true, until: cb.g + ms, from: 0 });
    cbLog(`  his light flares: +10% damage and regen for ${ms / 1000} s`);
  },
};
// the Story Arts, learned in the story and usable with any weapon (hero-builds.md: Story Arts); the showcase casts them
const STORY_ARTS = [
  { id: 'flare-slash', name: 'Flare Slash', slot: 'Story (Ch 5)', cooldown_s: 6, action: 'attack', reach_tiles: 2, range_tiles: 7, damage: 1.6, tier: 'heavy',
    does: 'a gold arc of light: a sweep in front of him with a melee weapon, a piercing flare arrow from the bow, a flare bolt from the staff or crossbow', surged: 'a full circle, or three shots in a fan' },
  { id: 'dawnbreaker-cut', name: 'Dawnbreaker Cut', slot: 'Story (Arc 4)', cooldown_s: 12, action: 'attack', reach_tiles: 3.5, damage: 2.6, tier: 'crushing',
    does: "a huge arc of light that rolls on ahead of him, smiting everything in its path: the move he answers Aldric with", surged: 'it rolls a tile further' },
  { id: 'beacon', name: 'Beacon', slot: 'Story (Arc 8)', cooldown_s: 20, action: 'cast', lasts_s: 8,
    does: 'his light flares into a pillar and stays round him as an aura: +10% damage and regen while it lasts', surged: 'it lasts half as long again' },
];
function cbIcePillar(x, y, g0, a) {
  const p = { x, y, until: g0 + a.wall_s * 1000, sortY: () => y };
  p.blocks = (px, py, e) => e && Math.hypot(px - x, py - y) < 9;
  p.struck = () => {
    if (p.until <= cb.g) return; p.until = cb.g;
    cbImpact('ice-burst', x, y - 14);
    for (const e of alive()) if (Math.hypot(e.x - x, e.y - y) < 26) cbHit(e, { what: 'Ice shards', dmg: a.shatter_damage * 100, tier: 'heavy', el: 'frost', m: { applies: '1 Chill' }, src: [x, y] });
  };
  p.draw = ctx => { const f = Math.min(7, Math.floor((cb.g - g0) / 62)); if (f >= 0) effectFrame(ctx, 'ice-pillar', 'front', f, 0, x, y); };
  return p;
}
// the Forge Titan's own verbs
function cbTitanPunch() {
  const h = cb.hero; if (cb.g < h.busyUntil) return;
  cbAim(3); h.titanSmash = cb.g; h.busyUntil = cb.g + 420;
  cbAt(cb.g + 210, () => {
    cb.shake = { from: cb.real, ms: 120, amp: 2 };
    cbImpact('bomb-pop', h.x + uv(h.aim)[0] * 18, h.y + uv(h.aim)[1] * 14 - 14);
    for (const e of alive()) if (dist(h, e) <= T(2) + 6 && Math.abs(angDiff(angTo(h, e), h.aim)) <= 100) cbHit(e, { what: 'Titan punch', dmg: 200, tier: 'heavy', el: 'ember', m: { applies: '2 Burn' }, src: [h.x, h.y], kb: 1 });
    for (const o of cb.objs) if (o.struck && apart(cbAtObj(o, h.x, h.y), h) <= T(2) + 6) o.struck();
  });
}
function cbTitanBreath() {
  const h = cb.hero; cbAim(6);
  cbVfx('titan-breath', h.x, h.y - 2, { dir: dir8(h.aim), follow: true, until: cb.g + 700 });
  cbDo({ name: 'Fire breath', kind: 'shot', damage: 2.3, tier: 'crushing', projectiles: ['firebrand-bolt'], fan: [0], pierce: true, range_tiles: 6, leave: 'fire-line', leave_ms: 3000 });
  h.titanSmash = cb.g; h.busyUntil = cb.g + 300;
}
function cbTitanHop() {
  const h = cb.hero, mv = cb.move, moving = Math.hypot(mv[0], mv[1]) > 0.2;
  const deg = moving ? Math.atan2(mv[1], mv[0]) * 180 / Math.PI : h.aim;
  const [ux, uy] = uv(deg);
  cbImpact('smoke-hop', h.x, h.y - 10); h.inv = cb.g + 300;
  cbSlide(h.x + ux * T(3), h.y + uy * T(3), 300, { onEnd: () => {
    cbImpact('bomb-pop', h.x, h.y - 14); cb.shake = { from: cb.real, ms: 150, amp: 3 };
    for (const e of alive()) if (dist(e, h) < 26) cbHit(e, { what: 'Rocket hop', dmg: 100, tier: 'heavy', el: 'ember', src: [h.x, h.y], kb: 1 });
  } });
}
