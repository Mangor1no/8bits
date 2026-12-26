shader_type canvas_item;
// The square before Concord's shut doors, and the one light on it (lamplight.gd: Square). The sheet holds it six times, two in a row: each stone in the tones of the night, of the
// light's rim, of the light, of right beside the lantern, of the other light, and of the morning. Every pixel is taken from the one whose light falls there: nothing is mixed, every edge
// is hard. A shadow falls away from the light, always, so whoever stands in it throws a band out to the night. One that sleeps is only dusky. One that is about to wake has a red line
// round it and fills up. What is black has hands.
const vec2 GROUND = vec2(1.0, 0.5);                    // the ground is this flat
const vec2 SIZE = vec2(800.0, 400.0);
const vec2 CORNER = vec2(-280.0, -48.0);              // where the picture begins
const float WALL = 34.0;                               // the row where the houses stand on it: a shadow climbs up them
const vec3 RED = vec3(0.894, 0.188, 0.298);
const int AT_NIGHT = 0;
const int AT_RIM = 1;
const int IN_LIGHT = 2;
const int AT_CORE = 3;
const int IN_OTHER = 4;
const int AT_DAWN = 5;

uniform vec2 lamp = vec2(120.0, 166.0);
uniform float wide = 200.0;                            // so far its light gets, px over the ground
uniform vec4 folk[18];                                 // who stands in it: where, half as wide as he is, and his shadow: 0 it sleeps, to 1 it wakes, 1 it is awake
uniform int n = 0;
uniform float grey = 0.0;                              // so far the other light has got,
uniform float dawn = -1000.0;                          // and so far down the morning (it comes from beyond the picture's corner)

varying vec2 at;

void vertex() {
	at = VERTEX;
}

vec2 ground(vec2 px) {
	return (vec2(px.x, max(px.y, WALL)) - lamp) / GROUND;
}

// 0: the light falls there; 1: a shadow, asleep; 2 to 3: it wakes, and 3 is as far as it is full; 4: awake
float shade(vec2 px) {
	vec2 p = ground(px);
	float res = 0.0;
	for (int i = 0; i < n; i++) {
		vec2 b = (folk[i].xy - lamp) / GROUND;
		float far = max(1.0, length(b));
		vec2 u = b / far;
		float along = dot(p, u);
		if (along > far && abs(p.x * u.y - p.y * u.x) * far < folk[i].z * along) {
			float w = folk[i].w;
			res = max(res, w >= 1.0 ? 4.0 : w > 0.0 ? (along - far < ceil(w * 4.0) / 4.0 * 230.0 ? 3.0 : 2.0) : 1.0);
		}
	}
	return res;
}

void fragment() {
	vec2 px = floor(at);
	ivec2 g = ivec2(mod(px, 4.0));
	int bayer[16] = int[](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
	float grain = (float(bayer[g.y * 4 + g.x]) + 0.5) / 16.0 - 0.5;
	float far = length(ground(px)) + max(0.0, WALL - px.y) * 0.8;
	float d = far + grain * 15.0;
	int row = d < wide * 0.27 ? AT_CORE : d < wide * 0.74 ? IN_LIGHT : d < wide ? AT_RIM : AT_NIGHT;
	vec3 red = vec3(0.0);
	float keeps = 1.0;
	float s = shade(px);
	if (s > 0.0) {
		row = s > 2.5 ? AT_NIGHT : min(row, AT_RIM);
		if (s > 1.5) {
			float least = min(min(shade(px + vec2(1.0, 0.0)), shade(px - vec2(1.0, 0.0))), min(shade(px + vec2(0.0, 1.0)), shade(px - vec2(0.0, 1.0))));
			bool edge = least < 1.5 && far < wide + 8.0;
			if (s > 3.5) {
				keeps = edge ? 0.0 : 0.62;
				red = edge ? RED * 0.62 : vec3(0.035, 0.0, 0.02);
			} else {
				keeps = edge ? 0.0 : s > 2.5 ? 0.8 : 1.0;
				red = edge ? RED : s > 2.5 ? RED * 0.3 : RED * 0.1;
			}
		}
	}
	if (grey > 0.0 && d < grey) {
		row = IN_OTHER;
		keeps = 1.0;
		red = vec3(0.0);
	}
	if (px.y + px.x * 0.28 + grain * 18.0 < dawn) {
		row = AT_DAWN;
		keeps = 1.0;
		red = vec3(0.0);
	}
	COLOR = vec4(texture(TEXTURE, (px - CORNER + vec2(float(row % 2), float(row / 2)) * SIZE + 0.5) / (SIZE * vec2(2.0, 3.0))).rgb * keeps + red, 1.0);
}
