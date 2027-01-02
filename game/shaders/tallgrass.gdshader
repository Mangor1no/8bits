shader_type canvas_item;
// The tall grass of a huge map (levels/meadow.gd). A clump is one quad that stays where it is, and its COLOR carries its numbers: where it stands (r, g), how far it is
// to the nearest camp (b, in waves of 512 px), and which way the wind bends it (a; 10 more, and it is cut). The sheet has a drawing for every lean: this picks one of
// them, twelve times a second. The page does the same in page/js/grass.js.
const float POSES = 14.0;                              // columns: leaning -5 to 5, half trodden, flat, cut
const float ROWS = 120.0;                              // five kinds, three heights and four drawings of each; the lower half of the sheet is under snow
const int FEET = 48;
const int BLOWS = 12;
const int CAMPS = 24;
uniform float now = 0.0;                               // s
uniform float gust = 1.0;                              // how hard the wind blows
uniform float winter = 0.0;
uniform float home = -36.0;                             // so many rows from the Night's grass to what grows here without it: up to the green, or down to the dunes' (maps/grass.py)
uniform int feet = 0;
uniform vec4 foot[FEET];                               // who stands or stood there: x, y, how far it still leans from him (it springs back past where it stood), and how it lies
                                                       // where he stood: 2 flat, 1 half up again, 0 it stands; 4 more if he fights: then more of it lies down
uniform int blows = 0;
uniform vec4 blow_at[BLOWS];                           // where a blow is about to fall it ducks, so that the red is seen: from, to,
uniform vec4 blow_r[BLOWS];                            // and how far to either side
uniform int camps = 0;
uniform vec4 camp[CAMPS];                              // camps that are free: x, y, how far round them the Night's grass is green again

void vertex() {
	vec2 at = COLOR.rg;
	float way = COLOR.a;
	bool cut = way > 5.0;
	float pose;
	float t = floor(now * 12.0 + fract(at.x * 0.143)) / 12.0;
	float p = COLOR.b + t * 0.215;
	float n = floor(p);
	float crest = max(0.0, 1.0 - abs(p - n - 0.5) / 0.17);
	crest = crest * crest * (3.0 - 2.0 * crest) * (0.55 + 0.45 * sin(at.x * 0.012 + at.y * 0.017 + n * 2.4));
	float lean = (sin(t * 1.7 + at.x * 0.045 + at.y * 0.03) + 0.5 * sin(t * 2.9 + at.x * 0.11) + crest * 5.4 * way) * gust;
	float down = 0.0;
	for (int i = 0; i < feet; i++) {
		vec2 d = at - foot[i].xy;
		if (abs(d.x) < 19.0 && d.y > -9.0 && d.y < 11.0) {
			lean += (d.x > 0.0 ? 5.0 : -5.0) * (1.0 - abs(d.x) / 23.0) * foot[i].z;
		}
		float wide = foot[i].w >= 4.0 ? 1.0 : 0.0;
		float how = foot[i].w - 4.0 * wide;
		if (abs(d.x) < 7.0 + 4.0 * wide && d.y > -5.0 && d.y < 4.0 + 6.0 * wide) {
			down = max(down, how);
		} else if (abs(d.x) < 10.0 + 5.0 * wide && d.y > -7.0 && d.y < 8.0 + 10.0 * wide) {
			down = max(down, min(how, 1.0));
		}
	}
	pose = down > 1.5 ? 12.0 : down > 0.5 ? 11.0 : 5.0 + clamp(round(lean), -5.0, 5.0);
	for (int i = 0; i < blows; i++) {
		vec2 b = (blow_at[i].zw - blow_at[i].xy) / vec2(1.0, 0.62);
		for (float up = 0.0; up < 21.0; up += 10.0) {        // (what stands below the red reaches up into it)
			vec2 a = (at - vec2(0.0, up) - blow_at[i].xy) / vec2(1.0, 0.62);
			float k = clamp(dot(a, b) / max(1.0, dot(b, b)), 0.0, 1.0);
			cut = cut || length(a - b * k) < blow_r[i].x + 5.0;
		}
	}
	float row = floor(UV.y * ROWS + 0.001);
	if (row >= 36.0 && row < 48.0) {
		for (int i = 0; i < camps; i++) {
			if (length((at - camp[i].xy) / vec2(1.0, 0.68)) < camp[i].z) {
				UV.y += home / ROWS;
				break;
			}
		}
	}
	UV.x += ((cut ? 13.0 : pose) - 5.0) / POSES;
	UV.y += winter * 0.5;
	COLOR = vec4(1.0);
}
