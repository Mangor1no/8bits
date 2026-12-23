shader_type canvas_item;
// A strike's telegraph on the ground (boss.gd, Marker), pixel by pixel: a ring that fills inward, to its hole if it has one, or, with a line, a band
// that fills along it from its start, in a checker, its edge solid; while it only aims, a dotted line. The ring and the
// band are as wide here as Marker.holds has them.
const float FLAT = 0.62;

uniform vec4 colour : source_color;
uniform float radius = 20.0;
uniform float hole = 0.0;
uniform vec2 line = vec2(0.0);
uniform float fill = 0.0;
uniform bool aims = false;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	bool lit;
	if (aims) {
		float t = abs(line.x) > abs(line.y) ? px.x / line.x : px.y / line.y;
		lit = t >= 0.0 && t <= 1.0 && floor(line * t + 0.5) == px && mod(t * length(line), 6.0) < 3.0;
	} else {
		vec2 p = px / vec2(1.0, FLAT);
		vec2 way = line / vec2(1.0, FLAT);
		float far = length(way);
		float edge = length(p) / radius;               // 0 in the middle, 1 on the edge, more outside
		float in_ = hole / radius;
		bool full = edge > 1.0 - fill * (in_ > 0.0 ? 1.0 - in_ : 0.86);
		if (far > 0.0) {
			float along = dot(p, way) / far;
			float across = abs(p.x * way.y - p.y * way.x) / far;
			edge = max(across / radius, 1.0 + max(-along, along - far) / radius);
			full = along < far * fill;
		}
		lit = edge <= 1.0 && edge >= in_ && (edge > 0.86 || edge < in_ + 0.06 && in_ > 0.0 || (full && mod(px.x + px.y, 2.0) < 0.5));
	}
	if (!lit) {
		discard;
	}
	COLOR = colour;
}
