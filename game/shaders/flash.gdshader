shader_type canvas_item;
// Characters' colour work.
// Hit flash (combat-hit-feel): mix toward a flat colour, keeping alpha. Pure white on a hit;
// the hero's i-frames tint red but keep the outline (luminance <= 60/255) dark.
// Time of day (pixel-lighting): the same per-colour OKLab shifts the art build bakes into the ground and
// props (art/src/builders/daynight.py), so one colour always maps to one colour: 0 day, 1 dusk, 2 blue hour,
// 3 night, 4 dawn.
// COLOR already holds texture x modulate here: don't sample and multiply again.
uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 tint = vec3(1.0);
uniform bool keep_outline = false;
uniform int tod = 0;
// Nothing is drawn below this (px from the sprite's own origin): it sinks into the ground, or comes up out of it (Actor.sink).
uniform float cut = 100000.0;
// So much of it is gone already, pixel by pixel, 0 to 1: it is lost in the snow (black_knight.gd).
uniform float gone = 0.0;
// If it is made of many (gloom_colossus.gd), only those flash who stand no further than this from where the blow met it: whole heads of them, as they stand in rows.
uniform vec2 lit_at = vec2(0.0);
uniform float lit_wide = 0.0;

varying float down;
varying vec2 spot;

vec3 to_lin(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
vec3 to_srgb(vec3 c) { return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }

vec3 shift(vec3 srgb, int t) {
	if (t == 0) return srgb;
	vec3 c = to_lin(srgb);
	vec3 l = vec3(0.4122214708 * c.r + 0.5363325363 * c.g + 0.0514459929 * c.b,
		0.2119034982 * c.r + 0.6806995451 * c.g + 0.1073969566 * c.b,
		0.0883024619 * c.r + 0.2817188376 * c.g + 0.6299787005 * c.b);
	l = pow(max(l, vec3(0.0)), vec3(1.0 / 3.0));
	vec3 lab = vec3(0.2104542553 * l.x + 0.7936177850 * l.y - 0.0040720468 * l.z,
		1.9779984951 * l.x - 2.4285922050 * l.y + 0.4505937099 * l.z,
		0.0259040371 * l.x + 0.7827717662 * l.y - 0.8086757660 * l.z);
	// (L0, Lk, a_add, a_k, b_add, b_k) per time, as in daynight.py
	vec3 k0; vec3 k1;
	if (t == 1) { k0 = vec3(0.03, 0.035, 0.012); k1 = vec3(0.82, 0.9, 0.8); }
	else if (t == 2) { k0 = vec3(0.08, -0.006, -0.05); k1 = vec3(0.62, 0.7, 0.6); }
	else if (t == 3) { k0 = vec3(0.13, -0.018, -0.08); k1 = vec3(0.47, 0.5, 0.45); }
	else { k0 = vec3(0.03, 0.012, 0.012); k1 = vec3(0.88, 1.0, 1.0); }
	lab = k0 + k1 * lab;
	vec3 m = vec3(lab.x + 0.3963377774 * lab.y + 0.2158037573 * lab.z,
		lab.x - 0.1055613458 * lab.y - 0.0638541728 * lab.z,
		lab.x - 0.0894841775 * lab.y - 1.2914855480 * lab.z);
	m = m * m * m;
	vec3 o = vec3(4.0767416621 * m.x - 3.3077115913 * m.y + 0.2309699292 * m.z,
		-1.2684380046 * m.x + 2.6097574011 * m.y - 0.3413193965 * m.z,
		-0.0041960863 * m.x - 0.7034186147 * m.y + 1.7076147010 * m.z);
	return to_srgb(clamp(o, 0.0, 1.0));
}

void vertex() {
	down = VERTEX.y;
	spot = VERTEX;
}

void fragment() {
	if (down > cut) {
		discard;
	}
	if (gone > 0.0) {
		ivec2 g = ivec2(mod(floor(spot), 4.0));
		int bayer[16] = int[](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
		if ((float(bayer[g.y * 4 + g.x]) + 0.5) / 16.0 < gone) {
			discard;
		}
	}
	vec3 c = shift(COLOR.rgb, tod);
	float lum = dot(c, vec3(0.3, 0.59, 0.11));
	float k = (keep_outline && lum <= 60.0 / 255.0) ? 0.0 : amount;
	if (lit_wide > 0.0) {
		float row = floor(spot.y / 7.0);
		float side = 4.0 * mod(row, 2.0);
		vec2 head = vec2((floor((floor(spot.x) + side) / 8.0) + 0.5) * 8.0 - side, (row + 0.5) * 7.0);
		vec2 off = abs(floor(spot) + 0.5 - head);
		float some = fract(sin(dot(head, vec2(12.9898, 78.233))) * 43758.5453);
		k = length(head - lit_at) > lit_wide * (0.7 + 0.5 * some) || off.x + off.y > 5.0 ? 0.0 : k;
	}
	COLOR.rgb = mix(c, tint, k);
}
