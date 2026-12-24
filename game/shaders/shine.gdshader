shader_type canvas_item;
render_mode blend_add;
// The light of the lamps on the council hall's floor (whispers.gd: Shine), pixel by pixel, in hard steps with a checker between them.
const vec3 HEART = vec3(0.40, 0.25, 0.05);
const vec3 ROUND = vec3(0.26, 0.15, 0.03);
const vec3 EDGE = vec3(0.13, 0.07, 0.02);

uniform vec3 pools[8];                                 // x, y, and how wide
uniform int n = 0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	bool even = mod(px.x + px.y, 2.0) < 0.5;
	float pool = 9.0;                                  // 0 in the middle of one, 1 at its edge
	for (int i = 0; i < n; i++) {
		float r = pools[i].z * (1.0 + 0.03 * sin(TIME * 7.0 + float(i) * 2.1) + 0.02 * sin(TIME * 17.0 + float(i)));
		if (r > 1.0) {
			pool = min(pool, length((px - pools[i].xy) / vec2(1.0, 0.5)) / r);
		}
	}
	if (pool >= 1.0) {
		discard;
	}
	COLOR = vec4(pool < 0.34 ? HEART : pool < 0.42 ? (even ? HEART : ROUND) : pool < 0.62 ? ROUND : pool < 0.72 ? (even ? ROUND : EDGE) : pool < 0.90 ? EDGE : even ? EDGE : vec3(0.0), 1.0);
}
