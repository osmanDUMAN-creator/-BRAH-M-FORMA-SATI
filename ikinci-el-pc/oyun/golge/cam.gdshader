shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled, specular_schlick_ggx, shadows_disabled;
#include "res://golge/ortak.gdshaderinc"
uniform vec4 renk : source_color = vec4(.3, .4, .4, .07);
varying vec3 dp;
void vertex() { dp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz; }
void fragment() { float f = pow(1. - abs(dot(NORMAL, VIEW)), 4.); ALBEDO = renk.rgb * .25; ALPHA = clamp(renk.a + f * .75, 0., 1.); ROUGHNESS = .03; SPECULAR = .9; METALLIC = 0.; }
