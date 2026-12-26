shader_type canvas_item;
// Shadow Lio's sword as long as the ink makes it, and a stroke of its ink, over the ground along any line, pixel by pixel (bargain.gd: Edge). As a warning it is red, its edge solid, filling from its grip on in a
// checker, as marker.gdshader; as it lies there it is black, its two edges of silver, with the slit of a nib. It is as wide here as Edge.half_at has it.
const float LEAN = 0.62;                               // the ground is this flat
const float PI_ = 3.14159265;

uniform vec4 colour : source_color;
uniform vec2 line = vec2(0.0, 1.0);                    // to its point, over the ground
uniform float broad = 0.0;
uniform float fill = 0.0;                              // so far it has come
uniform float dried = 0.0;                             // and so much of it is gone
uniform int kind = 0;                                  // 0 a warning, 1 the sword, 2 a stroke with the brush

varying vec2 at;

void vertex() {
	at = VERTEX;
}

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

float half_at(float t) {
	float s = clamp((t - 0.16) / 0.44, 0.0, 1.0);
	return broad * (0.5 - 0.12 * sin(PI_ * min(1.0, t / 0.34)) + 0.5 * s * s * (3.0 - 2.0 * s)) * (t < 0.66 ? 1.0 : max(0.0, 1.0 - pow(max(0.0, (t - 0.66) / 0.34), 1.7)));
}

void fragment() {
	vec2 px = floor(at);
	vec2 p = px / vec2(1.0, LEAN);
	float far = max(length(line), 1.0);
	vec2 way = line / far;
	float along = dot(p, way);
	float across = p.x * way.y - p.y * way.x;
	float t = along / far;
	if (t < 0.0 || t > 1.0) {
		discard;
	}
	float off;
	if (kind == 2) {
		off = broad - abs(across);
		float rag = 2.4 * hash(vec2(floor(along / 3.0), step(0.0, across)));
		if (off < rag || t > fill - 0.05 * hash(vec2(floor(across / 2.0), 3.0)) || t > 0.62 && hash(vec2(floor(across / 1.6), 7.0)) < (t - 0.62) * 1.9) {
			discard;                                   // the hairs of the brush run dry
		}
		off -= rag;
	} else {
		off = half_at(t) - abs(across);
		if (off < 0.0 || kind == 1 && t > fill) {
			discard;
		}
	}
	if (kind == 0) {
		if (off > 1.7 && (t > fill || mod(px.x + px.y, 2.0) > 0.5)) {
			discard;
		}
		COLOR = colour;
	} else {
		if (hash(floor(px / 2.0)) < dried * 1.02) {
			discard;                                   // it dries, in flakes
		}
		bool lit = across < 0.0;                       // one edge has the light
		vec3 c = vec3(0.055, 0.035, 0.1);
		if (off < 1.5) {
			c = lit ? vec3(0.918, 0.941, 0.98) : vec3(0.384, 0.408, 0.518);
		} else if (off < 3.2) {
			c = lit ? vec3(0.651, 0.682, 0.769) : vec3(0.196, 0.204, 0.298);
		} else if (kind == 1 && abs(across) < 1.0 && t > 0.1 && t < 0.62) {
			c = vec3(0.02, 0.01, 0.04);
		} else if (kind == 1 && t > 0.07 && t < 0.84 && abs(across / broad + 0.36 * (1.0 - 0.35 * t)) < 0.075 - 0.05 * t) {
			c = mod(along + 3.0 * across, 47.0) < 33.0 ? vec3(0.588, 0.408, 0.965) : vec3(0.402, 0.267, 0.722);       // its light runs along it
		} else if (kind == 2 && hash(vec2(floor(across / 1.5), 11.0)) > 0.78 && hash(vec2(floor(along / 38.0 + across), 5.0)) > 0.3) {
			c = vec3(0.282, 0.165, 0.549);             // the hairs of the brush
		} else if (hash(vec2(floor(along / 7.0), floor(across / 5.0))) > 0.66) {
			c = vec3(0.121, 0.075, 0.21);
		}
		if (kind == 2 && off < 2.4) {
			c = lit ? vec3(0.573, 0.376, 0.902) : vec3(0.282, 0.165, 0.549);
		}
		COLOR = vec4(c, 1.0);
	}
}
