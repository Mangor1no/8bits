shader_type canvas_item;
// The fog that the Lost Caravan rolls out of (fogbound.gd: Fog), pixel by pixel, in hard steps with a checker between them. It stands like a
// wall round the temple, reaches in over its floor, and drifts; it opens round Lio, and its lanterns turn it gold. One of it lies on the
// floor, and one, `high`, over everyone. From where the wagon falls it burns away.
const vec2 ROOM = vec2(400.0, 304.0);
const float LEFT = -80.0;                              // (levels/stage.gd)
const float WALL = 22.0;                               // so far down the back wall it hangs
const vec3 PALE = vec3(0.659, 0.671, 0.863);
const vec3 MIST = vec3(0.510, 0.510, 0.725);
const vec3 HAZE = vec3(0.373, 0.361, 0.565);
const vec3 DUSK = vec3(0.243, 0.224, 0.400);
const vec3 NIGHT = vec3(0.145, 0.125, 0.243);
const vec3 DIM = vec3(0.137, 0.106, 0.278);            // what it does to the light of the day on the floor
const vec3 DARK = vec3(0.070, 0.060, 0.090);           // the last of the banks
const vec3 WHITE = vec3(1.0, 0.957, 0.788);
const vec3 GOLD = vec3(1.0, 0.804, 0.482);
const vec3 EMBER = vec3(0.804, 0.518, 0.471);

uniform bool high = false;
uniform float reach = 0.0;                             // how far in from the edges it comes, px (below 0: so far out it still is)
uniform float lies = 0.0;                              // how much of it lies about on the floor, 0 to 1
uniform vec2 who = vec2(-999.0);
uniform vec3 lamps[4];                                 // x, y, and how far they shine
uniform int n = 0;
uniform int eyes = 0;                                  // so many of them look out of it: they are seen however thin it is
uniform vec2 dawn = vec2(0.0);
uniform float goes = 0.0;                              // so far out from there it has burned away

varying vec2 at;

void vertex() {
	at = VERTEX;
}

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float cloud(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 px = floor(at);
	float t = floor(TIME * 12.0) / 12.0;
	float even = mod(px.x + px.y, 2.0) < 0.5 ? 0.0 : 1.0;
	float drift = 0.6 * cloud(vec2(px.x / 38.0 - t * 0.20, px.y / 19.0)) + 0.4 * cloud(vec2(px.x / 17.0 + t * 0.31, px.y / 9.0 + 40.0));
	vec2 on = px - vec2(LEFT, 0.0);
	float inside = min(min(on.x, ROOM.x - 1.0 - on.x), min(on.y - WALL, ROOM.y - 1.0 - on.y));
	bool out_there = on.x < 0.0 || on.y < 0.0 || on.x >= ROOM.x || on.y >= ROOM.y;
	float deep = max(reach, 0.0) * (1.7 * drift - 0.1) + min(reach, 0.0) - inside + even * 1.6;        // px into the bank, from its ragged edge
	vec4 c = vec4(0.0);
	if (high) {
		if (deep > 0.0) {
			float big = 0.66 * cloud(vec2(px.x / 74.0 - t * 0.05, px.y / 47.0 + 5.0)) + 0.34 * cloud(vec2(px.x / 27.0 + t * 0.09, px.y / 18.0 + 90.0));
			float back = length(max(max(-on, on - ROOM + 1.0), vec2(0.0))) + 74.0 * (0.52 - big) + even * 1.6;       // banks behind banks, darker and darker
			c.rgb = back < 7.0 ? PALE : back < 24.0 ? MIST : back < 46.0 ? HAZE : back < 74.0 ? DUSK : back < 108.0 ? NIGHT : DARK;
			c.a = deep < 5.0 ? 0.32 : deep < 11.0 ? 0.58 : deep < 18.0 ? 0.84 : 1.0;
			float near = length((px - who + vec2(0.0, 12.0)) / vec2(1.0, 1.15)) + even * 2.0;
			if (!out_there && near < 30.0) {
				c.a = near < 21.0 ? 0.0 : min(c.a, 0.34);
			}
		}
	} else {
		float d = drift * 0.9 + lies * 0.42 - 0.70 + 0.22 * clamp(1.0 - inside / 58.0, 0.0, 1.0) + even * 0.022;
		float dim = floor(clamp(lies * 1.7, 0.0, 1.0) * 6.0) / 6.0 * 0.46;
		c = d < 0.0 ? vec4(DIM, dim) : d < 0.10 ? vec4(mix(DIM, HAZE, 0.6), dim) : d < 0.21 ? vec4(HAZE, dim) : vec4(MIST, dim);
	}
	for (int i = 0; i < n; i++) {
		float far = length((px - lamps[i].xy) / vec2(1.0, high ? 0.9 : 0.62)) / max(lamps[i].z, 1.0) + even * 0.05 + 0.05 * sin(t * 9.0);
		if (far < 1.0) {
			vec3 warm = far < 0.34 ? WHITE : far < 0.66 ? GOLD : EMBER;
			if (high) {
				c = i < eyes ? vec4(warm, max(c.a, far < 0.66 ? 1.0 : 0.62)) : c.a > 0.0 && far < 0.6 ? vec4(far < 0.3 ? GOLD : EMBER, c.a) : c;
			} else if (!out_there && i >= eyes) {
				c = vec4(warm, far < 0.66 ? 0.36 : 0.2);
			}
		}
	}
	if (goes > 0.0) {
		vec2 q = (px - dawn) / vec2(1.0, 0.8);
		float day = goes - length(q) - 9.0 * drift + even * 2.0;
		if (day > 0.0) {
			c = vec4(0.0);
		} else if (day > -22.0 && (high || c.a > 0.0)) {
			c.rgb = day > -7.0 ? WHITE : day > -15.0 ? GOLD : EMBER;
		}
	}
	COLOR = c;
}
