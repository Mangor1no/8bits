shader_type canvas_item;
render_mode blend_mul;
// The night that Pip blows over the temple's floor (bedtime.gd: Night), pixel by pixel, in hard steps with a checker between them. It runs
// out from its `middle`, and the day comes back over it from where he falls. In it lie the pools of the candles, gold, and the pale light of
// the one he holds, in which he throws his shadows.
const float FLAT = 0.62;
const float LEAN = 0.86;                               // the puppets' ground (Bedtime.Puppet)
const vec3 FRONT = vec3(0.80, 0.62, 0.74);
const vec3 DUSK = vec3(0.55, 0.42, 0.66);
const vec3 NIGHT = vec3(0.37, 0.30, 0.58);
const vec3 DEEP = vec3(0.25, 0.20, 0.45);
const vec3 EDGE = vec3(0.70, 0.48, 0.54);
const vec3 WARM = vec3(1.0, 0.79, 0.55);
const vec3 BRIGHT = vec3(1.0, 0.95, 0.78);
const vec3 PALE = vec3(0.74, 0.70, 0.95);
const vec3 WHITE = vec3(0.92, 0.89, 1.0);

uniform vec2 middle = vec2(0.0);
uniform float comes = 0.0;                             // so far out from there it is night,
uniform vec2 dawn = vec2(0.0);
uniform float goes = 0.0;                              // and so far out from there it is day again
uniform float deep = 0.0;
uniform vec3 pools[4];                                 // x, y, and how wide
uniform int n = 0;
uniform vec2 from = vec2(0.0);                         // the pale light: from here,
uniform vec2 way = vec2(1.0, 0.0);
uniform float spread = 0.45;
uniform float far = 0.0;                               // so far

varying vec2 at;

void vertex() {
	at = VERTEX;
}

float ragged(vec2 p, float t) {
	float a = atan(p.y, p.x);
	return length(p) + 6.0 * sin(a * 6.0 + t) + 3.0 * sin(a * 15.0 - t * 1.7);
}

void fragment() {
	vec2 px = floor(at);
	bool even = mod(px.x + px.y, 2.0) < 0.5;
	float in_ = comes - ragged((px - middle) / vec2(1.0, 0.72), TIME * 2.0);
	vec3 c = vec3(1.0);
	if (in_ > 0.0) {
		c = in_ < 9.0 ? FRONT : in_ < 13.0 ? (even ? FRONT : DUSK) : in_ < 24.0 ? DUSK : in_ < 28.0 ? (even ? DUSK : NIGHT) : NIGHT;
		if (c == NIGHT) {
			c = mix(NIGHT, DEEP, deep);
			vec2 q = (px - from) / vec2(1.0, LEAN);
			float along = dot(q, way);
			float off = abs(q.x * way.y - q.y * way.x) - 5.0 - along * tan(spread);
			if (along > 0.0 && length(q) < far && off < 0.0) {
				float rim = min(-off, far - length(q));
				c = rim < 2.0 ? (even ? PALE : c) : rim < 9.0 ? PALE : rim < 11.0 ? (even ? PALE : WHITE) : WHITE;
			}
			float pool = 9.0;                              // 0 in the middle of one, 1 at its edge
			for (int i = 0; i < n; i++) {
				float r = pools[i].z * (1.0 + 0.03 * sin(TIME * 7.0 + float(i) * 2.1) + 0.02 * sin(TIME * 17.0 + float(i)));
				if (r > 1.0) {
					pool = min(pool, length((px - pools[i].xy) / vec2(1.0, FLAT)) / r);
				}
			}
			if (pool < 1.0) {
				c = pool < 0.46 ? BRIGHT : pool < 0.52 ? (even ? BRIGHT : WARM) : pool < 0.80 ? WARM : pool < 0.86 ? (even ? WARM : EDGE) : EDGE;
			}
		}
		if (goes > 0.0) {
			float day = goes - ragged((px - dawn) / vec2(1.0, 0.72), TIME);
			c = day > 26.0 ? vec3(1.0) : day > 14.0 ? max(c, WARM) : day > 0.0 ? max(c, EDGE) : c;
		}
	}
	COLOR = vec4(c, 1.0);
}
