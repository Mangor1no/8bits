shader_type canvas_item;
// See-through cover (see-through-cover skill): a dithered hole round the hero when he is behind a tall prop.
// Nothing within 18 px of his middle, solid again 16 px further out, a 4 x 4 Bayer pattern between, indexed
// by world pixels so it never swims. amount eases 0 -> 1 over 0.2 s.
uniform vec2 hole = vec2(-1000.0);
uniform float amount = 0.0;
varying vec2 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	if (amount > 0.0) {
		ivec2 p = ivec2(floor(world));
		int b[16] = int[](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
		float th = (float(b[(p.y & 3) * 4 + (p.x & 3)]) + 0.5) / 16.0;
		float d = distance(floor(world) + 0.5, hole);
		float reach = (18.0 + 16.0) * amount;
		float solid = clamp((d - reach) / 16.0 + 1.0, 0.0, 1.0);
		if (solid <= th) discard;
	}
}
