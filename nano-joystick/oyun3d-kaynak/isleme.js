// Goruntu isleme: HDR sahne -> ekran uzayi ortam golgesi (AO) -> bloom + isik huzmeleri -> ACES
import * as THREE from 'three';
const tam = 'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }';
const S = (f, un, d) => new THREE.ShaderMaterial({uniforms: un, vertexShader: tam, fragmentShader: 'varying vec2 u;\n' + f, depthTest: false, depthWrite: false, toneMapped: !!d});
const DER = 'uniform sampler2D der; uniform mat4 pT; vec3 poz(vec2 q){ float z=texture2D(der,q).r; vec4 p=pT*vec4(vec3(q,z)*2.-1.,1.); return p.xyz/p.w; }';
export class Isleme {
  constructor(c) {
    this.c = c; this.k = new THREE.Camera(); this.s = new THREE.Scene(); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.s.add(this.q);
    const v = x => ({value: x});
    this.ao = S(`${DER} uniform vec2 px; uniform float olc;
      void main(){ if(texture2D(der,u).r>=1.){ gl_FragColor=vec4(1.); return; } vec3 p=poz(u);
        if(-p.z>70.){ gl_FragColor=vec4(1.,0.,0.,1.); return; }
        vec3 a=poz(u+vec2(px.x,0.))-p,b=p-poz(u-vec2(px.x,0.)),e=poz(u+vec2(0.,px.y))-p,f=p-poz(u-vec2(0.,px.y)); vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(e.z)<abs(f.z)?e:f)), v=normalize(-p);
        float g=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))), R=1.1, ek=min(R*olc/-p.z,.18), top=0.;
        for(int i=0;i<3;i++){ float fi=(float(i)+g)*1.0471976; vec2 d=vec2(cos(fi),sin(fi)); vec2 hz=vec2(-1.);
          vec3 dv=vec3(d,0.), od=dv-dot(dv,v)*v, ax=cross(dv,v), pn=n-ax*dot(n,ax)/dot(ax,ax); float nl=length(pn), sg=sign(dot(od,pn)), cn=clamp(dot(pn,v)/max(nl,1e-4),-1.,1.), nn=sg*acos(cn);
          for(int s=0;s<2;s++) for(int j=0;j<4;j++){ float t=(float(j)+fract(g*7.+float(i)*.37)+.1)/4.; t*=t; vec2 o=d*(s==0?-1.:1.)*(ek*t*vec2(1.,px.y/px.x)+px); vec3 q=poz(u+o)-p; float L=length(q), w=clamp(1.-(L-R*.35)/(R*.9),0.,1.), h=mix(-1.,dot(q/L,v),w); if(s==0) hz.x=max(hz.x,h); else hz.y=max(hz.y,h); }
          float h0=-acos(hz.x),h1=acos(hz.y); h0=nn+max(h0-nn,-1.5708); h1=nn+min(h1-nn,1.5708); top+=nl*.25*((cn+2.*h0*sin(nn)-cos(2.*h0-nn))+(cn+2.*h1*sin(nn)-cos(2.*h1-nn))); }
        gl_FragColor=vec4(mix(clamp(top/3.,0.,1.),1.,smoothstep(45.,70.,-p.z)),-p.z/100.,0.,1.); }`, {der: v(null), pT: v(new THREE.Matrix4()), px: v(new THREE.Vector2()), olc: v(1)});
    this.bul = S(`uniform sampler2D t; uniform vec2 px; void main(){ vec2 m=texture2D(t,u).rg; float s=0.,w=0.; for(int x=-2;x<=2;x++) for(int y=-2;y<=2;y++){ vec2 q=texture2D(t,u+vec2(x,y)*px).rg; float k=exp(-abs(q.g-m.g)*120./(.02+m.g*3.)); s+=q.r*k; w+=k; } gl_FragColor=vec4(s/w,m.g,0.,1.); }`, {t: v(null), px: v(new THREE.Vector2())});
    this.par = S(`uniform sampler2D t,der; uniform vec2 px; uniform float es; void main(){ vec3 c=vec3(0.); float w=0.; for(int i=0;i<4;i++){ vec3 q=texture2D(t,u+(vec2(i&1,i>>1)*2.-1.)*px).rgb; q=min(q,vec3(60.)); float k=1./(1.+max(q.r,max(q.g,q.b))*es); c+=q*k; w+=k; } c/=w; float l=max(c.r,max(c.g,c.b))*es; gl_FragColor=vec4(c*smoothstep(.7,1.6,l),step(.99999,texture2D(der,u).r)*min(1.,l)); }`, {t: v(null), der: v(null), px: v(new THREE.Vector2()), es: v(1)});
    this.asa = S('uniform sampler2D t; uniform vec2 px; void main(){ vec4 c=texture2D(t,u)*4.; c+=texture2D(t,u+px)+texture2D(t,u-px)+texture2D(t,u+vec2(px.x,-px.y))+texture2D(t,u-vec2(px.x,-px.y)); gl_FragColor=c/8.; }', {t: v(null), px: v(new THREE.Vector2())});
    this.yuk = S('uniform sampler2D t,b; uniform vec2 px; void main(){ vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec2 o=(vec2(i&1,i>>1)*2.-1.)*px; c+=texture2D(t,u+o).rgb*2.; } c+=texture2D(t,u+vec2(px.x*2.,0.)).rgb+texture2D(t,u-vec2(px.x*2.,0.)).rgb+texture2D(t,u+vec2(0.,px.y*2.)).rgb+texture2D(t,u-vec2(0.,px.y*2.)).rgb; gl_FragColor=vec4(texture2D(b,u).rgb+c/12.*.85,1.); }', {t: v(null), b: v(null), px: v(new THREE.Vector2())});
    this.huz = S('uniform sampler2D t; uniform vec2 g; uniform float en; void main(){ vec2 d=(g-u)/28.; float s=0.,w=1.,j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584)))); for(int i=0;i<28;i++){ vec2 q=u+d*(float(i)+j); s+=(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.)?texture2D(t,q).a*w:0.; w*=.955; } float r=length((g-u)*vec2(en,1.)); gl_FragColor=vec4(vec3(s/16.*exp(-r*2.6)),1.); }', {t: v(null), g: v(new THREE.Vector2()), en: v(1)});
    this.son = S(`uniform sampler2D t,ao,bl,hu; uniform float aoG,blG; uniform vec3 huR; uniform vec2 px; void main(){ vec3 c=texture2D(t,u).rgb; float a=mix(1.,texture2D(ao,u).r,aoG); float l=dot(c,vec3(.3,.6,.1)); c*=mix(vec3(a),vec3(1.),smoothstep(4.,14.,l)); c+=texture2D(bl,u).rgb*blG+texture2D(hu,u).r*huR;
      vec2 k=u-.5; c*=1.-dot(k,k)*.55; gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      gl_FragColor.rgb=mix(vec3(dot(gl_FragColor.rgb,vec3(.3,.59,.11))),gl_FragColor.rgb,1.12);
      #include <colorspace_fragment>
      gl_FragColor.rgb+=(fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5)/255.; }`, {t: v(null), ao: v(null), bl: v(null), hu: v(null), aoG: v(1), blG: v(.1), huR: v(new THREE.Color()), px: v(new THREE.Vector2())}, 1);
    this.beyaz = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); this.beyaz.needsUpdate = true; this.siyah = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.siyah.needsUpdate = true; this.g = new THREE.Vector3();
  }
  boyut(w, h, q) {
    this.rt?.forEach(r => r.dispose()); this.Q = q; const H = THREE.HalfFloatType, y = (b, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, w / b | 0), Math.max(1, h / b | 0), {type: H, depthBuffer: false, ...o});
    this.ana = y(1, {depthBuffer: true, samples: q.msaa, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType)});
    this.a1 = y(q.ao || 2); this.a2 = y(q.ao || 2); this.b = [4, 8, 16, 32].map(b => y(b)); this.y = [4, 8, 16].map(b => y(b)); this.h1 = y(4); this.rt = [this.ana, this.a1, this.a2, this.h1, ...this.b, ...this.y];
  }
  gec(m, hedef) { this.q.material = m; this.c.setRenderTarget(hedef); this.c.render(this.s, this.k); }
  ciz(sahne, kam, gunes, renk) {
    const {c, Q} = this, px = (u, r) => u.px.value.set(1 / r.width, 1 / r.height);
    c.setRenderTarget(this.ana); c.render(sahne, kam); this.say = {...c.info.render};
    const f = this.son.uniforms; f.t.value = this.ana.texture; f.ao.value = this.beyaz;
    if (Q.ao) { const a = this.ao.uniforms; a.der.value = this.ana.depthTexture; a.pT.value = kam.projectionMatrixInverse; a.olc.value = kam.projectionMatrix.elements[0] * .5; px(a, this.a1); this.gec(this.ao, this.a1); this.bul.uniforms.t.value = this.a1.texture; px(this.bul.uniforms, this.a1); this.gec(this.bul, this.a2); f.ao.value = this.a2.texture; }
    const p = this.par.uniforms; p.t.value = this.ana.texture; p.der.value = this.ana.depthTexture; p.es.value = c.toneMappingExposure; px(p, this.ana); this.gec(this.par, this.b[0]);
    for (let i = 1; i < 4; i++) { this.asa.uniforms.t.value = this.b[i - 1].texture; px(this.asa.uniforms, this.b[i - 1]); this.gec(this.asa, this.b[i]); }
    for (let i = 2, t = this.b[3]; i >= 0; i--) { const u = this.yuk.uniforms; u.t.value = t.texture; u.b.value = this.b[i].texture; px(u, t); this.gec(this.yuk, this.y[i]); t = this.y[i]; }
    f.bl.value = this.y[0].texture; this.g.copy(gunes).multiplyScalar(500).add(kam.position).project(kam); const on = this.g.z < 1 && Math.abs(this.g.x) < 1.6 && Math.abs(this.g.y) < 1.8; f.hu.value = this.siyah;
    if (on && Q.huzme) { const u = this.huz.uniforms; u.t.value = this.b[0].texture; u.g.value.set(this.g.x * .5 + .5, this.g.y * .5 + .5); u.en.value = kam.aspect; this.gec(this.huz, this.h1); f.hu.value = this.h1.texture; f.huR.value.copy(renk).multiplyScalar(1 - Math.max(0, Math.max(Math.abs(this.g.x), Math.abs(this.g.y)) - 1) / .8); }
    this.gec(this.son, null);
  }
}
