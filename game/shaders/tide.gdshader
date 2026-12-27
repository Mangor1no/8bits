shader_type canvas_item;
// The water over the temple's floor (sung.gd, Tide). Its sheet has three waters, grey, dark and clear, and of each eight drawings, four in a row. It runs in
// from the back wall as far as `front`, foam along its edge; and round a `middle`, as far as `radius`, it is the next water already.
const vec2 SIZE = vec2(800.0, 304.0);
const float LEFT = -280.0;                             // where its floor begins
const vec3 FOAM = vec3(0.894, 0.980, 0.941);

uniform float front = 0.0;
uniform int water = 0;
uniform int next = 0;
uniform int shown = 0;                                 // which of its eight drawings
uniform vec2 middle = vec2(120.0, 100.0);
uniform float radius = 0.0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	float in_ = front + 5.0 * sin(px.x * 0.06 + 1.0) + 3.0 * sin(px.x * 0.17 + front * 0.03) + 1.5 * sin(px.x * 0.41) - px.y;
	if (in_ < 0.0) {
		discard;
	}
	vec2 p = (px - middle) / vec2(1.0, 0.62);
	float far = length(p) + 4.0 * sin(atan(p.y, p.x) * 7.0) + 2.5 * sin(atan(p.y, p.x) * 17.0 + 1.0);
	bool turned = far < radius;
	vec4 c = texture(TEXTURE, (px - vec2(LEFT, 0.0) + vec2(float(shown % 4), float((turned ? next : water) * 2 + shown / 4)) * SIZE + 0.5) * TEXTURE_PIXEL_SIZE);
	if (c.a < 0.5) {
		discard;
	}
	bool lace = in_ < 16.0 && sin(px.x * 0.55 + 2.0 * sin(px.y * 0.4)) * sin(px.y * 0.8 + px.x * 0.2) > in_ / 16.0;
	if (in_ < 3.0 || lace || turned && far > radius - 2.5) {
		c.rgb = FOAM;
	}
	COLOR = c;
}
