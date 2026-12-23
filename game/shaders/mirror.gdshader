shader_type canvas_item;
// What mirrors show (mirrors.gd), by its `look`:
// 0  a figure of glass: each tone becomes a tone of glass, as light as it was; red stays red (Lio's scarf); a bar of light runs over it
// 1  seen in a standing mirror: some of the night in the glass lies over it
// 2  seen in the pool, as far as that has run out: only below the ground's line, its rows moved aside by the ripples, half of the water over it
// 3  the pool: as far as it has run out from its `middle`, a bright rim round it; it ripples too
// 4  the cracks in it: as far as they have run
const vec3 TONES[6] = { vec3(0.157, 0.157, 0.322), vec3(0.243, 0.275, 0.478), vec3(0.384, 0.447, 0.667), vec3(0.612, 0.698, 0.871),
	vec3(0.839, 0.910, 0.980), vec3(1.0, 1.0, 1.0) };
const vec3 NIGHT = vec3(0.157, 0.157, 0.322);
const vec3 EMBER = vec3(1.0, 0.443, 0.208);
const vec3 RIM = vec3(0.965, 0.980, 1.0);

uniform int look = 0;
uniform float cut = 100000.0;                          // nothing is drawn below this (px from the sprite's own origin)
uniform vec2 middle = vec2(0.0);
uniform float radius = 0.0;
uniform bool near = false;                             // look 2: he is right under the water
uniform float bright = 0.0;                            // all light

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	if (at.y > cut) {
		discard;
	}
	vec2 px = floor(at);
	if (look >= 2) {
		float aside = look == 4 ? 0.0 : floor(sin(px.y * 0.35 + TIME * 1.7) * 1.25 + 0.5);
		vec4 c = texture(TEXTURE, UV + vec2(aside * TEXTURE_PIXEL_SIZE.x, 0.0));
		vec2 p = (px - middle) / vec2(1.0, 0.72);
		float far = length(p) + 5.0 * sin(atan(p.y, p.x) * 7.0) + 3.0 * sin(atan(p.y, p.x) * 17.0 + 1.0);
		if (far > radius) {
			discard;
		}
		if (look == 2) {
			if (near) {                                    // he is right under it: clear, his eyes burn, and light runs along his edge
				if (c.a > 0.5 && c.r > 0.6 && c.r > c.g * 1.6 && c.b < 0.5) {
					c.rgb = EMBER;
				}
				vec2 to = TEXTURE_PIXEL_SIZE;
				float edge = max(max(texture(TEXTURE, UV + vec2(to.x, 0.0)).a, texture(TEXTURE, UV - vec2(to.x, 0.0)).a),
					max(texture(TEXTURE, UV + vec2(0.0, to.y)).a, texture(TEXTURE, UV - vec2(0.0, to.y)).a));
				if (c.a < 0.5 && edge > 0.5) {
					c = vec4(TONES[4], 1.0);
				}
			} else {
				c.a *= 0.55;
			}
			c.a *= step(0.0, at.y);
		} else if (look == 3 && far > radius - 2.5) {
			c.rgb = RIM;
		}
		COLOR = c;
	} else {
		vec3 c = COLOR.rgb;
		if (look == 1) {
			c = mix(c, NIGHT, 0.26);
		} else if (!(c.r > 0.5 && c.r > c.g * 1.7 && c.r > c.b * 1.5)) {
			float l = dot(c, vec3(0.3, 0.59, 0.11));
			c = TONES[int(l > 0.10) + int(l > 0.20) + int(l > 0.36) + int(l > 0.55) + int(l > 0.80)];
			if (mod(px.x + px.y * 0.8 - floor(TIME * 60.0), 110.0) < 2.0) {
				c = TONES[5];
			}
		}
		COLOR.rgb = mix(c, TONES[5], bright);
	}
}
