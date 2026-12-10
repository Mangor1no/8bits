shader_type canvas_item;
// A lantern's flame by colour cycling (color-cycling skill): its warm pixels step through a 4-entry ring,
// offset by world row so the flicker climbs; 12 steps a second, no blending.
const vec3 RING[4] = vec3[](vec3(1.0, 0.91, 0.63), vec3(1.0, 0.8, 0.38), vec3(0.94, 0.66, 0.28), vec3(1.0, 0.8, 0.38));
varying vec2 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	vec3 c = COLOR.rgb;
	if (c.r > 0.85 && c.g > 0.55 && c.b < 0.7) {
		int step = int(floor(TIME * 12.0));
		COLOR.rgb = RING[(int(floor(world.y)) + step) % 4];
	}
}
