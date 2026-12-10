shader_type canvas_item;
// Snow settling in stages (snow-ice-trails): each ground pixel holds the stage its snow arrives in (R: 1-4,
// 0 never); at or below the current stage it shows the snowy ground, otherwise the bare ground. Each stage
// switches on in one frame: no fades.
uniform sampler2D bare : filter_nearest;
uniform sampler2D stages : filter_nearest;
uniform float stage = 0.0;

void fragment() {
	int s = int(round(texture(stages, UV).r * 255.0));
	if (s == 0 || float(s) > stage) COLOR = texture(bare, UV);
}
