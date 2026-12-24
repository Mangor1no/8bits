shader_type canvas_item;
// The black lantern's dark (lesson.gd, Dark), pixel by pixel, in hard steps with a checker between them: all but the light that Lio carries.
const float LEAN = 0.8;
const vec3 DEEP = vec3(9.0, 7.0, 18.0) / 255.0;
const vec3 DUSK = vec3(27.0, 20.0, 50.0) / 255.0;

uniform vec2 middle = vec2(0.0);
uniform float wide = 200.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	vec2 q = (px - middle) / vec2(1.0, LEAN);
	float a = atan(q.y, q.x);
	float out_ = length(q) + 2.0 * sin(a * 5.0 + TIME * 2.0) + 1.2 * sin(a * 11.0 - TIME * 3.1) - wide;
	bool even = mod(px.x + px.y, 2.0) < 0.5;
	if (out_ < 0.0 || out_ < 5.0 && even) {
		discard;
	}
	COLOR = vec4(out_ < 11.0 || out_ < 16.0 && even ? DUSK : DEEP, 1.0);
}
