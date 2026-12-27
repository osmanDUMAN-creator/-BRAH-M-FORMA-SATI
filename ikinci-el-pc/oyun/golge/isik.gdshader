shader_type spatial;
render_mode cull_disabled;
// Isikli yuzeyler: gunduz_g gunduz, gece_g aksam parlakligi
#include "res://golge/ortak.gdshaderinc"
uniform sampler2D tA : source_color, filter_linear_mipmap_anisotropic, hint_default_white;
uniform float gunduz_g = 1.; uniform float gece_g = 1.; uniform float puruz = .35;
void fragment() { vec3 c = texture(tA, UV).rgb * COLOR.rgb; ALBEDO = c * .55; ROUGHNESS = puruz; EMISSION = c * mix(gunduz_g, gece_g, smoothstep(.15, .6, gece)); }
