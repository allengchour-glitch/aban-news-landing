/* Neon Jump · Kampagne: Nachbearbeitung. Helles strahlt über, die Ecken werden dunkler, bei Treffern reisst das Bild kurz auf.
   Drei Stufen: 0 direkt gezeichnet, 1 mit Leuchten, 2 mit Leuchten und Kantenglättung. */
(function (root) {
  "use strict";
  root.JumpGlanz = function (T, ren) {
    var G = { stufe: 1, u: null }, W = 0, H = 0, haupt, klein = [], cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), sz = new T.Scene(), quad = new T.Mesh(new T.PlaneGeometry(2, 2)); quad.frustumCulled = false; sz.add(quad);
    var V = "varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}"; function stoff(f, u) { return new T.ShaderMaterial({ uniforms: u, vertexShader: V, fragmentShader: f, depthTest: false, depthWrite: false }); }
    var hell = stoff("uniform sampler2D b;uniform vec2 p;varying vec2 v;void main(){vec3 c=(texture2D(b,v+p*vec2(-1.,-1.)).rgb+texture2D(b,v+p*vec2(1.,-1.)).rgb+texture2D(b,v+p*vec2(-1.,1.)).rgb+texture2D(b,v+p*vec2(1.,1.)).rgb)*.25;float m=max(c.r,max(c.g,c.b)),s=m-min(c.r,min(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.80,1.05,m+s*.16),1.);}", { b: { value: null }, p: { value: new T.Vector2() } });
    var ab = stoff("uniform sampler2D b;uniform vec2 p;varying vec2 v;void main(){vec3 c=texture2D(b,v).rgb*.25;c+=(texture2D(b,v+p*vec2(-1.3,0.)).rgb+texture2D(b,v+p*vec2(1.3,0.)).rgb+texture2D(b,v+p*vec2(0.,-1.3)).rgb+texture2D(b,v+p*vec2(0.,1.3)).rgb)*.125;c+=(texture2D(b,v+p*vec2(-1.2,-1.2)).rgb+texture2D(b,v+p*vec2(1.2,-1.2)).rgb+texture2D(b,v+p*vec2(-1.2,1.2)).rgb+texture2D(b,v+p*vec2(1.2,1.2)).rgb)*.0625;gl_FragColor=vec4(c,1.);}", { b: { value: null }, p: { value: new T.Vector2() } });
    var ende = stoff("uniform sampler2D b,k1,k2,k3;uniform float kraft,riss,ecke,satt;uniform vec3 ton;varying vec2 v;void main(){vec2 q=v-.5;float d=dot(q,q);vec3 c;if(riss>.002){vec2 o=q*riss*.032;c=vec3(texture2D(b,v+o).r,texture2D(b,v).g,texture2D(b,v-o).b);}else c=texture2D(b,v).rgb;vec3 g=texture2D(k1,v).rgb*.5+texture2D(k2,v).rgb*.6+texture2D(k3,v).rgb*.7;c=1.-(1.-clamp(c,0.,1.))*(1.-clamp(g*kraft,0.,.92));float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,satt);c*=mix(vec3(1.),ton,smoothstep(.10,.52,d)*ecke);gl_FragColor=vec4(c,1.);}", { b: { value: null }, k1: { value: null }, k2: { value: null }, k3: { value: null }, kraft: { value: 0.62 }, riss: { value: 0 }, ecke: { value: 0.75 }, satt: { value: 1.06 }, ton: { value: new T.Color("#5a4a8a") } }); G.u = ende.uniforms;
    function ziel(w, h, msaa, tiefe) { var o = { minFilter: T.LinearFilter, magFilter: T.LinearFilter, format: T.RGBAFormat, depthBuffer: !!tiefe, stencilBuffer: false }, z = msaa && ren.capabilities.isWebGL2 ? new T.WebGLMultisampleRenderTarget(w, h, o) : new T.WebGLRenderTarget(w, h, o); if (z.samples) z.samples = 4; z.texture.generateMipmaps = false; return z; }
    function weg() { if (haupt) haupt.dispose(); klein.forEach(function (k) { k.dispose(); }); haupt = null; klein = []; }
    G.groesse = function (w, h, stufe) { if (w === W && h === H && stufe === G.stufe && (haupt || !stufe)) return; W = w; H = h; G.stufe = stufe; weg(); if (!stufe) return; haupt = ziel(w, h, stufe > 1, true); var i, q = 4; for (i = 0; i < 3; i++) { klein.push(ziel(Math.max(8, w / q | 0), Math.max(8, h / q | 0))); q *= 2; } };
    function male(m, z) { quad.material = m; ren.setRenderTarget(z); ren.render(sz, cam); }
    G.male = function (scene, k) {
      if (!G.stufe) { ren.setRenderTarget(null); ren.render(scene, k); return; } ren.setRenderTarget(haupt); ren.clear(); ren.render(scene, k);
      hell.uniforms.b.value = haupt.texture; hell.uniforms.p.value.set(1 / W, 1 / H); male(hell, klein[0]); for (var i = 1; i < 3; i++) { ab.uniforms.b.value = klein[i - 1].texture; ab.uniforms.p.value.set(1 / klein[i - 1].width, 1 / klein[i - 1].height); male(ab, klein[i]); }
      var u = ende.uniforms; u.b.value = haupt.texture; u.k1.value = klein[0].texture; u.k2.value = klein[1].texture; u.k3.value = klein[2].texture; male(ende, null);
    };
    G.weg = weg; return G;
  };
})(window);
