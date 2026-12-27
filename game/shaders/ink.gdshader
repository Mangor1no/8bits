shader_type canvas_item;
// The strokes that the Book writes for Shadow Lio, and those with his sword, over the ground along any line, pixel by pixel (bargain.gd: Ink). As a warning it is red, its edge solid, filling from him on in a checker, as marker.gdshader;
// as it lies there it is black, and wet: it runs out in streaks from where he stands, and light lies along its edge. It is as wide here as Ink.half_at has it.
const float LEAN = 0.62;                               // the ground is this flat
const float NARROW = 26.0;

uniform vec4 colour : source_color;
uniform vec2 line = vec2(0.0, 1.0);                    // to its end, over the ground
uniform float broad = 0.0;
uniform float fill = 0.0;                              // so far it has come
uniform float dried = 0.0;                             // and so much of it is gone
uniform int kind = 0;                                  // 0 a warning, 1 a stroke of the Book's, with all its ink, 2 one with his sword
uniform float top = -10000.0;                          // the floor ends there
uniform float odd = 0.0;                               // the checker is the ground's, not its own (marker.gdshader)

varying vec2 at;

void vertex() {
	at = VERTEX;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

float half_at(float along, float far) {
	float end = min(26.0, far * 0.3);
	float past = max(0.0, (along - far + end) / end);
	return mix(NARROW, broad, along / far) * sqrt(max(0.0, 1.0 - past * past));
}

void fragment() {
	vec2 px = floor(at);
	vec2 p = px / vec2(1.0, LEAN);
	float far = max(length(line), 1.0);
	vec2 way = line / far;
	float along = dot(p, way);
	float across = p.x * way.y - p.y * way.x;
	float t = along / far;
	if (t < 0.0 || t > 1.0 || px.y < top) {
		discard;
	}
	float off;
	float wide = half_at(along, far);
	if (kind == 2) {
		off = broad - abs(across);
		float rag = 2.4 * hash(vec2(floor(along / 3.0), step(0.0, across)));
		if (off < rag || t > fill - 0.05 * hash(vec2(floor(across / 2.0), 3.0)) || t > 0.62 && hash(vec2(floor(across / 1.6), 7.0)) < (t - 0.62) * 1.9) {
			discard;                                   // the hairs of the brush run dry
		}
		off -= rag;
	} else {
		off = wide - abs(across);
		if (kind == 1) {                               // its edge is ragged, and so is its front as it runs
			off -= 2.6 * hash(vec2(floor(along / 5.0), step(0.0, across))) * (t > 0.1 ? 1.0 : t * 10.0);
			off = min(off, (fill - t) * far - 9.0 * hash(vec2(floor(8.0 * across / wide), 3.0)) + (fill < 1.0 ? 0.0 : 9.0));
		}
		if (off < 0.0) {
			discard;
		}
	}
	if (kind == 0) {
		if (off > 1.7 && (t > fill || mod(px.x + px.y + odd, 2.0) > 0.5)) {
			discard;
		}
		COLOR = colour;
	} else {
		if (0.45 * hash(floor(px / 2.0)) + 0.55 * t < dried * 1.02) {
			discard;                                   // it dries, in flakes, from him on
		}
		bool lit = across < 0.0;                       // one edge has the light
		vec3 c = vec3(0.055, 0.035, 0.1);
		float streak = floor(11.0 * across / wide);    // (they run apart, as it does)
		if (kind == 1 && off < 1.6) {
			c = lit || t > 0.93 ? vec3(0.808, 0.667, 0.988) : vec3(0.384, 0.235, 0.714);
		} else if (kind == 1 && off < 3.4) {
			c = lit || t > 0.93 ? vec3(0.384, 0.235, 0.714) : vec3(0.196, 0.118, 0.384);
		} else if (kind == 1 && hash(vec2(streak, 11.0)) > 0.52 && hash(vec2(floor(along / 23.0 + 7.0 * hash(vec2(streak, 2.0))), streak)) > 0.55 && fract(11.0 * across / wide) < 0.42) {
			c = lit ? vec3(0.329, 0.259, 0.525) : vec3(0.196, 0.118, 0.384);
		} else if (kind == 2 && hash(vec2(floor(across / 1.5), 11.0)) > 0.78 && hash(vec2(floor(along / 38.0 + across), 5.0)) > 0.3) {
			c = vec3(0.282, 0.165, 0.549);             // the hairs of the brush
		} else if (hash(vec2(floor(across / 2.3), floor(along / 31.0 + 5.0 * hash(vec2(floor(across / 2.3), 17.0))))) > 0.7) {
			c = vec3(0.121, 0.075, 0.21);              // long hairs, no bricks
		}
		if (kind == 2 && off < 2.4) {
			c = lit ? vec3(0.573, 0.376, 0.902) : vec3(0.282, 0.165, 0.549);
		}
		COLOR = vec4(c, 1.0);
	}
}
