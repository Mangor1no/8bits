shader_type canvas_item;
// Where a tongue of the avalanche will run (drift.gd, Slide), pixel by pixel, in the red of every telegraph: its edge, and a checker that fills it from the
// wall down. It is as wide here as Slide.holds has it, and leaves out what lies behind a column, a heap or him.
const vec3 RED = vec3(224.0, 80.0, 58.0) / 255.0;
const float TOP = 34.0;
const float BOTTOM = 304.0;

uniform float x0 = 120.0;
uniform float x1 = 120.0;
uniform float narrow = 7.0;
uniform float broad = 42.0;
uniform float lee_long = 64.0;
uniform float sliver = 7.0;
uniform vec3 lees[8];
uniform int many = 0;
uniform float fill = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

bool holds(vec2 p) {
	float k = (p.y - TOP) / (BOTTOM - TOP);
	float middle = mix(x0, x1, k);
	float wide = mix(narrow, broad, k);
	if (k < 0.0 || k > 1.0 || abs(p.x - middle) > wide) {
		return false;
	}
	for (int i = 0; i < many; i++) {
		float down = p.y - lees[i].y;
		if (down > -2.0 && down < lee_long) {
			float w = lees[i].z * (1.0 - 0.75 * max(0.0, down) / lee_long);
			float side = p.x > lees[i].x ? 1.0 : -1.0;
			float edge = middle + side * wide - lees[i].x;
			if (abs(p.x - lees[i].x) < w || (abs(edge) < w + sliver && edge * side > 0.0)) {
				return false;
			}
		}
	}
	return true;
}

void fragment() {
	vec2 px = floor(at);
	if (!holds(px)) {
		discard;
	}
	bool edge = !holds(px + vec2(2.0, 0.0)) || !holds(px - vec2(2.0, 0.0)) || !holds(px + vec2(0.0, 1.0));
	if (!edge && ((px.y - TOP) / (BOTTOM - TOP) > fill || mod(px.x + px.y, 2.0) < 1.0)) {
		discard;
	}
	COLOR = vec4(RED, 1.0);
}
