shader_type canvas_item;
// Lava by colour cycling (color-cycling skill): each pixel holds a start in a ring of colours (R), the ring's
// row (G) and length (B); the ring turns one entry per whole step. No blending: only the ramp's colours.
uniform sampler2D ramp : filter_nearest;
uniform float steps_per_s = 12.0;

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	if (t.a < 0.5) discard;
	int start = int(round(t.r * 255.0));
	int row = int(round(t.g * 255.0));
	int ring = max(1, int(round(t.b * 255.0)));
	int step = int(floor(TIME * steps_per_s));
	int i = (start + ring - (step % ring)) % ring;
	COLOR = texelFetch(ramp, ivec2(i, row), 0);
}
