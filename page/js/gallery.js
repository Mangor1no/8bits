// Keeper of the Light preview page: the Gallery tab: every picture the art build previews (art/previews), one kind at a time.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const GALLERY_GROUPS = [['hero', 'The hero'], ['weapons', 'Weapons'], ['arts', 'Light Arts'], ['fx', 'Effects'], ['props', 'Props'],
                        ['companions', 'Companions'], ['npc', 'Townsfolk and the cleansed'], ['handdrawn', 'Hand-drawn foes'], ['enemies', 'Shadows and bosses'], ['overworld', 'Maps']];
const GALLERY_NAMES = {                              // the captions that say more than the file name
  ...Object.fromEntries(ACTIONS.map(([a, , , , name]) => [`hero/anim/${a}.gif`, `${name}, every rank`])), 'weapons/knight.gif': 'The Knight, every action',
  'props/dummy-attacks.gif': 'Every class on the dummy, Wick and Keeper', 'fx/rank-power.gif': 'Rank power',
  'fx/projectiles.gif': 'Projectiles and impacts', 'arts/summons.png': 'What the Arts summon', 'hero/ranks.png': 'Every rank',
  'hero/hair.png': 'Hair styles', 'weapons/lineup.png': 'Every weapon', 'enemies/deaths.png': 'How each one dies',
  'overworld/mae-house-times.png': "Mae's Cottage through the day",
};
function setupGallery() {
  const all = (window.PAGE_DATA && window.PAGE_DATA.previews) || [], kindOf = p => p.split('/')[0];
  const caption = p => GALLERY_NAMES[p] || titled(p.split('/').slice(1).join(', ').replace(/\.(png|gif)$/, ''));
  const known = GALLERY_GROUPS.map(([k]) => k), rest = [...new Set(all.map(kindOf))].filter(k => !known.includes(k));
  const groups = [...GALLERY_GROUPS, ...rest.map(k => [k, titled(k)])].map(([k, title]) => [k, title, all.filter(p => kindOf(p) === k)]).filter(([, , items]) => items.length);
  $('galleryGroups').innerHTML = groups.map(([k, title, items]) => chip(['g', k], `${title} (${items.length})`)).join('');
  const show = kind => {
    const [k, , items] = groups.find(([q]) => q === kind) || groups[0];
    state.pictures = k;
    document.querySelectorAll('#galleryGroups button').forEach(b => b.classList.toggle('on', b.dataset.g === k));
    $('pictures').innerHTML = '<div class="gal">' + items.map(p => `<figure><a href="art/previews/${p}${RELEASE}" target="_blank"><img loading="lazy" src="art/previews/${p}${RELEASE}" alt="${caption(p)}"></a><figcaption>${caption(p)}</figcaption></figure>`).join('') + '</div>';
  };
  $('galleryGroups').onclick = ev => { const b = ev.target.closest('[data-g]'); if (b) show(b.dataset.g); };
  // a picture that is larger than its box is drawn smooth: skipping some of its pixels would tear it
  $('pictures').addEventListener('load', ev => { const im = ev.target; im.classList.toggle('shrunk', Math.max(im.naturalWidth / im.clientWidth, im.naturalHeight / im.clientHeight) > (window.devicePixelRatio || 1)); }, true);
  if (groups.length) show(state.pictures);
}
