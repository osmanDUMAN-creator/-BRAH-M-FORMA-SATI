shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
// Uzak binalar: pencereler dokusuz, izgaradan; aksam isiklari yanar
#include "res://golge/ortak.gdshaderinc"
uniform float pencere = 1.;
varying vec3 dp; varying vec3 dn;
void vertex() { dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; dn = NORMAL; }
void fragment() {
	vec3 c = COLOR.rgb; vec3 e = vec3(0.);
	if (pencere > .5) { vec2 u = vec2(dot(dp, vec3(dn.z, 0., -dn.x)) / 2.6, dp.y / 3.1), f = fract(u), k = fwidth(u); float a = (smoothstep(.22 - k.x, .22 + k.x, f.x) - smoothstep(.72 - k.x, .72 + k.x, f.x)) * (smoothstep(.25 - k.y, .25 + k.y, f.y) - smoothstep(.75 - k.y, .75 + k.y, f.y)); a = mix(a, .25, smoothstep(.35, .9, max(k.x, k.y))); float r = fract(sin(dot(floor(u) + floor(dp.z * .1), vec2(12.99, 78.23))) * 43758.5); c = mix(c * mix(.85, 1.05, leke(dp.xy * .1)), vec3(.05, .065, .08), a); e = mix(vec3(1., .6, .28), vec3(1., .85, .6), fract(r * 9.)) * a * mix(step(.55, r), .45, smoothstep(.35, .9, max(k.x, k.y))) * smoothstep(.15 + r * .3, .35 + r * .4, gece) * 1.6; }
	else c *= mix(.7, 1.15, leke(dp.xz * .07));
	ALBEDO = c; ROUGHNESS = .9; EMISSION = e;
}
