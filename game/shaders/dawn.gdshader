shader_type canvas_item;
// Somebody has stayed, and from there on it gets light (birthday.gd, Field): so far, pixel by pixel, with a checker and a line of gold at its edge.
const float LEAN = 0.8;
const vec3 GOLD = vec3(255.0, 240.0, 184.0) / 255.0;

uniform vec2 middle = vec2(120.0, 190.0);
uniform float wide = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float far = length((px - middle) / vec2(1.0, LEAN));
	bool even = mod(px.x + px.y, 2.0) < 0.5;
	if (far > wide || far > wide - 9.0 && far < wide - 5.0 && even) {
		discard;
	}
	if (far >= wide - 5.0 && COLOR.a > 0.0) {
		COLOR = vec4(GOLD, 1.0);
	}
}
