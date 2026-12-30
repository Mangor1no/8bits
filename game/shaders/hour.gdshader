shader_type canvas_item;
// The light of the hour and the weather over the whole picture (overworld/<region>.json, sky): some of the colour goes out of it, it is
// multiplied, and a little is added. At night each lamp clears a soft pool, as flat as the ground it lies on, that fades out to nothing;
// where two meet they add up without an edge. What burns high up (a street lamp's head) has a small glow of its own there.
uniform sampler2D screen : hint_screen_texture, filter_nearest;
uniform vec3 mul = vec3(1.0);
uniform vec3 add = vec3(0.0);
uniform float grey = 0.0;
uniform float night = 0.0;
uniform vec2 corner = vec2(0.0);
uniform vec2 view = vec2(640.0, 360.0);
uniform int lamps = 0;
uniform vec4 lamp_at[48];     // where its pool lies, how far it reaches, how high over it the flame is (0: none to be seen)
uniform vec4 lamp_col[48];    // its colour, and how strong it is

const float GLOW = 30.0;      // px: how far the glow round a flame reaches

void fragment() {
	vec3 c = texture(screen, SCREEN_UV).rgb;
	vec2 at = floor(UV * view) + corner + 0.5;
	c = mix(c, vec3(dot(c, vec3(0.30, 0.59, 0.11))), grey);
	vec3 light = mul;
	vec3 glow = vec3(0.0);
	for (int i = 0; i < lamps; i++) {
		vec2 d = at - lamp_at[i].xy;
		vec2 q = d * vec2(1.0, 1.55) / lamp_at[i].z;
		float f = max(0.0, 1.0 - dot(q, q));
		light = mix(light, lamp_col[i].rgb, f * f * lamp_col[i].a * night);
		if (lamp_at[i].w > 0.0) {
			float g = max(0.0, 1.0 - length(d + vec2(0.0, lamp_at[i].w)) / GLOW);
			glow += lamp_col[i].rgb * (g * g * 0.62 * night);
		}
	}
	COLOR = vec4(c * light + add + glow, 1.0);
}
