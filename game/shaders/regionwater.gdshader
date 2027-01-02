shader_type canvas_item;
// A huge map's water in six layers, as on the preview page (page/js/region.js): depth, the light of the sky, what it mirrors, the near shore, the far bank, what falls
// into it and drifts on it. Every pixel is the number of a tone, looked up at the end; none is ever a mixture. The texture is a plan (art/src/maps/kit.py, water_map):
// R = how far from the land (up to 15 px) + 16 * which way it runs, G = 10 * what one sees there, B = how far from the bank's shade, A = water.
uniform vec4 tones[17] : source_color;                 // (the last two a lagoon's alone: the light that plays on its ground, and where it is a little deeper)
uniform bool rains = false;
varying vec2 world;

const float TURN = 6.2831853;
const float BREATH = 2.5;                             // s: once to and fro
const vec2 WAYS[9] = vec2[9](vec2(1.0, 0.0), vec2(1.0, 0.0), vec2(0.7, 0.7), vec2(0.0, 1.0), vec2(-0.7, 0.7), vec2(-1.0, 0.0), vec2(-0.7, -0.7), vec2(0.0, -1.0), vec2(0.7, -0.7));
const int MIRRORED[5] = int[5](0, 0, 1, 8, 9);

float hash(float n) { return fract(abs(sin(mod(n, 6151.0) * 12.9898) * 4375.85453)); }

// the rings of a drop, each at a place and a time of its own: five pictures of a fifth of a second
int ring(vec2 w, float T, vec2 cell, float every, float share, int was) {
	vec2 g = floor(w / cell);
	float q = hash(g.x * 31.0 + g.y * 177.0 + cell.x);
	float t = T / every + q * 7.0;
	float n = floor(t);
	int f = int((t - n) * every * 5.0);
	if (f > 4 || hash(q * 733.0 + n * 3.0) > share) return was;
	vec2 d = w - g * cell - floor(vec2(9.0 + hash(n * 17.0 + q * 911.0) * (cell.x - 18.0), 5.0 + hash(n * 29.0 + q * 577.0) * (cell.y - 10.0)));
	vec2 r = f == 0 ? vec2(1.0, 0.0) : f == 1 ? vec2(2.0, 1.0) : f == 2 ? vec2(4.0, 2.0) : f == 3 ? vec2(6.0, 3.0) : vec2(8.0, 4.0);
	vec2 o = d / (r + 0.5), i = d / max(vec2(0.3), r - 0.5);
	return dot(o, o) <= 1.0 && (f == 0 || dot(i, i) > 1.0) ? (f < 2 ? 6 : 5) : was;
}

// the sea, `far` px from any land: pale over the sand, deeper in steps, a slow swell far out; and two waves on their way in, whole at the beach, in pieces further out, each with a hem of foam behind it
int waves(vec2 w, float far, float T) {
	float open = far + floor(2.2 * sin(w.x * 0.047 + 1.3 * sin(w.y * 0.021)) + 1.6 * sin(w.y * 0.061 + w.x * 0.013) + 0.5);
	float lie = open + min(1.0, far / 70.0) * (15.0 * sin(w.x * 0.0131 + 1.7 * sin(w.y * 0.0087)) + 10.0 * sin(w.y * 0.0173 - w.x * 0.0061 + 1.1));          // (the ground under the deep water has hills of its own)
	int k = lie < 18.0 ? 5 : lie < 50.0 ? 4 : lie < 104.0 ? 14 : lie < 190.0 ? 3 : 2;
	if (open > 50.0) {                                // small crests far out, a few at a time, that come in as slowly as the swell does
		float v = w.y - T * 4.0 + floor(5.0 * sin(w.x * 0.033 + T * 0.25) + 3.0 * sin(w.x * 0.081 - T * 0.2)), row = floor(v / 23.0), c = floor((w.x + row * 37.0) / 46.0);
		float q = hash(c * 31.0 + row * 57.0), x = w.x + row * 37.0 - c * 46.0 - 4.0 - floor(q * 12.0), n = 12.0 + floor(q * 97.0 - 14.0 * floor(q * 97.0 / 14.0));
		if (q < 0.42 && x >= 0.0 && x < n) {
			float e = v - row * 23.0 - floor(1.6 * sin(3.14159 * x / n) + 0.5);
			if (e >= 9.0 && e < 10.0) k = k == 2 ? 14 : 4;
			else if (e >= 10.0 && e < 11.0 && x > 1.0 && x < n - 2.0) k = k == 2 ? 1 : 2;
		}
	}
	float along = w.x + w.y * 0.6;
	for (int i = 0; i < 2; i++) {
		float t = T / 6.4 + float(i) * 0.5, q = fract(t), at = 78.0 * pow(1.0 - q, 1.2) - 1.0, e = open - at, n = floor(t);
		float whole = sin(along * 0.083 + n * 2.7 + float(i)) + 0.6 * sin(along * 0.19 - n * 1.3);
		if (whole < -1.0 + 1.25 * at / 78.0) continue;
		if (e >= 0.0 && e < 2.0) k = 6;
		else if (e >= 2.0 && e < 3.0 + 9.0 * q && hash(floor(w.x / 2.0) * 7.0 + w.y * 3.0) > 0.30 + 0.075 * (e - 2.0)) k = q > 0.55 ? 6 : 5;
		else if (e < 0.0 && e >= -2.0 && k != 6) k = k == 5 ? 4 : k == 4 ? 14 : 3;
	}
	return far < 2.0 ? 6 : k;
}

