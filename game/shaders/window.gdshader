shader_type canvas_item;
// One looks through him into the Night (hollow_keeper.gd, burden.gd). In his sheets, and in those of his things, a window has an alpha of one half, and nothing else has: there the
// stars are, and they stand still, whatever goes by in front of them. With `flood` it is not a sheet at all, but the Night that runs together on the ground, out of all its pools; with `rush`
// a ring of it that runs out from the first of them.
// The rest is flash.gdshader: the white of a blow, and red.
// COLOR already holds texture x modulate here: don't sample and multiply again.
uniform float amount : hint_range(0.0, 1.0) = 0.0;
uniform vec3 tint = vec3(1.0);
uniform bool keep_outline = false;
uniform int tod = 0;
uniform float cut = 100000.0;
uniform float gone = 0.0;
uniform sampler2D night : filter_nearest, repeat_enable;
uniform int sky = 0;                                   // which of its six drawings: 0 and 1 it twinkles, 2 to 4 the stars go out, 5 there are none
uniform vec2 drift = vec2(0.0);                        // px: it goes by, very slowly
uniform vec2 pools[6];                                 // where it comes out of the ground,
uniform float flood = -1.0;                            // and how far it has run by now (px over the ground); below 0 there is none
uniform vec2 rush = vec2(-1.0);                        // the front of that ring, and its back
uniform float above = -100000.0;                       // nothing of it lies above this row of the world
uniform vec3 left_free = vec3(0.0);                    // where there still is ground: its middle, and how far round it

varying float down;
varying float row;
varying vec2 spot;

void vertex() {
	down = VERTEX.y;
	spot = VERTEX;
	row = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).y;
}

vec3 stars(vec2 at) {
	vec2 p = mod(floor(at) + drift, 256.0) + 0.5;
	return texture(night, vec2((p.x + 256.0 * float(sky)) / 1536.0, p.y / 256.0)).rgb;
}

void fragment() {
	if (down > cut || row < above) {
		discard;
	}
	if (gone > 0.0) {
		ivec2 g = ivec2(mod(floor(spot), 4.0));
		int bayer[16] = int[](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
		if ((float(bayer[g.y * 4 + g.x]) + 0.5) / 16.0 < gone) {
			discard;
		}
	}
	vec3 c = COLOR.rgb;
	if (rush.x >= 0.0) {
		vec2 at = floor(spot) + 0.5;
		vec2 to = (at - pools[0]) * vec2(1.0, 2.0);
		float a = atan(to.y, to.x);
		float far = length(to) * (1.0 + 0.06 * sin(5.0 * a) + 0.035 * sin(11.0 * a + 1.0) + 0.02 * sin(23.0 * a));
		float before = rush.x - far;
		float behind = far - rush.y;
		if (before < 0.0 || behind < 0.0 || length((at - left_free.xy) / vec2(1.0, 0.62)) < left_free.z) {
			discard;
		}
		COLOR = vec4(min(before, behind) >= 5.0 ? stars(FRAGCOORD.xy) : behind < before ? vec3(56.0, 41.0, 106.0) / 255.0 : before < 1.7 ? vec3(206.0, 192.0, 236.0) / 255.0 : vec3(146.0, 96.0, 230.0) / 255.0, 1.0);
	} else if (flood >= 0.0) {
		vec2 at = floor(spot) + 0.5;
		float far = 1000.0;
		for (int i = 0; i < 6; i++) {
			vec2 to = (at - pools[i]) * vec2(1.0, 2.0);
			float a = atan(to.y, to.x);
			far = min(far, length(to) * (1.0 + 0.07 * sin(3.0 * a + float(i)) + 0.04 * sin(7.0 * a + 2.0 * float(i))));
		}
		float in_ = min(flood - far, length((at - left_free.xy) * vec2(1.0, 2.0)) - left_free.z);
		if (in_ < 0.0) {
			discard;
		}
		COLOR = vec4(in_ < 1.6 ? vec3(138.0, 122.0, 168.0) / 255.0 : in_ < 3.2 ? vec3(30.0, 21.0, 62.0) / 255.0 : stars(FRAGCOORD.xy), 1.0);
	} else {
		if (COLOR.a > 0.3 && COLOR.a < 0.7) {
			c = stars(FRAGCOORD.xy);
			COLOR.a = 1.0;
		}
		float lum = dot(c, vec3(0.3, 0.59, 0.11));
		COLOR.rgb = mix(c, tint, (keep_outline && lum <= 60.0 / 255.0) ? 0.0 : amount);
	}
}
