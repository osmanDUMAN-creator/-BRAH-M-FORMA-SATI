class_name Gokyuzu extends Node3D
# Gunes, gokyuzu (atmosferik sacilma), sis, ton esleme ve goruntu kalitesi
var env := Environment.new()
var gunes := DirectionalLight3D.new()
var gok := ShaderMaterial.new()
var we := WorldEnvironment.new()
var kalite := 2
var saat := 10.
var yon := Vector3.UP
var gece := 0.
const KALITE := ["Düşük", "Orta", "Yüksek", "Çok yüksek"]

func _ready() -> void:
	gok.shader = preload("res://golge/gok.gdshader"); var n := NoiseTexture2D.new(); n.width = 512; n.height = 512; n.seamless = true; var f := FastNoiseLite.new(); f.frequency = .009; f.fractal_octaves = 5; n.noise = f; gok.set_shader_parameter("tG", n)
	var s := Sky.new(); s.sky_material = gok; s.radiance_size = Sky.RADIANCE_SIZE_128; s.process_mode = Sky.PROCESS_MODE_INCREMENTAL
	env.background_mode = Environment.BG_SKY; env.sky = s; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.0; env.tonemap_white = 6.
	env.glow_enabled = true; env.glow_intensity = .55; env.glow_bloom = .02; env.glow_hdr_threshold = 1.15; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT if false else Environment.GLOW_BLEND_MODE_SCREEN
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_aerial_perspective = .85; env.fog_sky_affect = 0.; env.fog_density = .0006
	env.adjustment_enabled = true; env.adjustment_saturation = 1.12; env.adjustment_contrast = 1.1
	we.environment = env; add_child(we)
	gunes.shadow_enabled = true; gunes.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS; gunes.directional_shadow_blend_splits = true; gunes.light_angular_distance = .53; gunes.directional_shadow_split_1 = .06; gunes.directional_shadow_split_2 = .17; gunes.directional_shadow_split_3 = .42; gunes.shadow_bias = .05; gunes.shadow_normal_bias = 1.6; gunes.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; add_child(gunes)
	kalite_ayarla(kalite); saat_ayarla(saat)

func saat_ayarla(s: float) -> void:   # 41 derece enlem, yaz sonu
	saat = s; var ha := deg_to_rad((s - 13.) * 15.); var dec := deg_to_rad(14.); var lat := deg_to_rad(41.)
	var y := sin(lat) * sin(dec) + cos(lat) * cos(dec) * cos(ha); var dogu := -cos(dec) * sin(ha); var guney := sin(lat) * cos(dec) * cos(ha) - cos(lat) * sin(dec)
	yon = Vector3(dogu, y, guney).normalized(); gece = smoothstep(.13, -.09, yon.y); gok.set_shader_parameter("gunes", yon)
	var a := maxf(yon.y, 0.); var yol := 1. / (a + .15 * pow(maxf(rad_to_deg(asin(a)) + 3.885, .1), -1.253)); var c := Vector3(exp(-.098 * yol * .55), exp(-.21 * yol * .6), exp(-.45 * yol * .62)); var m := maxf(c.x, maxf(c.y, c.z))
	var ay := yon.y < -.02
	if ay: gunes.look_at_from_position(Vector3.ZERO, -Vector3(-.4, .75, .5)); gunes.light_color = Color(.55, .68, 1.); gunes.light_energy = .06 * smoothstep(-.02, -.1, yon.y)
	else: gunes.look_at_from_position(Vector3.ZERO, -Vector3(yon.x, maxf(yon.y, .035), yon.z)); gunes.light_color = Color(c.x / m, c.y / m, c.z / m).linear_to_srgb(); gunes.light_energy = 3.1 * m * smoothstep(-.02, .07, yon.y)
	env.ambient_light_energy = lerpf(1.0, 1.7, gece); gok.set_shader_parameter("guc", lerpf(1., 1., gece)); env.tonemap_exposure = lerpf(1.0, 1.75, gece)
	var gc := gunes.light_color.srgb_to_linear() * gunes.light_energy; RenderingServer.global_shader_parameter_set("gece", gece); RenderingServer.global_shader_parameter_set("sekme", Color(gc.r * .062 + .012, gc.g * .058 + .013, gc.b * .052 + .018).linear_to_srgb())
	env.fog_light_color = Color(.62, .72, .85).lerp(Color(.95, .62, .38), smoothstep(.35, .05, yon.y) * (1. - gece)).lerp(Color(.05, .07, .13), gece); env.fog_light_energy = lerpf(.85, .35, gece); env.fog_sun_scatter = .25
	env.volumetric_fog_albedo = Color(.9, .92, .95); env.volumetric_fog_emission = Color(.02, .025, .035) * (1. - gece)
	for z in M.zeminler: z.set_shader_parameter("gunes", yon if yon.y > .02 else Vector3(0, 1, 0))

func kalite_ayarla(k: int) -> void:
	kalite = k; var vp := get_viewport(); env.ssao_enabled = k >= 1; env.ssao_radius = 1.3; env.ssao_intensity = 2.4; env.ssao_power = 1.6; env.ssao_light_affect = .06; env.ssil_enabled = k >= 3; env.ssil_intensity = .8
	env.ssr_enabled = k >= 3; env.ssr_max_steps = 40; env.volumetric_fog_enabled = k >= 2; env.volumetric_fog_density = .0016; env.volumetric_fog_length = 90.; env.volumetric_fog_anisotropy = .55; env.volumetric_fog_ambient_inject = .15; env.volumetric_fog_sky_affect = 0.
	RenderingServer.global_shader_parameter_set("gi_acik", 0.)
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_MEDIUM if k < 3 else RenderingServer.ENV_SSAO_QUALITY_HIGH, k < 3, .5, 2, 50, 300); RenderingServer.environment_glow_set_use_bicubic_upscale(k >= 2)
	RenderingServer.directional_shadow_atlas_set_size([2048, 3072, 4096, 6144][k], k < 2); gunes.directional_shadow_max_distance = [70., 100., 140., 190.][k]; gunes.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if k == 0 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	RenderingServer.directional_soft_shadow_filter_set_quality([RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM, RenderingServer.SHADOW_QUALITY_SOFT_HIGH][k])
	RenderingServer.global_shader_parameter_set("kabartma", [0., .6, 1., 1.][k]); vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if k >= 1 else Viewport.SCALING_3D_MODE_BILINEAR; vp.scaling_3d_scale = [.62, .67, .77, 1.][k]
	vp.use_taa = false; vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if k == 0 else Viewport.SCREEN_SPACE_AA_DISABLED; vp.mesh_lod_threshold = [3., 1.8, 1.2, 1.][k]
