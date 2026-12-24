shader_type canvas_item;
render_mode blend_mul;
// The night that runs over the council hall with the Echo's last word, and the day that comes back with Lio's answer (whispers.gd: Gloom), pixel by pixel, in hard
// steps with a checker between them. Both run as sound does, over the ground, which lies at one to two. In it lie the pools of light: his own, and those of the lamps
// of all who have been heard.
const vec2 GROUND = vec2(1.0, 0.5);
const vec3 FRONT = vec3(0.72, 0.74, 0.90);
const vec3 DUSK = vec3(0.50, 0.50, 0.72);
const vec3 NIGHT = vec3(0.29, 0.28, 0.50);
const vec3 EDGE = vec3(0.52, 0.46, 0.60);
const vec3 WARM = vec3(0.84, 0.70, 0.64);
const vec3 BRIGHT = vec3(1.0, 0.92, 0.78);

uniform vec2 table = vec2(120.0, 92.0);
uniform vec2 stone = vec2(120.0, 250.0);
uniform float comes = 0.0;                             // so far from the table it is night,
uniform float goes = 0.0;                              // and so far from the Stone it is day again
uniform vec3 pools[8];                                 // x, y, and how wide
uniform int n = 0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	bool even = mod(px.x + px.y, 2.0) < 0.5;
	float in_ = comes - length((px - table) / GROUND);
	vec3 c = vec3(1.0);
	if (in_ > 0.0) {
		c = in_ < 12.0 ? FRONT : in_ < 18.0 ? (even ? FRONT : DUSK) : in_ < 34.0 ? DUSK : in_ < 42.0 ? (even ? DUSK : NIGHT) : NIGHT;
		float pool = 9.0;                              // 0 in the middle of one, 1 at its edge
		for (int i = 0; i < n; i++) {
			float r = pools[i].z * (1.0 + 0.03 * sin(TIME * 7.0 + float(i) * 2.1) + 0.02 * sin(TIME * 17.0 + float(i)));
			if (r > 1.0) {
				pool = min(pool, length((px - pools[i].xy) / vec2(1.0, 0.5)) / r);
			}
		}
		if (pool < 1.0) {
			c = max(c, pool < 0.40 ? BRIGHT : pool < 0.47 ? (even ? BRIGHT : WARM) : pool < 0.72 ? WARM : pool < 0.80 ? (even ? WARM : EDGE) : pool < 0.93 ? EDGE : even ? EDGE : c);
		}
		float day = goes - length((px - stone) / GROUND);
		c = day > 30.0 ? vec3(1.0) : day > 14.0 ? max(c, BRIGHT) : day > 0.0 ? max(c, WARM) : c;
	}
	COLOR = vec4(c, 1.0);
}
