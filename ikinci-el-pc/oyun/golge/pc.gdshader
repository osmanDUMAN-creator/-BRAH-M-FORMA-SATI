shader_type spatial;
render_mode specular_schlick_ggx;
// Bilgisayar kasalari: renk ve isik CUSTOM0'da, puruz ve metal UV2'de
#include "res://golge/ortak.gdshaderinc"
uniform sampler2D tA : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec4 k; varying vec3 dp; varying vec3 dn; varying vec3 yp;
void vertex() { k = CUSTOM0; yp = VERTEX; dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; dn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	float g = gok_gor(dp, dn), y = mix(g, 1., gi_acik * .75), t = gurultu2(yp.xy * 420.) * gurultu2(yp.zy * 380. + 3.); vec3 c = texture(tA, UV).rgb * k.rgb;
	ALBEDO = c * (.93 + .14 * t); ROUGHNESS = clamp(UV2.x * (.88 + .3 * t), .05, 1.); METALLIC = UV2.y; EMISSION = c * k.a + c * sekme * (1. - g) * .4 * (1. - gi_acik); AO = y; AO_LIGHT_AFFECT = 0.;
}
