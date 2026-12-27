shader_type canvas_item;
// The way of Shadow Lio's sword (bargain.gd: Swipe): a stroke of the same ink, in a bow before him, there from his right to his left, and then back. It is broadest in the middle of its way, nearer to him there are
// only single hairs of it, and they run dry; then it dries, in flakes, from where he began.
const float LEAN = 0.62;                               // the ground is this flat
const float BARE = 16.0;                               // px: at his very feet there is none

uniform vec2 way = vec2(1.0, 0.0);                     // where he strikes, over the ground
uniform float r = 100.0;                               // px over the ground
uniform float wide = 1.396;                            // so far to either side
uniform bool back = false;
uniform float fill = 0.0;                              // so far it has come
uniform float dried = 0.0;                             // and so much of it is gone
uniform float top = -10000.0;                          // the floor ends there

varying vec2 at;

void vertex() {
	at = VERTEX;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 px = floor(at);
	vec2 p = px / vec2(1.0, LEAN);
	float d = length(p);
	float turn = d < 1.0 ? 0.0 : atan(p.y * way.x - p.x * way.y, dot(p, way));
	if (px.y < top || d > r || d < BARE || abs(turn) > wide) {
		discard;
	}
	float t = (back ? wide + turn : wide - turn) / (2.0 * wide);
	float hair = floor(d / 1.7);
	float in_ = r - d - 2.6 * hash(vec2(floor(t * r * 0.9), 4.0));
	if (in_ < 0.0 || t > fill - (fill < 1.0 ? 0.07 * hash(vec2(hair, 3.0)) : 0.0)) {
		discard;
	}
	float bow = 2.0 * t - 1.0;
	float thin = 0.30 + 0.34 * bow * bow;
	float m = d / r;
	if (m < thin && hash(vec2(hair, 5.0)) > 0.24 + 0.9 * m / thin - 0.42 * t || t > 0.7 && hash(vec2(hair, 9.0)) < (t - 0.7) * 2.2 || t < 0.05 && hash(vec2(hair, 6.0)) < 0.5 - t * 8.0) {
		discard;
	}
	if (0.45 * hash(floor(px / 2.0)) + 0.55 * t < dried * 1.02) {
		discard;
	}
	float two = floor(hair / 2.0);
	vec3 c = vec3(0.055, 0.035, 0.1);
	if (in_ < 1.7) {
		c = vec3(0.808, 0.667, 0.988);
	} else if (in_ < 3.6) {
		c = vec3(0.573, 0.376, 0.902);
	} else if (in_ < 6.0 || hash(vec2(hair, 12.0)) > 0.8 && hash(vec2(floor(t * 9.0 + hair * 0.37), 5.0)) > 0.3) {
		c = vec3(0.282, 0.165, 0.549);
	} else if (hash(vec2(two, floor(t * 7.0 + 5.0 * hash(vec2(two, 17.0))))) > 0.7) {
		c = vec3(0.121, 0.075, 0.21);
	}
	COLOR = vec4(c, 1.0);
}
