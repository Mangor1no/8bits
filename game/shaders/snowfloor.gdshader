shader_type canvas_item;
// The snow on the temple's floor (drift.gd, Snow), pixel by pixel. While it settles, the drawings of its sheet one after another; then all of it, but for what
// its mask says: white it lies there, grey it is trodden down, black the stones are bare, and the snow above them throws a lip of shade on them.
const vec3 LIP = vec3(84.0, 96.0, 148.0) / 255.0;
const vec2 FLOOR = vec2(400.0, 304.0);
const vec2 CORNER = vec2(-80.0, 0.0);                  // where it begins

uniform sampler2D mask : filter_nearest;
uniform int stage = 0;
uniform int whole = 4;                                 // the drawing in which all of it lies there,
uniform int trodden = 5;                               // and the one in which all of it is trodden down

varying vec2 at;

void vertex() {
	at = VERTEX;
}

vec2 drawing(int which, vec2 px, vec2 texel) {
	return (vec2(float(which) * FLOOR.x, 0.0) + px - CORNER + 0.5) * texel;
}

float lies(vec2 px) {
	return texture(mask, (px - CORNER + 0.5) / FLOOR).r;
}

void fragment() {
	vec2 px = floor(at);
	vec4 full = texture(TEXTURE, drawing(whole, px, TEXTURE_PIXEL_SIZE));
	if (stage < 4) {
		COLOR = texture(TEXTURE, drawing(stage, px, TEXTURE_PIXEL_SIZE));
	} else if (lies(px) > 0.75) {
		COLOR = full;
	} else if (lies(px) > 0.25) {
		COLOR = texture(TEXTURE, drawing(trodden, px, TEXTURE_PIXEL_SIZE));
	} else if (full.a > 0.5 && (lies(px - vec2(0.0, 1.0)) > 0.25 || lies(px - vec2(0.0, 2.0)) > 0.25)) {
		COLOR = vec4(LIP, 1.0);
	} else {
		discard;
	}
}
