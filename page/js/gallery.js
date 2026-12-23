// Keeper of the Light preview page: the Gallery tab: every picture the art build previews (art/previews), by kind.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const GALLERY_GROUPS = [['hero', 'The hero'], ['weapons', 'Weapons'], ['arts', 'Light Arts'], ['fx', 'Effects'], ['props', 'Props'],
                        ['companions', 'Companions'], ['npc', 'Townsfolk and the cleansed'], ['enemies', 'Shadows and bosses'], ['overworld', 'Maps']];
const GALLERY_NAMES = {                              // the captions that say more than the file name
  'hero/anim/attack.gif': 'Attack, every rank', 'hero/anim/cast.gif': 'Cast, every rank', 'hero/anim/idle.gif': 'Idle, every rank',
  'props/dummy-attacks.gif': 'Every class on the dummy, Wick and Keeper', 'fx/rank-power.gif': 'Rank power',
  'fx/projectiles.gif': 'Projectiles and impacts', 'arts/summons.png': 'What the Arts summon', 'hero/ranks.png': 'Every rank',
  'hero/hair.png': 'Hair styles', 'weapons/lineup.png': 'Every weapon', 'enemies/deaths.png': 'How each one dies',
  'overworld/mae-house-times.png': "Mae's Cottage through the day",
};
function setupGallery() {
  const all = (window.PAGE_DATA && window.PAGE_DATA.previews) || [];
  const caption = p => GALLERY_NAMES[p] || titled(p.split('/').slice(1).join(' · ').replace(/\.(png|gif)$/, '').replace(/-/g, ' '));
  const known = new Set(GALLERY_GROUPS.map(([k]) => k));
  const groups = [...GALLERY_GROUPS, ...[...new Set(all.map(p => p.split('/')[0]))].filter(k => !known.has(k)).map(k => [k, titled(k)])];
  $('gallery').innerHTML = groups.map(([k, title]) => {
    const items = all.filter(p => p.split('/')[0] === k);
    if (!items.length) return '';
    return `<h3>${title} · ${items.length}</h3><div class="gal">` + items.map(p =>
      `<figure><a href="art/previews/${p}${RELEASE}" target="_blank"><img loading="lazy" src="art/previews/${p}${RELEASE}" alt="${caption(p)}"></a><figcaption>${caption(p)}</figcaption></figure>`).join('') + '</div>';
  }).join('');
}
