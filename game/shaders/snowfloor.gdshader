shader_type canvas_item;
// The snow on the temple's floor (drift.gd, Snow), pixel by pixel. While it settles, the drawings of its sheet one after another; then all of it, but for what
// its mask says: white it lies there, grey it is trodden down, black the stones are bare, and the snow above them throws a lip of shade on them.
const vec3 LIP = vec3(84.0, 96.0, 148.0) / 255.0;
const vec2 SHEET = vec2(1440.0, 304.0);
const vec2 FLOOR = vec2(240.0, 304.0);

uniform sampler2D mask : filter_nearest;
uniform int stage = 0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

vec2 drawing(int which, vec2 px) {
	return (vec2(float(which) * FLOOR.x, 0.0) + px + 0.5) / SHEET;
}

float lies(vec2 px) {
	return texture(mask, (px + 0.5) / FLOOR).r;
}

void fragment() {
	vec2 px = floor(at);
	vec4 full = texture(TEXTURE, drawing(4, px));
	if (stage < 4) {
		COLOR = texture(TEXTURE, drawing(stage, px));
	} else if (lies(px) > 0.75) {
		COLOR = full;
	} else if (lies(px) > 0.25) {
		COLOR = texture(TEXTURE, drawing(5, px));
	} else if (full.a > 0.5 && (lies(px - vec2(0.0, 1.0)) > 0.25 || lies(px - vec2(0.0, 2.0)) > 0.25)) {
		COLOR = vec4(LIP, 1.0);
	} else {
		discard;
	}
}
