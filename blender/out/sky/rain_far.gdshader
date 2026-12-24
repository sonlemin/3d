shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, shadows_disabled, specular_disabled, fog_disabled;
// Rain farther off: three rings of falling strokes round the eye, out of rain.png. Three draws for as many drops as one likes. sky.gd sets it.

uniform sampler2D picture : repeat_enable, filter_linear_mipmap_anisotropic;
uniform int depth = 0;                 // 0, 1, 2: the picture's red, green, blue
uniform vec2 tile = vec2(0.8, 1.6);    // metres of one picture
uniform float around = 18.85;          // metres round the ring
uniform float speed = 8.5;
uniform float lean = 0.0;              // how the wind lays it, in metres for one metre of fall, along the ring
uniform vec2 wind = vec2(1.1, 0.35);
uniform float cut = 0.5;               // 0 all strokes, 0.9 only the strongest few
uniform float much = 0.3;
uniform float gain = 0.11;
uniform float air = 0.01;
uniform vec3 even = vec3(0.03);

vec3 shows(vec3 light) {
	return light * smoothstep(0.004, 0.20, max(light.r, max(light.g, light.b)));
}

void fragment() {
	float columns = max(1.0, round(around / tile.x));
	vec3 out_way = normalize(vec3(sin(UV.x * TAU), 0.0, -cos(UV.x * TAU)));
	float aslant = dot(vec2(-out_way.z, out_way.x), wind) / speed;
	float high = UV2.y;                // metres over the ring's foot
	vec2 at = vec2(UV.x * columns + high * aslant / tile.x, 0.0);
	float column = floor(at.x);
	float chance = fract(sin(mod(column, columns) * 91.7 + float(depth) * 17.0) * 4375.85);
	at.y = -high / tile.y - TIME * speed * (0.92 + 0.16 * chance) / tile.y + chance * 7.0;
	vec2 dx = dFdx(vec2(UV.x * columns, -high / tile.y)), dy = dFdy(vec2(UV.x * columns, -high / tile.y));
	float seen = dot(textureGrad(picture, at, dx, dy).rgb, vec3(equal(ivec3(depth), ivec3(0, 1, 2))));
	ALBEDO = vec3(1.0);
	EMISSION = shows(even);
	ALPHA = smoothstep(cut, 1.0, seen) * much * exp(-length(VERTEX) * air) * smoothstep(0.0, 0.12, UV.y) * smoothstep(1.0, 0.88, UV.y);
}

void light() {
	DIFFUSE_LIGHT += shows(LIGHT_COLOR / PI * ATTENUATION * gain * (LIGHT_IS_DIRECTIONAL ? 0.45 : 1.0));
}
