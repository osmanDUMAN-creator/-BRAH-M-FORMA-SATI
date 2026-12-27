shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, alpha_to_coverage;
#include "res://golge/ortak.gdshaderinc"
uniform sampler2D tA : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D tN : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 renk : source_color = vec4(1.); uniform float cicek = 0.; uniform float ruzgar = 1.;
varying vec3 dp; varying float gol;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float k = max(VERTEX.y - .8, 0.) * .013 * ruzgar, f = o.x * .7 + o.z * .4; vec3 w = vec3(sin(TIME * 1.1 + f) * .7 + .4, 0., cos(TIME * .83 + f * 1.3) * .6) * k * (1. + .5 * sin(TIME * .31 + f));
	w += vec3(sin(TIME * 4.3 + VERTEX.x * 5. + VERTEX.y * 3. + f), sin(TIME * 3.7 + VERTEX.z * 6. + f), cos(TIME * 4.9 + VERTEX.y * 5.)) * .011 * ruzgar; VERTEX += w; dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; gol = COLOR.r;
}
void fragment() {
	vec4 a = texture(tA, UV); float ln = dot(a.rgb, vec3(.3, .6, .1)); vec3 c = mix(a.rgb, vec3(ln) * 5. * vec3(.75, .28, .52), cicek) * renk.rgb * COLOR.rgb;
	float g = gok_gor(dp, vec3(0., 1., 0.)); ALPHA = a.a; ALPHA_SCISSOR_THRESHOLD = .42; ALPHA_ANTIALIASING_EDGE = .3; ALPHA_TEXTURE_COORDINATE = UV * vec2(1024.);
	NORMAL_MAP = texture(tN, UV).rgb; NORMAL_MAP_DEPTH = .7; if (!FRONT_FACING) NORMAL = NORMAL; ALBEDO = c * 1.25; BACKLIGHT = c * vec3(1.1, 1.25, .5) * 1.1 + c * cicek * vec3(.5, .1, .5); ROUGHNESS = .62; SPECULAR = .28; AO = clamp(gol * 1.05, .2, 1.) * mix(.45, 1., g); AO_LIGHT_AFFECT = .3; EMISSION = c * sekme * (1. - gi_acik) * .07;
}
