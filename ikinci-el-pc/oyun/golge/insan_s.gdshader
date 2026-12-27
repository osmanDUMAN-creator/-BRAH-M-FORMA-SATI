shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#include "res://golge/ortak.gdshaderinc"
uniform sampler2D tA : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D tN : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D tO : hint_default_white, filter_linear_mipmap, repeat_disable;
instance uniform vec3 ust = vec3(1.); instance uniform vec3 alt_ = vec3(1.); instance uniform vec3 sac = vec3(1.);
uniform float saydam = 0.;
varying vec4 bol; varying vec3 dp;
void vertex() { bol = COLOR; dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() {
	vec4 a = texture(tA, UV); vec3 c = a.rgb; c *= mix(vec3(1.), ust, bol.r) * mix(vec3(1.), alt_, bol.g) * mix(vec3(1.), sac, bol.b); float ten = bol.a, g = gok_gor(dp, vec3(0., 1., 0.)), y = mix(g, 1., gi_acik * .75);
	ALBEDO = c; NORMAL_MAP = texture(tN, UV).rgb; NORMAL_MAP_DEPTH = 1.; ROUGHNESS = texture(tO, UV).r; SPECULAR = mix(.3, .42, ten); AO = y; AO_LIGHT_AFFECT = 0.;
	SSS_STRENGTH = ten * .28; BACKLIGHT = c * ten * vec3(.32, .08, .05); RIM = mix(.22, .1, ten); RIM_TINT = .6; EMISSION = c * sekme * (1. - g) * .45 * (1. - gi_acik) + c * sekme * .05;
#ifndef SAC
	ALPHA = a.a; ALPHA_SCISSOR_THRESHOLD = .4;
#endif
}
