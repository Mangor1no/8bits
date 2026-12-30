shader_type canvas_item;
// A strike's telegraph on the ground (boss.gd, Marker), pixel by pixel: a ring that fills inward, to its hole if it has one, or, with a line, a band
// that fills along it from its start, in a checker, its edge solid; while it only aims, a dotted line. With an angle, `wide`, a
// ring is a fan, so far to either side of `ahead`, and fills outward. With `lids` it is an eye that fills from its pupil. A band with a
// `head` ends in a disc so far round. `bands` are several such lines from one place. All are as wide here as Marker.holds has them.
const float FEET = 9.0;
const float RIM = 2.8;                                  // px: its edge, whatever its size
const float LID = 1.75;

uniform vec4 colour : source_color;
uniform float lean = 0.62;                              // the ground is this flat
uniform float radius = 20.0;
uniform float hole = 0.0;
uniform vec2 line = vec2(0.0);
uniform float head = 0.0;
uniform vec2 bands[5];
uniform int many = 0;                                   // so many of them: broad lines from one place, with one edge round them all
uniform float fill = 0.0;
uniform bool aims = false;
uniform float wide = 0.0;
uniform vec2 ahead = vec2(1.0, 0.0);
uniform vec2 lids = vec2(0.0);
uniform float top = -10000.0;                           // the floor ends there: none of it on a wall
uniform float odd = 0.0;                                // the checker is the ground's, not its own: where two of them lie on each other it stays one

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
	} else if (lids.x > 0.0) {
		float u = abs(px.x) / lids.x;
		float left = u < 1.0 ? lids.y * (1.0 - pow(u, LID)) - abs(px.y) : -1.0;      // px: up or down, to its lid
		lit = left >= 0.0 && (left < 2.4 || length(px / vec2(1.0, lean)) < 1.18 * lids.x * fill && mod(px.x + px.y + odd, 2.0) < 0.5);
	} else {
		vec2 p = px / vec2(1.0, lean);
		vec2 way = line / vec2(1.0, lean);
		float far = length(way);
		float edge = length(p) / radius;               // 0 in the middle, 1 on the edge, more outside
		float in_ = hole / radius;
		float rim = 1.0 - RIM / radius;
		bool full = edge > 1.0 - fill * (in_ > 0.0 ? 1.0 - in_ : rim);
		if (wide > 0.0 && far == 0.0) {
			float off = wide - abs(atan(ahead.x * p.y - ahead.y * p.x, dot(ahead, p)));       // inside its sides
			float r = max(length(p), 0.01);
			full = edge < fill;
			bool line_ = off < 0.0 ? r > FEET - 1.6 : r > radius - 3.0 || off < 1.57 && r * sin(off) < 1.3 && r > FEET;
			edge = r > radius || off < 0.0 && r > FEET ? 2.0 : r < hole ? 0.0 : line_ ? 1.0 : min(edge, rim - 0.001);
		}
		if (far > 0.0) {
			float along = dot(p, way) / far;
			float across = abs(p.x * way.y - p.y * way.x) / far;
			edge = max(across / radius, 1.0 + max(-along, along - far) / radius);
			full = along < (far + head) * fill;
			if (head > 0.0) {                          // (as deep inside as in the one of the two that has it deeper)
				edge = max(0.0, 1.0 - max((1.0 - edge) * radius, head - length(p - way)) / radius);
			}
		}
		if (many > 0) {                                // (as deep inside as in the one of them that has it deepest)
			edge = 2.0;
			full = false;
			for (int i = 0; i < many; i++) {
				vec2 to = bands[i] / vec2(1.0, lean);
				float long_ = length(to);
				float along = dot(p, to) / long_;
				float own = max(abs(p.x * to.y - p.y * to.x) / long_ / radius, 1.0 + max(-along, along - long_) / radius);
				edge = min(edge, own);
				full = full || own <= 1.0 && along < long_ * fill;
			}
		}
		lit = edge <= 1.0 && edge >= in_ && (edge > rim || edge < in_ + 1.8 / radius && in_ > 0.0 || (full && mod(px.x + px.y + odd, 2.0) < 0.5));
	}
	if (!lit || px.y < top) {
		discard;
	}
	COLOR = colour;
}
