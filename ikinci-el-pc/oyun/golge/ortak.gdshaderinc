// Ortak: gok gorunurlugu haritasi (onceden hesaplanmis ortam golgesi) ve dunya lekesi
global uniform sampler3D gorus : filter_linear, repeat_disable;
global uniform vec4 gorus_yer;      // x0, z0, en, boy
global uniform float gi_acik;
global uniform vec3 sekme : source_color;
global uniform float gece;
global uniform float islak;
float gok_gor(vec3 p, vec3 n) {
	p += n * 1.1; vec3 q = vec3((p.x - gorus_yer.x) / gorus_yer.z, (p.z - gorus_yer.y) / gorus_yer.w, sqrt(clamp((p.y + 2.) / 40., 0., 1.)));
	return texture(gorus, q).r;
}
float gurultu2(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); vec4 h = fract(sin(vec4(dot(i, vec2(127.1, 311.7)), dot(i + vec2(1, 0), vec2(127.1, 311.7)), dot(i + vec2(0, 1), vec2(127.1, 311.7)), dot(i + 1., vec2(127.1, 311.7)))) * 43758.5453); return mix(mix(h.x, h.y, f.x), mix(h.z, h.w, f.x), f.y); }
float leke(vec2 p) { return gurultu2(p) * .55 + gurultu2(p * 2.7 + 5.) * .3 + gurultu2(p * 7.1 + 9.) * .15; }
