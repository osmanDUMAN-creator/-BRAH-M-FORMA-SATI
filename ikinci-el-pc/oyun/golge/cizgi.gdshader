shader_type spatial;
render_mode blend_mix, depth_draw_never, shadows_disabled;
// Yol boyasi: asinmis
#include "res://golge/ortak.gdshaderinc"
varying vec3 dp;
void vertex() { dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() { float a = leke(dp.xz * 2.3) * .6 + gurultu2(dp.xz * 19.) * .4, g = gok_gor(dp, vec3(0., 1., 0.)); ALBEDO = COLOR.rgb * mix(.65, 1., leke(dp.xz * .7)); ALPHA = COLOR.a * smoothstep(.2, .42, a) * .9; ROUGHNESS = .7; AO = g; }
