shader_type canvas_item;
// The light of the hour and the weather over the whole picture (overworld/<region>.json, sky): some of the colour goes out of it, it is
// multiplied, and a little is added. At night each lamp clears a pool in three hard steps; where two meet, the brighter one counts.
uniform sampler2D screen : hint_screen_texture, filter_nearest;
uniform sampler2D clouds : repeat_enable, filter_nearest;
uniform vec3 mul = vec3(1.0);
uniform vec3 add = vec3(0.0);
uniform float grey = 0.0;
uniform float cloudy = 0.0;
uniform float night = 0.0;
uniform vec2 corner = vec2(0.0);
uniform vec2 view = vec2(640.0, 360.0);
uniform int lamps = 0;
uniform vec3 lamp_at[24];
uniform vec3 lamp_col[24];

void fragment() {
	vec3 c = texture(screen, SCREEN_UV).rgb;
	vec2 at = floor(UV * view) + corner;
	c *= mix(vec3(1.0), vec3(0.66, 0.64, 0.80), step(0.5, texture(clouds, (at + vec2(TIME * 12.0, TIME * 4.0)) / 512.0).a) * 0.65 * cloudy);
	c = mix(c, vec3(dot(c, vec3(0.30, 0.59, 0.11))), grey);
	vec3 light = mul;
	for (int i = 0; i < lamps; i++) {
		vec2 d = (at + 0.5 - lamp_at[i].xy) * vec2(1.0, 1.25);
		float r = length(d) / lamp_at[i].z;
		float f = r < 0.62 ? 0.90 : r < 1.05 ? 0.58 : r < 1.45 ? 0.30 : 0.0;
		light = max(light, mix(mul, lamp_col[i], f * night));
	}
	COLOR = vec4(c * light + add, 1.0);
}
