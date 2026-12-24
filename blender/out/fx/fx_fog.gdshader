// fx_fog.gdshader: the strong card's real fog (Godot 4.7, Forward+, volumetric fog on): for a FogVolume over the gorge. Set up by fx.gd.
shader_type fog;

uniform sampler3D noise : repeat_enable, filter_linear_mipmap, hint_default_white;
uniform float density = 0.08;
uniform vec3 colour = vec3(0.32, 0.34, 0.38);
uniform vec3 mist = vec3(0.0215, 0.0222, 0.0240);  // what the night itself gives back in it, linear; without it the fog only swallows light and the gorge turns black
uniform vec3 tile = vec3(7.0, 5.0, 7.0);        // metres that one piece fills: flat, for fog lies in layers
uniform vec3 drift = vec3(0.22, 0.0, 0.07);     // metres a second
uniform vec2 torn = vec2(0.42, 0.78);           // below x of the noise there is no fog, above y it is whole
uniform float top = -0.6;                       // where it begins to thin out, in the world's height
uniform float over = 1.6;                       // and over how many metres it is gone
uniform float rim = 1.5;                        // metres inside the volume's sides over which it thins out
uniform float clock = 0.0;                      // seconds; from the game, so that a pause holds it

void fog() {
	vec3 at = WORLD_POSITION - drift * clock;
	float big = texture(noise, at / tile).r;
	float small = texture(noise, (at - drift * clock * 0.7) / (tile * 0.43) + vec3(0.31, 0.17, 0.53)).r;
	float level = 1.0 - smoothstep(top, top + over + 0.6 * big, WORLD_POSITION.y);
	vec3 inside = (0.5 - abs(UVW - 0.5)) * SIZE;
	float side = smoothstep(0.0, rim, min(inside.x, inside.z)) * smoothstep(0.0, rim * 0.5, inside.y);
	DENSITY = density * smoothstep(torn.x, torn.y, big * 0.72 + small * 0.28) * level * side;
	ALBEDO = colour;
	EMISSION = mist * DENSITY;                  // by how much fog is there, so that thick fog grows no brighter than the mist
}
