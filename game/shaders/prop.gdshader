shader_type canvas_item;
// Props in the dark areas: lit through normal maps baked from their outlines (pixel-lighting), in 6 hard
// bands: falloff (1 - d/r)^1.2 times max(n . l, 0), lights 26 px above the ground. Light 0 is Lio's
// lantern; the rest are the fires, lava and crystals nearest the prop. Also the see-through hole
// (see-through-cover), since a sprite has one material.
uniform sampler2D normals : filter_nearest;
uniform vec3 light_pos[8];
uniform vec3 light_col[8];
uniform float light_r[8];
uniform int light_n = 0;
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
		if (clamp((d - (18.0 + 16.0) * amount) / 16.0 + 1.0, 0.0, 1.0) <= th) discard;
	}
	vec4 nm = texture(normals, UV);
	if (nm.a > 0.5) {
		vec3 n = normalize(nm.rgb * 2.0 - 1.0);
		n.y = -n.y;
		vec3 lit = vec3(0.0);
		for (int i = 0; i < light_n; i++) {
			vec3 to = vec3(light_pos[i].xy - floor(world), light_pos[i].z);
			float fall = pow(clamp(1.0 - length(to.xy) / light_r[i], 0.0, 1.0), 1.2);
			float l = fall * max(dot(n, normalize(to)), 0.0);
			lit += light_col[i] * ceil(l * 6.0) / 6.0;
		}
		COLOR.rgb = min(COLOR.rgb * (vec3(0.8) + lit * 0.9), vec3(1.0));
	}
}
