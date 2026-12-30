shader_type canvas_item;
// A huge map's water, as on the preview page (page/js/region.js): R = distance to land (8 a pixel), G = it falls here, A = water.
// Shallow at the shore and deep in the middle, waves that run in, glints far out, strands where it falls. Only the six colours show.
uniform vec4 deep : source_color;
uniform vec4 mid : source_color;
uniform vec4 shallow : source_color;
uniform vec4 shoal : source_color;
uniform vec4 wave : source_color;
uniform vec4 foam : source_color;
varying vec2 world;

float hash(float n) { return fract(sin(mod(n, 6151.0) * 12.9898) * 4375.85453); }

void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	if (t.a < 0.5) discard;
	vec2 w = floor(world);
	float T = floor(TIME * 10.0) / 10.0;
	vec4 c;
	if (t.g > 0.5) {
		float n = hash(floor(w.x / 2.0));
		float q = mod(w.y * (0.8 + n * 0.5) - T * (70.0 + n * 40.0) + n * 97.0, 46.0);
		c = q < 7.0 ? foam : q < 18.0 ? wave : q < 32.0 ? shoal : shallow;
	} else {
		float near = t.r * 255.0 / 8.0;
		float sway = sin(0.55 * w.y - T * 2.5);
		float e = near + (near > 3.0 ? sway * 1.4 : 0.0);
		c = e < 5.0 ? shoal : e < 13.0 ? shallow : e < 26.0 ? mid : deep;
		if (near < 2.2 + 1.1 * sin(2.5 * T)) c = foam;
		else if (near > 4.0 && near < 20.0 && mod(near + T * 4.4 + sway, 11.0) < 1.4) c = wave;
		else if (near > 24.0) {
			vec2 g = floor(w / vec2(26.0, 11.0));
			float h = hash(g.x * 57.0 + g.y * 131.0);
			float on = mod(T * 0.5 + h * 9.0, 4.0);
			float u = w.x - g.x * 26.0 - floor(h * 30.0) - 3.0;
			if (h < 0.42 && on < 1.0 && mod(w.y, 11.0) == 5.0 && u >= 0.0 && u < (on < 0.25 || on > 0.75 ? 3.0 : 7.0)) c = shoal;
		}
	}
	COLOR = c;
}
