shader_type canvas_item;
// Water from a distance-to-land map (pixel-water skill): R = distance / 32, A = water. Depth bands, waves
// rolling toward the land, foam breathing at the edge. G = a reflection's tone (1 darkest .. 3), baked from
// the far bank's trees squashed to 55%: its rows wobble by whole pixels and the darker colour wins.
// Only the six palette colours ever show.
uniform vec4 deep : source_color;
uniform vec4 mid : source_color;
uniform vec4 shallow : source_color;
uniform vec4 shoal : source_color;
uniform vec4 wave : source_color;
uniform vec4 foam : source_color;

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	if (t.a < 0.5) discard;
	float d = t.r * 32.0;
	int band = 0;
	if (d < 26.0) band = 1;
	if (d < 13.0) band = 2;
	if (d < 5.0) band = 3;
	vec2 px = UV / TEXTURE_PIXEL_SIZE;
	float amp = d < 3.0 ? 0.0 : (d < 12.0 ? 1.0 : 2.0);
	float dx = round(amp * sin(0.75 * floor(px.y) - TIME * 2.0 * 6.2832 / 5.0));
	float r = texture(TEXTURE, UV + vec2(dx * TEXTURE_PIXEL_SIZE.x, 0.0)).g * 255.0 / 60.0;
	int refl = int(round(r));
	if (refl > 0) band = min(band, refl - 1);
	vec4 c = band == 0 ? deep : band == 1 ? mid : band == 2 ? shallow : shoal;
	if (refl == 0 && d > 4.0 && d < 20.0 && mod(d + TIME * 4.4, 11.0) < 1.6) c = wave;
	if (d < 2.2 + 1.1 * sin(2.5 * TIME)) c = foam;
	COLOR = c;
}
