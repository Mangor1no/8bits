shader_type canvas_item;
// Water from a distance-to-land map (pixel-water skill): R = distance / 32, A = water. Depth bands, waves
// rolling toward the land, foam breathing at the edge. Only the six palette colours ever show.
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
	vec4 c = deep;
	if (d < 26.0) c = mid;
	if (d < 13.0) c = shallow;
	if (d < 5.0) c = shoal;
	if (d > 4.0 && d < 20.0 && mod(d + TIME * 4.4, 11.0) < 1.6) c = wave;
	if (d < 2.2 + 1.1 * sin(2.5 * TIME)) c = foam;
	COLOR = c;
}