// a lagoon, ankle deep and as clear as air: pale sand where it ends, turquoise further in, darker over its few hollows, and over all of it the net of light that the small waves throw on the ground
int shoals(vec2 w, float far, int deep, float T) {
	float open = far + floor(1.7 * sin(w.x * 0.061 + T * 0.5) + 1.3 * sin(w.y * 0.073 - w.x * 0.02 + T * 0.35) + 0.5);
	if (far < 2.0) return 6;
	int k = deep == 4 ? 14 : open < 6.0 || deep == 3 ? 7 : deep == 2 ? 4 : deep == 1 ? 16 : 5;
	float net = abs(sin(w.x * 0.123 + 1.7 * sin(w.y * 0.097 + T * 0.6)) + sin(w.y * 0.207 + 1.6 * sin(w.x * 0.066 - T * 0.45)));
	float here = sin(w.x * 0.029 + 1.4 * sin(w.y * 0.037 + T * 0.22)) + sin(w.y * 0.051 - w.x * 0.017 - T * 0.3);          // (it comes and goes, in places)
	if (open <= 9.0 || net >= 0.05 + 0.055 * here) return k;
	return k == 14 ? 4 : k == 4 ? 16 : k == 16 ? 5 : 15;
}

void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

void fragment() {
	ivec2 size = textureSize(TEXTURE, 0), p = min(ivec2(UV * vec2(size)), size - 1);
	vec4 t = texelFetch(TEXTURE, p, 0);
	if (t.a < 0.5) discard;
	vec2 w = floor(world);
	float T = floor(TIME * 10.0) / 10.0, far = floor(t.b * 255.0 + 0.5);
	int r = int(t.r * 255.0 + 0.5), near = r & 15, flow = r >> 4, code = int(t.g * 25.5 + 0.5), k;
	if (code > 20) {                                  // it falls: strands, each at a pace of its own
		float n = hash(floor(w.x / 2.0));
		float q = mod(w.y * (0.8 + n * 0.5) - T * (70.0 + n * 40.0) + n * 97.0, 46.0);
		k = q < 7.0 ? 6 : q < 18.0 ? 5 : q < 32.0 ? 4 : 3;
	} else if (code > 5) k = code + 4;                // a lily pad
	else {
		bool runs = flow > 0 && flow < 9, shoal = flow == 12, sea = flow == 11 || shoal;
		// 1 depth, and 2 the light of the sky: the further from the bank's shade the more of it
		if (runs) k = near < 3 || near > 7 ? 3 : 2;
		else if (shoal) k = shoals(w, far, code, T);
		else if (sea) k = waves(w, far, T);
		else {
			float open = far + round(1.6 * sin(w.x * 0.11 + T * 0.8));
			k = near < 3 ? 3 : open < 14.0 ? (near > 7 ? 1 : 2) : open < 28.0 || flow == 9 ? 3 : flow == 10 ? 14 : 4;
			if (k == 4 && far > 44.0) {               // out on a lake it is a little weaker here and there, with ragged ends
				float x = w.x + 26.0 * hash(w.y);
				if (sin(x * 0.023 + T * 0.21 + 1.7 * sin(w.y * 0.031)) + sin(w.y * 0.061 - T * 0.17 + x * 0.011) < -0.2) k = 14;
			}
		}
		// what drifts: short strokes, with the stream or hardly at all
		vec2 u = w - floor(WAYS[runs ? flow : 0] * (runs ? 26.0 : 2.5) * T), g = floor(u / vec2(26.0, 9.0));
		float q = hash(g.x * 57.0 + g.y * 131.0), much = runs ? 0.40 : 0.17, along = u.x - g.x * 26.0 - floor(mod(q * 37.0, 9.0));
		if (near > 3 && !shoal && !(sea && k > 4) && q < much && fract(T * 0.35 + q * 13.0) < 0.75 && u.y - g.y * 9.0 == floor(mod(q * 389.0, 7.0)) && along >= 0.0 && along < 4.0 + floor(mod(q * 977.0, 6.0)))
			k = q < much * 0.22 ? 5 : k > 4 ? 4 : k + 1;
		// 3 what it mirrors wavers by whole pixels, row by row
		float beat = T * TURN / BREATH;
		vec4 m = texelFetch(TEXTURE, ivec2(clamp(p.x + int(round((far < 3.0 ? 0.0 : far < 30.0 ? 1.0 : 2.0) * sin(w.y * 0.75 - beat))), 0, size.x - 1), p.y), 0);
		int c = m.a < 0.5 ? 0 : int(m.g * 25.5 + 0.5);
		if (c > 0 && c < 5 && !shoal) k = MIRRORED[c];
		// 5 the far bank stands in it, and the water creeps up it by a pixel
		if (!sea && far > 0.0 && far <= (sin(w.x * 0.35 - beat) + 0.5 * sin(w.x * 0.13 + 1.0 - beat) > 0.6 ? 2.0 : 1.0)) k = 0;
		// 4 the near shore: shallow over mud, where it laps
		if (code == 5) {
			float s = w.x + w.y;
			if (near < 3) k = 7;
			if (near == (mod(T, BREATH) < BREATH * 0.5 ? 2 : 3) && sin(s * 0.55 - beat) + 0.6 * sin(s * 0.23 + 1.3 - beat) > 0.55) k = 5;
		}
		// 6 drops
		if (near > 2) {
			if (rains) {
				k = ring(w, T, vec2(26.0, 18.0), 1.1, 0.9, k);
				k = ring(w, T, vec2(34.0, 22.0), 1.3, 0.8, k);
			} else if (!sea) k = ring(w, T, vec2(74.0, 46.0), 3.4, 0.34, k);
		}
	}
	COLOR = tones[k];
}
