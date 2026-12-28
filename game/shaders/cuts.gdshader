shader_type canvas_item;
// Stroke upon stroke across the whole hall, and none of them has come down yet (throne.gd: Net): a white line where each of them is, and red to both sides of it, all of them one red area. Then he has sheathed his sword, and all of them
// burst at once: black, with a white edge, wide; and they close again, and crumble. As wide here as Net.holds has it.
const float FLAT = 0.62;                                // the ground lies so flat
const vec3 HOT = vec3(0.965, 0.980, 1.0);
const vec3 PALE = vec3(0.745, 0.627, 0.980);
const vec3 VIOLET = vec3(0.440, 0.306, 0.800);
const vec3 DEEP = vec3(0.240, 0.160, 0.480);
const vec3 BLACK = vec3(0.027, 0.020, 0.055);
// px from the middle of a stroke: so far it is black, so far white, so far violet; a drawing each
const vec3 BURSTS[6] = {vec3(0.0, 24.0, 24.0), vec3(15.0, 18.5, 24.0), vec3(10.5, 13.0, 18.0), vec3(6.0, 7.6, 11.0), vec3(2.4, 3.4, 6.0), vec3(0.0, 0.9, 2.0)};

uniform vec4 colour : source_color = vec4(0.878, 0.314, 0.227, 1.0);
uniform vec4 cuts[16];                                  // a place on each, and which way is across it, over the ground
uniform int n = 0;
uniform float half_ = 24.0;                             // px to either side
uniform float fill = 0.0;
uniform int bursts = -1;                                // which drawing of that
uniform float top = -10000.0;                           // the floor ends there

varying vec2 at;

void vertex() {
	at = VERTEX;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 px = floor(at);
	float d = 9999.0;
	for (int i = 0; i < n; i++) {
		d = min(d, abs(dot((px - cuts[i].xy) / vec2(1.0, FLAT), cuts[i].zw)));
	}
	bool even = mod(px.x + px.y, 2.0) < 0.5;
	if (px.y < top || d > half_) {
		discard;
	}
	if (bursts < 0) {
		if (d >= 1.9 && d <= half_ - 1.5 && (d >= half_ * fill || !even)) {
			discard;
		}
		COLOR = d < 0.8 ? vec4(HOT, 1.0) : d < 1.9 ? vec4(VIOLET, 1.0) : colour;
	} else {
		vec3 b = BURSTS[bursts];
		d += bursts > 0 ? hash(floor(px / 2.0)) * 0.8 * float(bursts) : 0.0;           // it crumbles
		if (d > b.z || bursts > 3 && !even && d > b.y) {
			discard;
		}
		COLOR = vec4(bursts > 0 && d <= b.x ? BLACK : d <= b.y ? HOT : d <= b.y + 1.6 ? PALE : d > b.z - 2.0 ? DEEP : VIOLET, 1.0);
	}
}
