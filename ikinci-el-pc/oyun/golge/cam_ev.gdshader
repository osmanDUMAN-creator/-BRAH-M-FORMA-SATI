shader_type spatial;
render_mode specular_schlick_ggx;
// Ev cami: arkasinda perde ya da oda (ic mekan izdusumu), aksam bazi evlerde isik
#include "res://golge/ortak.gdshaderinc"
uniform float hucre = 0.;      // >0: buyuk cam cephe, bu kadar metrede bir oda
varying vec3 dp; varying vec3 dn; varying flat vec3 yer;
float hs(vec3 p) { return fract(sin(dot(floor(p * 7.), vec3(12.99, 78.2, 37.7))) * 43758.5); }
void vertex() { dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; dn = normalize(MODEL_NORMAL_MATRIX * NORMAL); yer = MODEL_MATRIX[3].xyz; }
void fragment() {
	vec3 t = normalize(cross(vec3(0., 1., 0.), dn)), v = normalize(dp - CAMERA_POSITION_WORLD); float x = dot(dp, t); vec2 b = hucre > 0. ? vec2(fract(x / hucre), fract(dp.y / 3.3)) : vec2(UV.x, 1. - UV.y);
	vec3 id = hucre > 0. ? vec3(floor(x / hucre), floor(dp.y / 3.3), floor(dot(dp, dn))) : yer; float r = hs(id + .13), r2 = hs(id * 1.7 + 3.1), r3 = hs(id * 2.3 + 9.7);
	// oda: kutu izdusumu
	vec3 d = vec3(dot(v, t), v.y, -dot(v, dn)), p = vec3(b, 0.); d.xy /= hucre > 0. ? vec2(hucre, 3.3) : vec2(1.7, 1.7); d.z /= 3.; vec3 k = max((step(0., d) - p) / (d + sign(d) * 1e-5), 0.); float m = min(k.x, min(k.y, k.z)); vec3 q = p + d * m;
	vec3 duv = mix(vec3(.62, .55, .44), mix(vec3(.4, .5, .52), vec3(.6, .42, .36), r3), r2 * .7), oda = duv * (m == k.y ? (d.y > 0. ? 1.15 : .45) : 1.) * mix(1., .55, q.z);
	if (m == k.z && q.y < .45 && abs(q.x - r) < .28) oda *= .35; if (m == k.z && abs(q.x - r2) < .13 && abs(q.y - .66) < .12) oda = mix(vec3(.5, .2, .1), vec3(.1, .3, .4), r3);
	// perde
	float ac = r2 < .3 ? .5 : mix(.06, .34, r3), pr = step(min(b.x, 1. - b.x), ac), kv = .72 + .28 * sin(b.x * 90. + r * 40.); vec3 pc = mix(vec3(.86, .84, .78), mix(vec3(.72, .5, .36), vec3(.48, .56, .6), r), step(.55, r3)); float tul = hucre > 0. ? 0. : step(.35, r) * .5;
	if (hucre > 0.) { pr = step(1. - r3 * .8, b.y); kv = .8 + .2 * step(.25, fract(b.y * 26.)); pc = vec3(.75); }
	vec3 ic = mix(oda, pc * .8, tul); ic = mix(ic, pc * kv, pr);
	float gr = gok_gor(dp, dn), ya = step(hucre > 0. ? .42 : .5, r2 * .6 + r * .4) * smoothstep(.12 + r * .35, .3 + r * .45, gece); vec3 ik = mix(vec3(1., .66, .34), hucre > 0. ? vec3(.95, .97, 1.) : vec3(1., .82, .6), r3); if (r3 > .9 && hucre == 0.) ik = vec3(.4, .6, 1.) * .7;
	ALBEDO = vec3(.012, .016, .018) + ic * .1 * (1. - pr) * gr + pc * .28 * pr * kv; ROUGHNESS = .045 + .03 * leke(dp.xz * 3.); METALLIC = 0.; SPECULAR = .95; AO = mix(.35, 1., gr); AO_LIGHT_AFFECT = 0.;
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4((gurultu2(dp.xz * .9 + dp.y) - .5) * .02, (gurultu2(dp.zx * 1.3 + dp.y * .8) - .5) * .02, 0., 0.)).xyz);
	EMISSION = ic * ik * ya * mix(1.6, 1., pr) * 1.5 + ic * sekme * .06 * (1. - ya);
}
