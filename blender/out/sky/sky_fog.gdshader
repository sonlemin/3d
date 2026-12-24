shader_type fog;
// Fog that has a shape: a bank that lies on the bridge, the pale sea in the gorge, smoke over the town. The same body as in tools/fog.py.
// For a FogVolume of the shape "World"; the lamps and the sky shine into it by themselves. The thin veil that is everywhere is the Environment's own
// density, and nothing here gives light (EMISSION): Godot keeps that in steps of 1/511, too coarse for a night: it comes out green or not at all.
// Weak graphics cards do without this body (sky.json, "fog_plain").

uniform float bank = 0.0;
uniform float bank_foot = -0.5;
uniform float bank_high = 2.2;
uniform float gorge = 0.0;
uniform float gorge_top = -5.0;
uniform float gorge_soft = 3.0;
uniform float gorge_fall = 0.0;        // 0: the gorge's fog has a top; more: it has none, and is 2.7 times as thick with every so many metres downward (gorge: how thick at gorge_top)
uniform float gorge_light = 1.0;       // 1: a pale sea lies in the gorge; 0: it swallows all light, and the abyss is black
uniform float town = 0.0;
uniform float deck = 0.0;              // wisps that drift over the planks, as tall as a man: they hide the dead, and the warden's lantern shines in them
uniform vec4 deck_place = vec4(2.8, 2.6, -31.0, 3.0);      // half as wide, as high, from z to z
uniform vec3 eye;                      // the wisps are never a wall before the eye
uniform float size = 4.5;
uniform float torn = 0.75;
uniform float billows = 0.0;
uniform float billow = 9.0;
uniform vec3 body : source_color = vec3(0.92, 0.94, 1.0);
uniform vec2 wind = vec2(0.25, 0.1);
uniform sampler3D noise : repeat_enable, filter_linear;

void fog() {
	vec3 p = WORLD_POSITION, gone = vec3(wind.x, 0.0, wind.y) * TIME;
	vec3 q = (p - gone - vec3(0.0, TIME * 0.03, 0.0)) / size * vec3(1.0, 1.7, 1.0) / 6.0;
	float rags = smoothstep(0.36, 0.66, texture(noise, q).r) * 1.75;
	float swirl = 1.0 - torn + torn * rags;
	float heap = smoothstep(0.36, 0.64, texture(noise, ((p - gone * 1.6) / billow * vec3(1.0, 2.0, 1.0) + vec3(5.1, 0.5, 1.2)) / 6.0).r);
	float thick = bank * swirl * exp(-max(p.y - bank_foot, 0.0) / bank_high);
	float deep = gorge * smoothstep(gorge_top + gorge_soft * 0.5, gorge_top - gorge_soft * 0.5, p.y - (rags - 0.85) * gorge_soft * 0.9);
	if (gorge_fall > 0.0) {
		deep = gorge * exp(min((gorge_top - p.y) / gorge_fall, 3.0)) * (0.45 + 1.10 * texture(noise, (p - gone) * 0.11 / 6.0).r);
	}
	thick += deep;
	if (deck > 0.0) {
		vec3 d = (p - gone) * vec3(0.42, 0.85, 0.42) / 6.0;
		float wisp = smoothstep(0.40, 0.78, texture(noise, d).r) * smoothstep(1.0, 0.45, abs(p.x) / deck_place.x) * smoothstep(-0.1, 0.35, p.y) * smoothstep(deck_place.y, deck_place.y * 0.6, p.y);
		thick += deck * wisp * smoothstep(deck_place.z - 1.0, deck_place.z + 1.0, p.z) * smoothstep(deck_place.w + 1.0, deck_place.w - 1.0, p.z) * smoothstep(0.5, 2.5, distance(p, eye));
	}
	thick += town * swirl * smoothstep(2.0, 14.0, p.z) * exp(-max(p.y - 2.0, 0.0) / 9.0) * smoothstep(-12.0, 0.0, p.y);
	DENSITY = thick * (1.0 - 0.6 * billows + billows * (0.10 + 1.0 * heap));
	ALBEDO = body * mix(1.0, gorge_light, deep / max(thick, 1e-5));
}
