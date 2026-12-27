shader_type spatial;
render_mode specular_schlick_ggx;
#include "res://golge/ortak.gdshaderinc"
uniform float cam = 0.; uniform float toz = .35;
varying vec3 dp; varying vec3 dn; varying float yk;
void vertex() { dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; dn = normalize(MODEL_NORMAL_MATRIX * NORMAL); yk = VERTEX.y; }
void fragment() {
	float g = gok_gor(dp, dn), y = mix(g, 1., gi_acik * .75); vec3 c = COLOR.rgb;
	if (cam > .5) { ALBEDO = vec3(.01, .013, .015); ROUGHNESS = .04; SPECULAR = .9; METALLIC = 0.; AO = mix(.3, 1., y); }
	else {
		float kr = toz * smoothstep(.75, .3, yk) * (.4 + .6 * leke(UV * 5.)) + toz * .12 * leke(UV * 9.); float pul = gurultu2(UV * 900.);
		ALBEDO = mix(c * (.88 + .24 * pul), vec3(.2, .17, .13), kr); METALLIC = .28 * (1. - kr); ROUGHNESS = mix(.34, .85, kr); CLEARCOAT = 1. - kr; CLEARCOAT_ROUGHNESS = .035 + kr * .4; AO = y; EMISSION = ALBEDO * sekme * (1. - g) * .5 * (1. - gi_acik);
	}
	AO_LIGHT_AFFECT = 0.;
}
