// cue_glow.gdshader: "Cues everywhere": the faint light of a sign that is a thing itself (Godot 4.7, Forward+ and Mobile). As `material_overlay` on what shakes, bows or is
// stepped on. It draws only the thing's own ink: its outline, and the strongest lines of its grain. It lights nothing near it, and nothing else shows.
//   a rail's rope that shakes, planks that bow under a load or rattle at a hook:   `there` 0 to 1, slowly (fx.json, cues_everywhere: comes, goes)
//   a footfall:   `steps[k]` = place on the plank and its age in seconds, `ways[k]` = where it walks (x, z), how strong, how wide; the picture is footfall.png
// Numbers: fx.json, cues_everywhere. Set up by fx.gd.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_back;

const int STEPS = 8;

uniform sampler2D lines : filter_linear, repeat_enable, hint_default_black;    // <name>_lines.exr: R the lines' count, G metres apart, B how strong
uniform sampler2D footfall : filter_linear_mipmap, repeat_disable, hint_default_black;     // R how much, G when, B (only for the weak card's flat card)
uniform sampler2D depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec3 pale = vec3(0.93, 0.95, 1.0);     // the dead's side of the colours: no warm light (linear)
uniform float glow = 0.16;                     // the outline's light, linear
uniform float grain = 0.55;                    // how much of that the strongest lines of the grain have
uniform float wide = 2.0;                      // the outline in pixels of a picture 1080 high
uniform float every = 3.0;                     // one line of the grain in so many is drawn
uniform float step_glow = 0.30;                // a footfall's light, linear: it is small and short, so it is stronger than a thing that glows as a whole
uniform vec2 step_even = vec2(0.10, 0.50);     // how much of it lies between the lines of the grain, near and far
uniform vec2 step_far = vec2(6.0, 14.0);       // from how many metres to how many it goes from the one to the other: far away a step is three pixels high and has no lines
uniform vec2 crease = vec2(0.004, 0.016);      // how sharp an edge must be before it counts
uniform vec4 steps[STEPS];
uniform vec4 ways[STEPS];
uniform vec2 footfall_metres = vec2(1.6, 0.8); // along the plank, along the way
uniform vec3 footfall_times = vec3(0.12, 0.80, 0.16);  // lights up in, fades after, and how much later at its far end

instance uniform float there : hint_range(0.0, 1.0) = 0.0;    // the whole thing glows (rope, bowed planks); at 0 only where the steps are

varying vec3 place;

void vertex() {
	place = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float stepped(vec3 at) {
	float seen = 0.0;
	for (int k = 0; k < STEPS; k++) {
		if (steps[k].w < 0.0 || ways[k].z <= 0.0) {
			continue;
		}
		vec2 to = (at - steps[k].xyz).xz / ways[k].w;
		vec2 way = ways[k].xy;
		vec2 spot = vec2(dot(to, vec2(-way.y, way.x)), dot(to, way)) / footfall_metres + 0.5;
		if (any(lessThan(spot, vec2(0.0))) || any(greaterThan(spot, vec2(1.0))) || abs(at.y - steps[k].y) > 0.25) {
			continue;
		}
		vec2 it = textureLod(footfall, vec2(spot.x, 1.0 - spot.y), 0.0).rg;
		float age = steps[k].w - it.g * footfall_times.z;
		float left = 1.0 - clamp((age - footfall_times.x) / footfall_times.y, 0.0, 1.0);
		seen = max(seen, it.r * smoothstep(0.0, footfall_times.x, age) * left * ways[k].z);
	}
	return seen;
}

void fragment() {
	if (max(there, stepped(place)) < 0.004) {
		discard;
	}
	// the outline: over a flat side the depth buffer climbs evenly from pixel to pixel, whatever its slant; at an edge it does not
	vec2 px = max(wide * VIEWPORT_SIZE.y / 1080.0, 1.0) / VIEWPORT_SIZE;
	float here = FRAGCOORD.z;
	float across = texture(depth, SCREEN_UV + vec2(px.x, 0.0)).r + texture(depth, SCREEN_UV - vec2(px.x, 0.0)).r - 2.0 * here;
	float down = texture(depth, SCREEN_UV + vec2(0.0, px.y)).r + texture(depth, SCREEN_UV - vec2(0.0, px.y)).r - 2.0 * here;
	float edge = smoothstep(crease.x, crease.y, max(abs(across), abs(down)) / max(here, 1e-7));
	// the grain: every so many-th of the ink's own lines, a pixel and a half wide
	vec3 ink = texture(lines, UV).rgb;
	float climb = max(fwidth(ink.r), 1e-5);
	float apart = every * exp2(clamp(ceil(log2(climb * 5.0 / every)), 0.0, 6.0));     // so far away that they would run together, fewer are drawn
	climb /= apart;
	float line = 1.0 - smoothstep(0.35, 1.1, abs(fract(ink.r / apart + 0.5) - 0.5) / climb);
	line *= step(0.02, ink.b) * (1.0 - smoothstep(0.30, 0.60, climb));
	float whole = glow * max(edge, line * grain) * there;
	float even = mix(step_even.x, step_even.y, smoothstep(step_far.x, step_far.y, length(VERTEX)));
	float foot = step_glow * max(max(edge, line), even) * stepped(place);
	ALBEDO = pale * max(whole, foot);
}
