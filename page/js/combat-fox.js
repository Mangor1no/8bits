// Keeper of the Light preview page: the Assassin's foxes of fox-fire (drawn by art/src/handdrawn/fox.py): the Red Fox that runs at his side and leaps at whoever he hits, and the pack that Ashfang sends.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const FOX_LEAP = { gathers: 33, flies: 95, ms: 330, high: 7 };      // the bite: it gathers itself, flies, and has landed again
const FOX_STRIDE = 74;                                               // px that one round of its gallop carries it

// a fox at (x, y) that looks along deg. mind(f, step): what it does as long as it isn't at somebody's throat
function foxNew(x, y, deg, mind) {
  const f = { x, y, deg, does: 'fox-run', from: cb.g + 110, since: cb.g, stride: 0, v: 0, lift: 0, leap: null, until: Infinity,
    // runs there, at up to `fast` px a second; how far it still is
    run(tx, ty, fast, step) {
      const d = Math.hypot(tx - this.x, ty - this.y); this.v += (fast - this.v) * Math.min(1, step / 90);
      const go = Math.min(d, this.v * step / 1000); if (d > 0.5) { this.x += (tx - this.x) / d * go; this.y += (ty - this.y) / d * go; }
      if (d > 3) this.deg = Math.atan2(ty - this.y, tx - this.x) * 180 / Math.PI;
      this.does = 'fox-run'; this.stride += step / 1000 * Math.max(1.6, Math.min(3.4, this.v / FOX_STRIDE)); return d - go;
    },
    stands(deg) { if (this.does !== 'fox-stand') { this.does = 'fox-stand'; this.since = cb.g; } this.v = 0; this.deg = deg; },
    // at e's throat: lands(f) as its teeth close
    bite(e, lands) {
      if (this.leap && !this.leap.hit && this.leap.e === e) { this.leap.lands.push(lands); return; }       // (it is on its way there)
      const q = nearOn(e, this); if (apart(this, q) > 2) this.deg = angTo(this, q);
      this.leap = { e, lands: [lands], g0: cb.g, x: this.x, y: this.y, hit: false }; this.does = 'fox-bite'; this.since = cb.g;
    },
    flies() {
      const L = this.leap, t = cb.g - L.g0, q = nearOn(L.e, L), [ux, uy] = uv(this.deg), k = Math.max(0, Math.min(1, (t - FOX_LEAP.gathers) / FOX_LEAP.flies)), stop = L.e.boss ? 13 : 3;
      this.x = L.x + (q.x - ux * stop - L.x) * k; this.y = L.y + (q.y - uy * stop * 0.7 - L.y) * k; this.lift = FOX_LEAP.high * Math.sin(Math.PI * k);
      if (k >= 1 && !L.hit) { L.hit = true; for (const f of L.lands) f(this); }
      if (t >= FOX_LEAP.ms) { this.leap = null; this.lift = 0; this.v = 60; }
    },
    goes() { if (this.until === Infinity) { this.until = cb.g; cbVfx('fox-goes', this.x, this.y); } },
    update(step) { if (cb.g < this.from) return; if (this.leap) this.flies(); else mind(this, step); },
    frame() { const v = VFX[this.does]; return this.does === 'fox-run' ? Math.floor(this.stride * v.frames) % v.frames : Math.min(this.does === 'fox-bite' ? v.frames - 1 : 1e9, Math.floor((cb.g - this.since) * v.fps / 1000)); },
    sortY() { return this.y; },
    draw(ctx) {
      if (cb.g < this.from) return;                  // (its flames stand up first)
      groundShadow(ctx, this.x, this.y, 9, 2.6);
      for (const l of ['back', 'front']) vfxFrame(ctx, this.does, l, this.frame(), dir8(this.deg), this.x, this.y - this.lift);
    },
    lights() { return cb.g < this.from ? [] : [[this.does, this.frame(), this.x, this.y - this.lift, dir8(this.deg)]]; } };
  cb.objs.push(f); return f;
}
const foxHits = (f, e, name) => { const q = nearOn(e, f); cbVfx(name, q.x, q.y, { dir: VFX[name].dirs ? dir8(f.deg) : null }); };

// ---- Red Fox: beside him and a little behind, never over his feet nor behind his head (its ears would be his). It stands when he stands, and runs when he runs
function foxAtHisSide(k) {
  const h = cb.hero; let back = -1, wide = false;             // which side of him lies behind him; and does one of two foxes stand on either side of him? (Not if he looks to the side: then both follow him)
  const place = () => {
    const [ux, uy] = uv(h.aim); if (Math.abs(ux) > 0.35) back = -Math.sign(ux); if (Math.abs(uy) > 0.6) wide = true; else if (Math.abs(uy) < 0.35) wide = false;
    const side = s => { const x = h.x + s * 28; return x < CB.L + 14 || x > CB.R - 14 ? -s : s; }, s = side(k && wide ? -back : back);
    return [h.x + s * 28, h.y - uy * 6 - 5 + (k && s === side(back) ? 15 : 0)];
  };
  const [px, py] = place(), x = h.x + (px - h.x) * 1.5, y = h.y + (py - h.y) * 1.5; cbVfx('fox-comes', x, y);
  return foxNew(x, y, h.aim, (f, step) => {
    if (!cb.redFox || cb.g >= cb.redFox.until) { f.goes(); return; }
    const [tx, ty] = place(), d = Math.hypot(tx - f.x, ty - f.y);
    if (d > (f.does === 'fox-stand' ? 15 : 3) || h.moving && d > 1) f.run(tx, ty, Math.max(70, Math.min(320, d * 8)), step); else f.stands(h.aim);
  });
}
// he has hit e: so does it
function foxEchoes(e, h) {
  cb.redFox.foxes.forEach((f, k) => cbAt(cb.g + 20 + k * 80, () => { if (e.dead || f.until !== Infinity || cb.g < f.from) return; f.bite(e, () => {
    if (e.dead) return; foxHits(f, e, 'fang-hit');
    cbHit(e, { ...h, what: 'Red Fox', dmg: h.dmg * 0.6, crit: false, gauge: 0, echo: true, quiet: true, src: [f.x, f.y] });
  }); }));
}

// ---- Pack Hunt: each goes for another one, first for those with the least left; bites(f, e) as it has it
function foxOfThePack(x, y, deg, chosen, bites) {
  let prey = null, done = 0; cbVfx('fox-comes', x, y);
  const pick = () => { const all = alive().sort((p, q) => p.hp / p.max - q.hp / q.max), e = all.find(o => !chosen.has(o)) ?? all[0]; if (e) chosen.add(e); return e; };
  return foxNew(x, y, deg, (f, step) => {
    if (done) { const [ux, uy] = uv(f.deg); f.run(f.x + ux * 60, f.y + uy * 60, 260, step); if (cb.g > done + 520) f.goes(); return; }        // (on through them, and out)
    if (!prey || prey.dead) prey = pick();
    if (!prey) { done = cb.g; return; }
    const q = nearOn(prey, f); if (apart(f, q) > 40) f.run(q.x, q.y, 290, step); else f.bite(prey, () => { done = cb.g; bites(f, prey); });
  });
}
