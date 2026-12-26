shader_type canvas_item;
// The light that goes from mirror to mirror (mirrors.gd: Ray), pixel by pixel, over the whole floor. Before it comes its way is on the
// ground as every strike's is (marker.gdshader): a red band, solid at its edges, that fills along the way in a checker. Then the light: white
// in the middle, gold outside, brighter knots running along it.
const float FLAT = 0.62;
const vec3 RED = vec3(0.878, 0.314, 0.227);
const vec3 WHITE = vec3(1.0, 0.965, 0.863);
const vec3 GOLD = vec3(1.0, 0.831, 0.353);
const vec3 DEEP = vec3(0.8, 0.565, 0.29);

uniform vec2 way[7];
uniform int n = 0;                                     // points on the way
uniform float half_wide = 16.0;
uniform float shown = 0.0;                             // so much of it, 0 to 1,
uniform float fill = 0.0;                              // and so much of that is filled
uniform bool lit = false;
uniform float thick = 1.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	vec2 flat_ = vec2(1.0, FLAT);                       // it lies level, over the floor, as its mark lies on it
	float whole = 0.0;
	for (int i = 0; i + 1 < n; i++) {
		whole += length((way[i + 1] - way[i]) / flat_);
	}
	float near = 1000.0;                               // to the nearest leg of it
	bool full = false;
	bool knot = false;
	float before = 0.0;
	for (int i = 0; i + 1 < n; i++) {
		vec2 a = way[i] / flat_;
		vec2 leg = way[i + 1] / flat_ - a;
		float far = length(leg);
		if (far > 0.5) {
			vec2 p = px / flat_ - a;
			float along = dot(p, leg) / far;
			float off = abs(p.x * leg.y - p.y * leg.x) / far;
			float end = min(far, whole * shown - before);
			if (along >= -1.0 && along <= end) {
				near = min(near, off);
				full = full || off <= half_wide && before + along < whole * fill;
				knot = knot || mod(before + along + off * 1.1 - TIME * 420.0, 46.0) < 9.0;            // (arrowheads, and they run)
			}
			before += far;
		}
	}
	if (lit) {
		float r = half_wide * thick;
		if (near > r) {
			discard;
		}
		COLOR = vec4(near < r * 0.42 || knot && near < r * 0.74 ? WHITE : near < r * 0.86 ? GOLD : DEEP, 1.0);
	} else {
		if (near > half_wide || !(near > half_wide - 1.1 || full && mod(px.x + px.y, 2.0) < 0.5)) {
			discard;
		}
		COLOR = vec4(RED, 1.0);
	}
}
