shader_type canvas_item;
// The way that an arm, or a wagon, is about to take over the ground (fogbound.gd: Lane), pixel by pixel: a band along a line that may bend, its
// edge solid, filling from its start on in a checker, as the straight ones of marker.gdshader. It is as wide here as Lane.holds has it.
uniform float lean = 0.62;                             // the ground is this flat (1: what is written on it is as wide every way)
uniform vec4 colour : source_color;
uniform vec2 way[24];
uniform int n = 0;
uniform float wide = 12.0;
uniform float fill = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	vec2 p = px / vec2(1.0, lean);
	float off = 1e6;
	float along = 0.0;
	float far = 0.0;
	for (int i = 0; i < n - 1; i++) {
		vec2 a = way[i] / vec2(1.0, lean);
		vec2 b = way[i + 1] / vec2(1.0, lean) - a;
		float len = max(length(b), 0.001);
		float t = clamp(dot(p - a, b) / (len * len), 0.0, 1.0);
		float d = distance(p, a + b * t);
		if (d < off) {
			off = d;
			along = far + t * len;
		}
		far += len;
	}
	if (off > wide || off < wide - 1.7 && (along > far * fill || mod(px.x + px.y, 2.0) > 0.5)) {
		discard;
	}
	COLOR = colour;
}
