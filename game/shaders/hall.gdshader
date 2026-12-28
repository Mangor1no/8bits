shader_type canvas_item;
// The hall of the last fight in one of its four lights (throne.gd: Hall; the sheet has one below the other, and two flickers of each side by side). From one light to the next it goes pixel by pixel, in a sieve of four by four; and in the
// dark there is gold wherever somebody carries a lantern, thinning out towards the edge.
const float FLAT = 0.62;                                // the ground lies so flat
const float FLOOR = 92.0;                               // y: above it there is only his throne and the sky
const float SIEVE[16] = {0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0};

uniform int flick = 0;
uniform int was = 0;
uniform int state = 0;
uniform float k = 16.0;                                 // so many of sixteen pixels are in the new light by now
uniform vec3 lights[7];                                 // x, y, and how far it reaches
uniform int n = 0;

varying vec2 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 px = floor(at);
	ivec2 q = ivec2(px + vec2(280.0, 48.0));
	float s = SIEVE[(q.y & 3) * 4 + (q.x & 3)];
	int row = s < k ? state : was;
	if (px.y >= FLOOR) {
		for (int i = 0; i < n; i++) {
			float d = length((px - lights[i].xy) / vec2(1.0, FLAT)) / lights[i].z;
			if (d < 1.0 && (1.0 - d) / 0.3 * 16.0 > s) {
				row = 2;
			}
		}
	}
	COLOR = texelFetch(TEXTURE, q + ivec2(flick * 800, row * 400), 0);
}
