shader_type spatial;
render_mode specular_schlick_ggx, cull_disabled, depth_draw_always;
#include "res://golge/ortak.gdshaderinc"
uniform sampler2D ekran : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D derinlik : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D tG : filter_linear_mipmap, repeat_enable, hint_normal;
uniform float dalga = 1.; uniform vec3 koyu : source_color = vec3(.012, .085, .1); uniform vec3 acik : source_color = vec3(.07, .3, .28); uniform float berrak = .35;
varying vec3 dp;
float dy(vec2 p) { return (sin(p.x * .19 + TIME * .7) * .5 + sin(p.y * .27 - TIME * .85 + p.x * .11) * .45 + sin((p.x + p.y) * .47 + TIME * 1.3) * .2) * .11 * dalga; }
void vertex() { dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; float k = 1. - smoothstep(60., 220., distance(dp, CAMERA_POSITION_WORLD)); VERTEX.y += dy(dp.xz) * k; dp.y += dy(dp.xz) * k; }
void fragment() {
	float uz = distance(dp, CAMERA_POSITION_WORLD); vec2 p = dp.xz; vec2 n = (texture(tG, p * .021 + TIME * vec2(.006, .004)).rg - .5) * .9 + (texture(tG, p * .087 + TIME * vec2(-.013, .009)).rg - .5) * .8 + (texture(tG, p * .31 + TIME * vec2(.02, -.026)).rg - .5) * .55 * (1. - smoothstep(15., 70., uz));
	vec3 N = normalize(vec3(-n.x * mix(.42, .9, dalga) * .62, 1., -n.y * mix(.42, .9, dalga) * .62)); NORMAL = normalize((VIEW_MATRIX * vec4(N, 0.)).xyz);
	vec2 su = SCREEN_UV + n * .028 / max(1., uz * .12); float d0 = texture(derinlik, su).r; vec4 w = INV_PROJECTION_MATRIX * vec4(su * 2. - 1., d0, 1.); float dr = max(-w.z / w.w + VERTEX.z, 0.);
	if (dr < .01) { su = SCREEN_UV; d0 = texture(derinlik, su).r; w = INV_PROJECTION_MATRIX * vec4(su * 2. - 1., d0, 1.); dr = max(-w.z / w.w + VERTEX.z, 0.); }
	vec3 al = texture(ekran, su).rgb; float so = 1. - exp(-dr * berrak * 1.6); float kp = smoothstep(.35, 0., dr) * smoothstep(.45, .7, gurultu2(p * 3. + TIME * .5) * .6 + gurultu2(p * 9. - TIME * .7) * .4);
	float tepe = smoothstep(.62, .95, gurultu2(p * .35 + TIME * .12) * .55 + gurultu2(p * 1.7 - TIME * .3) * .45) * dalga * .22;
	vec3 c = mix(acik, koyu, clamp(dr * .22, 0., 1.)); ALBEDO = mix(c * so * .9, vec3(.8), max(kp * .7, tepe)); EMISSION = al * (1. - so) * vec3(.65, .85, .85) * (1. - kp); ROUGHNESS = mix(.05, .16, smoothstep(30., 260., uz)) + kp * .5; SPECULAR = .5; METALLIC = 0.;
}
