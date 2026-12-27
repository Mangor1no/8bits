shader_type canvas_item;
// Lio in nothing but ink (bargain.gd: Double): his own drawing, nearly black, and light along its edge, from the upper left. Nothing of it is drawn below `cut` (px from its feet): so it gets up out of the floor.
uniform vec2 cell = vec2(64.0, 56.0);
uniform float cut = 100000.0;

varying float down;

void vertex() {
	down = VERTEX.y;
}

void fragment() {
	if (down > cut) {
		discard;
	}
	vec2 p = TEXTURE_PIXEL_SIZE;
	vec2 own = mod(UV / p, cell);                      // (the next drawing on the sheet is none of its business)
	vec4 c = texture(TEXTURE, UV);
	if (c.a < 0.5) {
		float right = own.x < cell.x - 1.0 ? texture(TEXTURE, UV + vec2(p.x, 0.0)).a : 0.0;
		float under = own.y < cell.y - 1.0 ? texture(TEXTURE, UV + vec2(0.0, p.y)).a : 0.0;
		float left = own.x >= 1.0 ? texture(TEXTURE, UV - vec2(p.x, 0.0)).a : 0.0;
		float over = own.y >= 1.0 ? texture(TEXTURE, UV - vec2(0.0, p.y)).a : 0.0;
		if (max(max(right, under), max(left, over)) < 0.5) {
			discard;
		}
		COLOR = vec4(max(right, under) > 0.5 ? vec3(0.808, 0.667, 0.988) : vec3(0.478, 0.298, 0.784), 1.0);
	} else {
		COLOR = vec4(mix(c.rgb, vec3(0.051, 0.035, 0.094), 0.86), 1.0);
	}
}
