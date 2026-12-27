shader_type canvas_item;
render_mode blend_mul;
// The long shadow that the Gloom Colossus throws before it falls (crowd.gd: Evening): that of a man in the evening, legs, arms, a round head, pixel by pixel, along any way over the ground.
const float FLAT = 0.62;
const vec3 SHADE = vec3(0.42, 0.40, 0.60);

uniform vec2 way = vec2(1.0, 0.0);                     // over the ground
uniform float far = 210.0;                             // how long it is,
uniform float broad = 34.0;                            // and half as broad, over the ground

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	vec2 p = px / vec2(1.0, FLAT);
	float a = dot(p, way) / max(far, 1.0);
	float r = abs(p.x * way.y - p.y * way.x) * 20.0 / broad;
	bool dark = false;
	if (a > 0.0 && a < 0.47) {
		dark = r > 2.0 && r < 8.0 + 2.0 * a;
	} else if (a >= 0.47 && a < 0.77) {
		dark = r < 9.0 + 14.0 * (a - 0.47) || a > 0.5 && r > 15.0 && r < 20.0;
	} else if (a >= 0.77 && a < 0.82) {
		dark = r < 20.0 - 180.0 * (a - 0.77);
	} else if (a >= 0.82) {
		dark = length(vec2((a - 0.91) * 135.0, r)) < 12.4;
	}
	COLOR = vec4(dark ? SHADE : vec3(1.0), 1.0);
}
