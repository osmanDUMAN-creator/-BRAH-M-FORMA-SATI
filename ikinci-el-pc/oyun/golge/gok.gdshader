shader_type sky;
render_mode use_half_res_pass;
// Atmosferik sacilma: Rayleigh + Mie, tek sacilma; ozon; bulut katmani gunes yonune dogru isiklanir
uniform vec3 gunes = vec3(.3, .5, .3); uniform float bulut = .45; uniform float guc = 1.; uniform sampler2D tG : filter_linear_mipmap, repeat_enable;
const vec3 BR = vec3(5.8e-6, 13.5e-6, 33.1e-6); const float BM = 6e-6; const float YY = 6371e3; const float ATM = 6471e3;
vec2 kure(vec3 o, vec3 d, float r) { float b = dot(o, d), c = dot(o, o) - r * r, h = b * b - c; if (h < 0.) return vec2(1e9, -1e9); h = sqrt(h); return vec2(-b - h, -b + h); }
vec3 gecis(vec3 p, vec3 d) { float t = kure(p, d, ATM).y / 5.; vec2 o = vec2(0.); for (int i = 0; i < 5; i++) { float h = length(p + d * t * (float(i) + .5)) - YY; if (h < 0.) return vec3(0.); o += vec2(exp(-h / 8000.), exp(-h / 1200.)) * t; } return exp(-(BR * o.x + BM * 1.1 * o.y + vec3(.65e-6, 1.88e-6, .085e-6) * o.x)); }
vec3 gok(vec3 d) {
	vec3 o = vec3(0., YY + 60., 0.); d.y = max(d.y, .003); float T = kure(o, d, ATM).y, mu = dot(d, gunes); vec3 R = vec3(0.), Mi = vec3(0.); vec2 op = vec2(0.);
	for (int i = 0; i < 16; i++) { float u0 = float(i) / 16., u1 = u0 + .0625, t = T * (u1 * u1 * u1 - u0 * u0 * u0); vec3 p = o + d * T * pow(u0 + .03125, 3.); float h = length(p) - YY; vec2 q = vec2(exp(-h / 8000.), exp(-h / 1200.)) * t; op += q; vec3 a = exp(-(BR * op.x + BM * 1.1 * op.y)) * gecis(p, gunes); R += a * q.x; Mi += a * q.y; }
	float g = .78, pr = .0597 * (1. + mu * mu), pm = .1194 * ((1. - g * g) * (1. + mu * mu)) / ((2. + g * g) * pow(1. + g * g - 2. * g * mu, 1.5)); return (R * BR * pr + Mi * BM * pm) * 22. + (R + Mi * .4) * vec3(6.5e-6, 10.5e-6, 19e-6) * 1.1;
}
float fb(vec2 p) { return texture(tG, p).r * .52 + texture(tG, p * 2.13 + .31).r * .27 + texture(tG, p * 4.7 + .13).r * .14 + texture(tG, p * 11.3).r * .07; }
void sky() {
	vec3 d = EYEDIR; float gd = smoothstep(-.12, .12, gunes.y);
	if (AT_HALF_RES_PASS) {
		vec4 b = vec4(0.);
		if (d.y > .015 && bulut > 0.) { vec2 p = d.xz / (d.y + .09) * .075 + TIME * vec2(.00035, .0002); float e = 1. - bulut * .55, k = smoothstep(e - .16, e + .14, fb(p)), k2 = smoothstep(e - .16, e + .14, fb(p + gunes.xz / (abs(gunes.y) + .25) * .009)); float mu = max(dot(d, gunes), 0.); vec3 gi = gecis(vec3(0., YY + 2500., 0.), normalize(gunes + vec3(0., .02, 0.))) * 1.25; vec3 c = gi * (mix(1., .28, k2) + pow(mu, 12.) * (1. - k * .7) * 1.6) + gok(vec3(0., 1., 0.)) * .75 + vec3(.012, .016, .026); b = vec4(c * k, k) * smoothstep(.015, .14, d.y); }
		COLOR = b.rgb; ALPHA = b.a;
	} else {
		vec3 c = gok(d); float mu = dot(d, gunes); if (!AT_CUBEMAP_PASS) c += gecis(vec3(0., YY + 60., 0.), gunes) * smoothstep(.99985, .99996, mu) * 60. * step(0., d.y);
		c += vec3(.0035, .0055, .011) * (1.2 - d.y); if (gunes.y < .05 && d.y > 0.) { vec3 q = floor(d * 260.); float s = fract(sin(dot(q, vec3(12.99, 78.23, 45.16))) * 43758.5); c += step(.9985, s) * vec3(.5, .55, .65) * smoothstep(.05, -.12, gunes.y) * d.y; }
		if (d.y < 0.) c = mix(c, c * vec3(.35, .38, .4), smoothstep(0., -.25, d.y)); vec4 b = AT_CUBEMAP_PASS ? vec4(0.) : HALF_RES_COLOR; c = c * (1. - b.a) + b.rgb; COLOR = c * guc;
	}
}
