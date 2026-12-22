shader_type canvas_item;
// Lio's edge in Flick's warm light, drawn on a boss that hides him (see-through-cover, the outline look): the
// clear pixels that touch his frame's opaque ones, in one flat colour.
uniform vec4 light : source_color = vec4(1.0, 0.914, 0.659, 1.0);

void fragment() {
	vec2 p = TEXTURE_PIXEL_SIZE;
	float edge = max(max(texture(TEXTURE, UV + vec2(p.x, 0.0)).a, texture(TEXTURE, UV - vec2(p.x, 0.0)).a),
		max(texture(TEXTURE, UV + vec2(0.0, p.y)).a, texture(TEXTURE, UV - vec2(0.0, p.y)).a));
	COLOR = vec4(light.rgb, step(0.5, edge) * step(texture(TEXTURE, UV).a, 0.5));
}
