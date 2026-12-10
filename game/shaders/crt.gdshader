shader_type canvas_item;
// An optional CRT look (camera-and-screen skill), drawn at the window's real pixels (the game switches to
// canvas_items stretch while it is on): slight curvature, each game row a scanline beam that widens with
// brightness, an RGB phosphor mask 2 screen px per stripe, the edges darkened, a boost. Off by default.
uniform sampler2D screen : hint_screen_texture, filter_nearest;
uniform vec2 game_size = vec2(360.0, 640.0);

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv * 2.0 - 1.0;
	c *= vec2(1.0 + c.y * c.y * 0.031, 1.0 + c.x * c.x * 0.041);
	uv = c * 0.5 + 0.5;
	if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) {
		COLOR = vec4(0.0, 0.0, 0.0, 1.0);
	} else {
		vec2 p = uv * game_size;
		vec3 col = vec3(0.0);
		float y = p.y - 0.5;
		for (int k = 0; k < 2; k++) {
			float row = floor(y) + float(k);
			vec3 s = texture(screen, vec2(p.x, row + 0.5) / game_size).rgb;
			vec3 lin = pow(s, vec3(2.4));
			vec3 sigma = mix(vec3(0.21), vec3(0.40), pow(lin, vec3(0.6)));
			float d = y - row;
			col += lin * exp(-0.5 * d * d / (sigma * sigma));
		}
		col *= 1.32;
		int stripe = int(floor(FRAGCOORD.x / 2.0)) % 3;
		vec3 mask = vec3(0.62);
		if (stripe == 0) mask.r = 1.22; else if (stripe == 1) mask.g = 1.22; else mask.b = 1.22;
		col *= mask;
		col *= 1.0 - 0.22 * pow(clamp(dot(c, c) * 0.5, 0.0, 1.0), 1.5);
		COLOR = vec4(pow(clamp(col * 1.5, 0.0, 1.0), vec3(1.0 / 2.2)), 1.0);
	}
}
