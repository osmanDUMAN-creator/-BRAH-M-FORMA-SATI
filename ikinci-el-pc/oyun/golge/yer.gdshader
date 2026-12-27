shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Zemin: yukseklik haritasiyla gercek derinlik (paralaks kabartma + kendi golgesi), leke, su birikintisi
#include "res://golge/ortak.gdshaderinc"
uniform sampler2D tA : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tN : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tO : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tH : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 renk : source_color = vec4(1.);
uniform float olcek = 2.; uniform float derin = .03; uniform float normal_g = 1.; uniform float puruz = 1.;
uniform vec3 gunes = vec3(0., 1., 0.); uniform float asfalt = 0.; uniform float soluk = 0.;
global uniform float kabartma;
varying vec3 dp; varying vec3 dn;
void vertex() { dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; dn = normalize(NORMAL); }
void fragment() {
	vec2 u = dp.xz / olcek; vec3 g = CAMERA_POSITION_WORLD - dp; float uz = length(g); g /= uz; vec2 dx = dFdx(u), dy = dFdy(u);
	float k = kabartma * (1. - smoothstep(9., 22., uz)), h = 1., cukur = 0.;
	if (k > .01) {
		float n = mix(26., 9., clamp(g.y, 0., 1.)), adim = 1. / n; vec2 d = g.xz / max(g.y, .18) * derin * k / olcek * adim; float y = 1.; vec2 q = u + d * n * .35; float t = textureGrad(tH, q, dx, dy).r, e = t, ye = y;
		for (int i = 0; i < 26; i++) { if (t >= y) break; ye = y; e = t; y -= adim; q -= d; t = textureGrad(tH, q, dx, dy).r; }
		float a = t - y, b = ye - e; q += d * a / max(a + b, 1e-4); u = q; h = textureGrad(tH, u, dx, dy).r;
		vec2 l = gunes.xz / max(gunes.y, .25) * derin * k / olcek * .25; for (int i = 1; i < 5; i++) cukur = max(cukur, (textureGrad(tH, u + l * float(i), dx, dy).r - h - float(i) * .12) * 1.6);
	} else h = texture(tH, u).r;
	vec3 c = textureGrad(tA, u, dx, dy).rgb, o = textureGrad(tO, u, dx, dy).rgb, n3 = textureGrad(tN, u, dx, dy).rgb;
	float l1 = leke(dp.xz * .11), l2 = leke(dp.xz * .43 + 7.); c *= renk.rgb * COLOR.rgb * mix(.74, 1.2, l1 * .6 + l2 * .4);
	if (asfalt > 0.) { float iz = leke(vec2(dp.x * .9 + dp.z * .03, dp.z * .9)); c *= mix(.82, 1.08, iz); float ya = smoothstep(.7, .78, leke(dp.xz * .19 + 31.)); c = mix(c, vec3(.035, .036, .04), ya * .55); }
	float su = islak * smoothstep(.52, .68, l1 + (1. - h) * .12) * smoothstep(.96, .995, dn.y);
	float gr = gok_gor(dp, dn), yy = mix(gr, 1., gi_acik * .75); c *= mix(1., .55, islak);
	c = mix(c, vec3(dot(c, vec3(.3, .55, .15))) * vec3(1.12, 1., .86), soluk); ALBEDO = mix(c, c * .55, su); NORMAL_MAP = mix(n3, vec3(.5, .5, 1.), su); NORMAL_MAP_DEPTH = normal_g; ROUGHNESS = mix(clamp(o.g * puruz, .05, 1.) * mix(1., .6, islak), .04, su); METALLIC = 0.;
	AO = o.r * yy * mix(1., smoothstep(-.1, .75, h), .45 * step(.01, k)); AO_LIGHT_AFFECT = clamp(.15 + cukur, 0., .85); SPECULAR = .5 * mix(.3, 1., yy);
	EMISSION = c * sekme * (1. - gr) * (.5 + .5 * gr) * o.r * (1. - gi_acik);
}
