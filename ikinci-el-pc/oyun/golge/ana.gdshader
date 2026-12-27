shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://golge/ortak.gdshaderinc"
uniform sampler2D tA : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D tN : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tO : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;   // R ortam golgesi, G puruz, B metal
uniform vec4 renk : source_color = vec4(1.);
uniform float olcek = 0.;      // 0: uv oldugu gibi; >0: uv metre, doku bu kadar metrede bir tekrar eder
uniform float normal_g = 1.;
uniform float puruz = 1.;
uniform float metal = 1.;
uniform float kir = 0.;        // dis cephe kiri: asagida ve yagmur izinde koyulasir
uniform float isik = 0.;       // kendi isigi (doku rengiyle)
uniform float pencere = 0.;     // 1: puruzsuz bolgeler camdir
uniform float parlak = 6.5;
uniform float duz_renk = 0.;   // 1: dokunun rengi yerine parlakligi kullanilir, vertex rengi boyar
varying vec3 dp; varying vec3 dn;
void vertex() { dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; dn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec2 u = olcek > 0. ? UV / olcek : UV; vec4 a = texture(tA, u); vec3 o = texture(tO, u).rgb; vec3 c = a.rgb;
	if (duz_renk > 0.) { float l = dot(c, vec3(.3, .59, .11)); c = mix(c, vec3(clamp(l * parlak, 0., 1.)), duz_renk); }
	c *= renk.rgb * COLOR.rgb; float pr = clamp(o.g * puruz, .04, 1.);
	if (kir > 0.) { vec2 w = vec2(dp.x + dp.z, dp.y); float b = leke(vec2(w.x * .45, w.y * .12)) , d = leke(w * .23 + 3.); c *= mix(1., mix(.62, 1.12, smoothstep(.25, .75, b * .6 + d * .4)), kir); pr = clamp(pr + (d - .5) * .15 * kir, .05, 1.); }
	float g = gok_gor(dp, dn), y = mix(g, 1., gi_acik * .75);
	ALBEDO = c; NORMAL_MAP = texture(tN, u).rgb; NORMAL_MAP_DEPTH = normal_g; ROUGHNESS = mix(pr, pr * .55, islak * max(dn.y, 0.) * .8); METALLIC = o.b * metal;
	AO = o.r * y; AO_LIGHT_AFFECT = .12; SPECULAR = .5 * mix(.35, 1., y);
	float cm = pencere > 1.5 ? 1. : pencere * smoothstep(.3, .16, o.g);
	if (cm > 0.) { vec3 id = floor(dp * vec3(.33, .33, .33) + dn * .3); float r = fract(sin(dot(id, vec3(12.99, 78.2, 37.7))) * 43758.5), r2 = fract(r * 57.3); ALBEDO = mix(c, vec3(.015, .02, .022) + vec3(.16, .15, .13) * step(.55, r2), cm); ROUGHNESS = mix(ROUGHNESS, .05, cm); SPECULAR = mix(SPECULAR, .9, cm); NORMAL_MAP_DEPTH = normal_g * (1. - cm); o.b *= 1. - cm; c = ALBEDO; METALLIC *= 1. - cm; EMISSION += mix(vec3(1., .62, .3), vec3(1., .85, .65), r2) * step(.5, r) * smoothstep(.12 + r2 * .35, .3 + r2 * .45, gece) * cm * .9; }
	EMISSION += c * (1. - o.b * metal) * sekme * (1. - g) * (.55 + .45 * g) * o.r * (1. - gi_acik) + a.rgb * COLOR.rgb * isik;
}
