// Alle Shader. Farben sind linear, das Zwischenbild ist gestaucht (c / (1 + Maximum)), damit Kanten an hellen Lampen glatt bleiben; im Alpha steht der Abstand zur Kamera.
export const KOPF = `precision highp float; precision highp int; precision highp sampler3D; precision highp samplerCube; precision highp sampler2DArray;
vec3 stauchen(vec3 c) { c = clamp(c, 0., 60.); return c / (1. + max(c.r, max(c.g, c.b))); }
vec3 strecken(vec3 c) { return c / max(1. - max(c.r, max(c.g, c.b)), .012); }
float hell(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }`;

export const LICHT = `
uniform sampler3D tRaum; uniform vec3 uRaumLo, uRaumHi, uRaumN;
vec3 seite(vec3 q, float s) { return texture(tRaum, vec3(q.xy, (s + q.z) / 6.)).rgb; }
vec3 raumort(vec3 p) { vec3 q = clamp((p - uRaumLo) / (uRaumHi - uRaumLo), 0., 1.) * (uRaumN - 1.) + .5; return q / uRaumN; }
const vec3 GRUND = vec3(.016, .0165, .018); // nirgends ganz schwarz
uniform float uMitte;
// Örtliche Anpassung wie beim Auge: dunkle Ecken heben, helle Stellen leicht senken. Gerechnet aus dem glatten Licht, darum ohne Säume.
float oertlich(float e) { float q = log2((e + .004) / uMitte); return exp2(q < 0. ? min(-q * .30, 1.3) : max(-q * .12, -.4)); }
vec3 raumlicht(vec3 p, vec3 n) { vec3 q = raumort(p), w = n * n; return GRUND + w.x * seite(q, n.x > 0. ? 0. : 1.) + w.y * seite(q, n.y > 0. ? 2. : 3.) + w.z * seite(q, n.z > 0. ? 4. : 5.); }
vec3 raummittel(vec3 p) { vec3 q = raumort(p); return (seite(q, 0.) + seite(q, 1.) + seite(q, 2.) + seite(q, 3.) + seite(q, 4.) + seite(q, 5.)) / 6.; }
`;

export const SPIEGEL = `
uniform samplerCube tS; uniform vec3 uSOrt, uSLo, uSHi; uniform float uSMittel;
vec3 kasten(vec3 R, vec3 P) { vec3 a = (uSHi - P) / R, b = (uSLo - P) / R, m = max(a, b); float t = max(min(min(m.x, m.y), m.z), .05); return P + R * t - uSOrt; }
vec3 spiegelbild(vec3 R, vec3 P, float r) { return (exp2(textureLod(tS, kasten(R, P), r * 5.).rgb * 12.5852) - 1.) / 256.; } // log. Helligkeit, siehe bau/dicht.py
vec2 glanz(float r, float nv) { const vec4 c0 = vec4(-1., -.0275, -.572, .022), c1 = vec4(1., .0425, 1.04, -.04); vec4 q = r * c0 + c1; float a = min(q.x * q.x, exp2(-9.28 * nv)) * q.x + q.y; return vec2(-1.04, 1.04) * a + q.zw; }
`;

// Bewegte Lichter: Mündungsfeuer, Taschenlampe, Explosionen. Ort+Reichweite, Farbe+Kraft, Richtung+Kegel (w < -1.5 = rundum)
export const BEWEGT = `
#define LN 4
uniform vec4 uLO[LN]; uniform vec4 uLF[LN]; uniform vec4 uLR[LN]; uniform int uLZ;
vec3 ggx(vec3 N, vec3 V, vec3 L, vec3 alb, vec3 F0, float r, vec3 rad) {
  vec3 H = normalize(V + L); float nl = max(dot(N, L), 0.), nv = max(dot(N, V), 1e-3), nh = max(dot(N, H), 0.), vh = max(dot(V, H), 0.), a = r * r, a2 = max(a * a, 1e-4), d = nh * nh * (a2 - 1.) + 1.;
  float D = a2 / (3.14159 * d * d), k = a * .5, G = .25 / ((nl * (1. - k) + k) * (nv * (1. - k) + k)); vec3 F = F0 + (1. - F0) * pow(1. - vh, 5.); return (alb / 3.14159 * (1. - F) + min(D * G, 40.) * F) * rad * nl; }
vec3 bewegt(vec3 P, vec3 N, vec3 V, vec3 alb, vec3 F0, float r) { vec3 s = vec3(0.);
  for (int i = 0; i < uLZ; i++) { vec3 d = uLO[i].xyz - P; float e = length(d), w = uLO[i].w; if (e > w) continue; vec3 L = d / e; float q = e / w, f = pow(clamp(1. - q * q, 0., 1.), 2.) / (e * e + .02); if (uLR[i].w > -1.5) { float c = dot(-L, uLR[i].xyz); f *= smoothstep(uLR[i].w, mix(uLR[i].w, 1., .55), c); } if (f > 1e-5) s += ggx(N, V, L, alb, F0, r, uLF[i].rgb * uLF[i].w * f); } return s; }
`;

// Welt: alle Stoffe eines Bildersatzes in einem Aufruf, die Nummer des Stoffs reist in position.w mit
export const WELT_E = `${KOPF}
uniform mat4 projectionMatrix, viewMatrix; uniform vec3 uLo, uGr; uniform vec4 uU; uniform sampler2D tStoffe;
in vec4 position, normal, tangent; in vec2 uv;
#ifdef KARTE
in vec2 uv2; out vec2 vU2;
#else
in vec4 licht; out vec3 vL;
#endif
out vec3 vP, vN, vT; out float vS; out vec2 vU; flat out vec4 vA, vB, vC; flat out vec4 vE;
void main() {
  vP = position.xyz * uGr + uLo; vN = normal.xyz; vT = tangent.xyz; vS = tangent.w < 0. ? -1. : 1.; vU = uv * uU.zw + uU.xy; int s = int(position.w * 65535. + .5);
  vA = texelFetch(tStoffe, ivec2(0, s), 0); vB = texelFetch(tStoffe, ivec2(1, s), 0); vC = texelFetch(tStoffe, ivec2(2, s), 0); vE = texelFetch(tStoffe, ivec2(3, s), 0);
#ifdef KARTE
  vU2 = uv2;
#else
  vL = licht.rgb * licht.rgb * licht.a * 16.;
#endif
  gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.);
#ifdef SCHILD
  gl_Position.z -= .00035 * gl_Position.w;
#endif
}`;

// vA: Farbe, Ebene. vB: Rauheit mal/plus, Metall (-1 = aus der Maske), Normalenstärke. vC: eigenes Leuchten, Leuchten aus der Maske. vE: Nässe, ohne Schnee, Ebene + 1 und Massstab des feinen Bilds (Fels)
export const WELT_F = `${KOPF}
layout(location = 0) out vec4 aus; uniform vec3 cameraPosition; uniform sampler2DArray tD, tN, tM; uniform sampler2D tK, tR; uniform float uKmx, uFlacker;
in vec3 vP, vN, vT; in float vS; in vec2 vU; flat in vec4 vA, vB, vC; flat in vec4 vE;
#ifdef KARTE
in vec2 vU2;
#else
in vec3 vL;
#endif
${LICHT}${SPIEGEL}${BEWEGT}
void main() {
  vec3 G = normalize(vN), V = cameraPosition - vP; float weg = length(V); V /= weg; vec3 uvw = vec3(vU, vA.w), N = G;
#ifdef SCHILD
  vec4 b = texture(tD, uvw); if (b.a < .02) discard; vec3 alb = b.rgb * vA.rgb; float ao = 1., r = .78, me = 0.;
#else
  vec3 alb = texture(tD, uvw).rgb * vA.rgb, m = texture(tM, uvw).rgb, t; vec4 nn = texture(tN, uvw); t.xy = (vec2(nn.r, nn.a) * 2. - 1.) * vB.w;
#ifdef GROSS
  if (vE.z > .5) { // Fels: in der Nähe ein zweites, feines Bild über dem grossen Scan
    vec3 u2 = vec3(vU.yx * vE.w + .37, vE.z - 1.); float nah = .30 + .70 * smoothstep(20., 4., weg); vec3 g2 = texture(tM, u2).rgb; vec4 n2 = texture(tN, u2); alb *= mix(1., clamp(hell(texture(tD, u2).rgb) / .346, .3, 1.9), nah * .85); t.xy += (vec2(n2.a, n2.r) * 2. - 1.) * nah * 1.1; m.r *= mix(1., g2.r, nah * .8); }
#endif
  t.z = sqrt(max(1. - dot(t.xy, t.xy), .04));
  float ao = m.r, r = clamp(m.g * vB.x + vB.y, .05, 1.), me = vB.z < 0. ? m.b : vB.z; vec3 glut = vC.rgb;
  if (vC.w > 0.) { glut += alb * m.b * vC.w * uFlacker; me = 0.; }
#ifdef GROSS
  // grossflächige Flecken gegen sichtbare Wiederholung
  float f1 = texture(tR, vP.xz * .027 + vP.y * .031).r, f2 = texture(tR, vP.xz * .11 - vP.y * .09).g; alb *= .80 + .40 * (f1 * .65 + f2 * .35); r = clamp(r * (.9 + .22 * f2), .05, 1.);
#endif
  if (vE.x > 0. && G.y > .9) { // Pfützen in den Senken
    float w = texture(tR, vP.xz * .043).r * .72 + texture(tR, vP.xz * .19 + .37).g * .22 + texture(tR, vP.xz * .83).b * .06, nass = smoothstep(.50, .60, w + (1. - ao) * .25) * vE.x, feucht = smoothstep(.34, .56, w) * vE.x;
    alb *= mix(1., .42, max(nass, feucht * .6)); r = mix(r, r * .62, feucht); r = mix(r, .05, nass); t.xy *= 1. - nass * .97; ao = mix(ao, 1., nass); me *= 1. - nass; }
  vec3 Tt = vT - G * dot(G, vT); float tl = dot(Tt, Tt); if (tl > 1e-6) { Tt *= inversesqrt(tl); N = normalize(Tt * t.x + cross(G, Tt) * vS * t.y + G * t.z); }
#ifdef SCHNEE
  if (vE.z > .5) { float st = texture(tR, vec2(vP.x * .19 + vP.z * .11, vP.y * .014)).r * .6 + texture(tR, vec2(vP.x * .67 - vP.z * .31, vP.y * .03)).g * .4, mo = texture(tR, vP.xy * .021 + vP.z * .017).b; alb *= mix(.50, 1.12, smoothstep(.34, .62, st)) * mix(vec3(.90, .96, 1.06), vec3(1.10, 1.02, .90), mo); } // Wasserstreifen und Farbspiel im Fels
  if (vE.y < 1.) { // Schnee bleibt liegen, wo es flach genug ist
    float w = texture(tR, vP.xz * .17 + vP.y * .11).r * .6 + texture(tR, vP.xz * .71 - vP.y * .53).g * .4, s = N.y * .55 + G.y * .55 + (w - .5) * .8 + (1. - ao) * .22, d = smoothstep(.40, .50, s), q = smoothstep(.18, .46, s) * .35; vec3 sn = vec3(.86, .885, .93) * (.94 + .1 * w);
    alb = mix(alb * (1. - q * .25) + q * .10, sn, d); r = mix(r, .66, d); me *= 1. - d; ao = mix(ao, 1., d * .8); N = normalize(mix(N, normalize(G + vec3(0., .5, 0.)), d * .8)); }
#endif
  float gegen = dot(N, V); if (gegen < 0.) N = normalize(N + V * (.02 - gegen));
#endif
  float nv = clamp(dot(N, V), 1e-3, 1.); vec3 F0 = mix(vec3(.04), alb, me), dif = alb * (1. - me), E;
#ifdef KARTE
  vec3 k = texture(tK, vU2).rgb; E = k * k * uKmx + GRUND;
#else
  E = vL + GRUND;
#endif
#ifndef SCHILD
  vec3 rg = raumlicht(vP, G);
#ifndef KARTE
  E = mix(E, max(E, rg * .85), .65); // Dinge in dunklen Ecken: das Licht des Raums hebt sie etwas
#endif
  E *= clamp(raumlicht(vP, N) / max(rg, vec3(.002)), .4, 2.3);
#endif
  float oe = oertlich(hell(E));
  vec3 R = reflect(-V, N); R = normalize(mix(R, N, r * r * .5)); vec2 g = glanz(r, nv); vec3 sp = spiegelbild(R, vP, r) * (F0 * g.x + g.y);
  float od = clamp(hell(E) / max(uSMittel, .01), 0., 1.6), so = clamp(pow(nv + ao, exp2(-16. * r - 1.)) - 1. + ao, 0., 1.); sp *= mix(1., od, smoothstep(.04, .5, r)) * so;
  vec3 c = (dif * E * ao + sp) * oe; if (uLZ > 0) c += bewegt(vP, N, V, dif, F0, r);
#ifdef SCHILD
  aus = vec4(stauchen(c), b.a);
#else
  aus = vec4(stauchen(c + glut), weg);
#endif
}`;

// Bewegte Dinge: Waffen, Figuren, Gegenstände. Licht kommt aus dem Lichtraum.
export const DING_E = `${KOPF}
uniform mat4 projectionMatrix, viewMatrix, modelMatrix; in vec3 position, normal; in vec4 tangent; in vec2 uv;
#ifdef KNOCHEN
uniform mat4 bindMatrix, bindMatrixInverse; uniform highp sampler2D boneTexture; in vec4 skinIndex, skinWeight;
mat4 kn(float i) { int s = textureSize(boneTexture, 0).x, j = int(i) * 4, x = j % s, y = j / s; return mat4(texelFetch(boneTexture, ivec2(x, y), 0), texelFetch(boneTexture, ivec2(x + 1, y), 0), texelFetch(boneTexture, ivec2(x + 2, y), 0), texelFetch(boneTexture, ivec2(x + 3, y), 0)); }
#endif
#ifdef VIELE
in mat4 instanceMatrix;
#endif
out vec3 vP, vN, vT; out float vS; out vec2 vU;
void main() {
  vec4 p = vec4(position, 1.); vec3 n = normal, t = tangent.xyz;
#ifdef KNOCHEN
  mat4 b = skinWeight.x * kn(skinIndex.x) + skinWeight.y * kn(skinIndex.y) + skinWeight.z * kn(skinIndex.z) + skinWeight.w * kn(skinIndex.w); b = bindMatrixInverse * b * bindMatrix; p = b * p; n = mat3(b) * n; t = mat3(b) * t;
#endif
#ifdef VIELE
  mat4 M = modelMatrix * instanceMatrix;
#else
  mat4 M = modelMatrix;
#endif
  p = M * p; vP = p.xyz; vN = normalize(mat3(M) * n); vT = mat3(M) * t; vS = tangent.w < 0. ? -1. : 1.; vU = uv; gl_Position = projectionMatrix * viewMatrix * p;
}`;
export const DING_F = `${KOPF}
layout(location = 0) out vec4 aus; uniform vec3 cameraPosition; uniform sampler2D tD, tN, tM; uniform vec3 uFarbe, uGlut, uLichtOrt; uniform vec4 uRMN; uniform float uGlutBild, uLichtFest, uTreffer, uOert, uSaum;
in vec3 vP, vN, vT; in float vS; in vec2 vU;
${LICHT}${SPIEGEL}${BEWEGT}
void main() {
  vec3 G = normalize(vN), V = cameraPosition - vP; float weg = length(V); V /= weg;
  vec3 alb = texture(tD, vU).rgb * uFarbe, m = texture(tM, vU).rgb, t; vec4 nn = texture(tN, vU); t.xy = (vec2(nn.r, nn.a) * 2. - 1.) * uRMN.w; t.z = sqrt(max(1. - dot(t.xy, t.xy), .04));
  vec3 N = G, Tt = vT - G * dot(G, vT); float tl = dot(Tt, Tt); if (tl > 1e-8) { Tt *= inversesqrt(tl); N = normalize(Tt * t.x + cross(G, Tt) * vS * t.y + G * t.z); } float gegen = dot(N, V); if (gegen < 0.) N = normalize(N + V * (.02 - gegen));
  float ao = m.r, r = clamp(m.g * uRMN.x + uRMN.y, .05, 1.), me = uRMN.z < 0. ? m.b : uRMN.z; vec3 glut = uGlut; if (uGlutBild > 0.) { glut += alb * m.b * uGlutBild; me = 0.; }
  float nv = clamp(dot(N, V), 1e-3, 1.); vec3 F0 = mix(vec3(.04), alb, me), dif = alb * (1. - me), P = mix(vP, uLichtOrt, uLichtFest), E = raumlicht(P, N);
  vec3 R = reflect(-V, N); R = normalize(mix(R, N, r * r * .5)); vec2 g = glanz(r, nv); vec3 sp = spiegelbild(R, P, r) * (F0 * g.x + g.y);
  float od = clamp(hell(E) / max(uSMittel, .01), 0., 1.6), so = clamp(pow(nv + ao, exp2(-16. * r - 1.)) - 1. + ao, 0., 1.); sp *= mix(1., od, smoothstep(.04, .5, r)) * so;
  vec3 c = (dif * E * ao + sp) * uOert + glut; if (uSaum > 0.) { float s = 1. - max(dot(G, V), 0.); c += (E * uOert + .02) * uSaum * s * s * s * smoothstep(5., 16., weg); } // erst in der Ferne: hebt Figuren vom Hintergrund ab if (uLZ > 0) c += bewegt(vP, N, V, dif, F0, r); c += uTreffer * vec3(.9, .25, .1) * pow(1. - nv, 2.);
  aus = vec4(stauchen(c), weg);
}`;

export const HIMMEL_E = `${KOPF} in vec3 position; out vec3 vR; uniform mat4 uInv; void main() { vec4 p = uInv * vec4(position.xy, 1., 1.); vR = p.xyz / p.w; gl_Position = vec4(position.xy, 1., 1.); }`;
export const HIMMEL_F = `${KOPF} layout(location = 0) out vec4 aus; in vec3 vR; uniform sampler2D tH; uniform float uHmx;
void main() { vec3 d = normalize(vR); vec2 u = vec2(atan(d.x, -d.z) / 6.2831853 + .5, asin(clamp(d.y, -1., 1.)) / 3.14159265 + .5); vec2 a = vec2(fract(u.x + .5), u.y), dx = dFdx(u), dy = dFdy(u), ex = dFdx(a), ey = dFdy(a); if (abs(dx.x) > .5) dx.x = ex.x; if (abs(dy.x) > .5) dy.x = ey.x; vec3 c = textureGrad(tH, u, dx, dy).rgb; aus = vec4(stauchen(c * c * uHmx), 60.); }`;

export const VOLL = `${KOPF} in vec3 position; out vec2 v; void main() { v = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`;

export const NEBEL = `${KOPF} layout(location = 0) out vec4 aus; in vec2 v; uniform sampler2D tT; uniform mat4 uInv; uniform vec3 uK; uniform float uDichte, uBild, uZeit; uniform vec2 uAus; uniform sampler2D tR; uniform vec4 uLO[4], uLF[4], uLR[4]; uniform int uLZ; ${LICHT}
// Wolken im Raum: Rauchgranaten (Art 0) und Explosionen (Art 1). uWo Mitte+Radius, uWe Art, Alter, Saat, Dichte; uSa/uSb Löcher, die Schüsse kurz in den Rauch reissen
uniform highp sampler3D tW; uniform vec4 uWo[5], uWe[5], uSa[6], uSb[6]; uniform int uWz, uSz;
float wolke(vec4 o, vec4 e, vec3 p, out vec2 x) { bool gas = e.x < .5; vec3 q = (p - o.xyz) / o.w; float r = length(gas ? q * vec3(1., 1.25, 1.) : q); x = vec2(.5, r); if (r > 1.28) return 0.; vec3 s = p * (gas ? .27 : .46) + e.z; s.y -= uZeit * (gas ? .018 : .05); vec2 a = texture(tW, s).rg; float n = a.r * .66 + texture(tW, s * 2.63 + a.g * .15).g * .34; x.x = n; return smoothstep(.02, gas ? .34 : .42, 1. - r + (n - .52) * (gas ? 1.05 : 1.5)) * e.w; }
float rausch(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
void main() {
  vec4 h = uInv * vec4(v * 2. - 1., 1., 1.); vec3 D = normalize(h.xyz / h.w - uK); float l = min(texelFetch(tT, min(ivec2(gl_FragCoord.xy) * 4 + 1, textureSize(tT, 0) - 1), 0).a, 60.); const int N = 12; float j = rausch(gl_FragCoord.xy + uBild * 5.588238), tr = 1., vor = 0.; vec3 a = vec3(0.);
  for (int i = 0; i < N; i++) { float x = (float(i) + 1.) / float(N), bis = l * x * x, s = bis - vor; vec3 p = uK + D * (vor + s * j), e = raummittel(p); vor = bis;
    for (int k = 0; k < uLZ; k++) { vec3 w = uLO[k].xyz - p; float r2 = dot(w, w), f = 1. / (r2 * 12. + .3); if (uLR[k].w > -1.5) f *= smoothstep(uLR[k].w, 1., dot(-normalize(w), uLR[k].xyz)); e += uLF[k].rgb * uLF[k].w * f * .25; }
    float o = uDichte * (1. - .80 * smoothstep(uAus.x, uAus.y, p.z)) * (1. - .35 * smoothstep(0., 6., p.y)) * (.6 + .8 * texture(tR, p.xz * .05 + vec2(uZeit * .006, p.y * .07)).r); float t = exp(-o * s); a += e * tr * (1. - t); tr *= t; }
  if (uWz > 0) { vec3 ca = vec3(0.); float ct = 1., cd = l, js = rausch(gl_FragCoord.xy); const int W = 14;
    for (int i = 0; i < uWz; i++) { vec4 o = uWo[i], e = uWe[i]; bool gas = e.x < .5; vec3 sk = vec3(1., gas ? 1.25 : 1., 1.), d = D * sk, m = (uK - o.xyz) * sk; float A = dot(d, d), B = dot(m, d), q = B * B - A * (dot(m, m) - o.w * o.w * 1.6); if (q <= 0. || ct < .02) continue; q = sqrt(q); float t0 = max((-B - q) / A, 0.), t1 = (-B + q) / A; if (min(t1, l) <= t0) continue; float ds = (t1 - t0) / float(W); cd = min(cd, t0);
      for (int k = 0; k < W; k++) { float weit = t0 + ds * (float(k) + js); if (weit > l) break; vec3 p = uK + D * weit; vec2 x, y; float n = wolke(o, e, p, x); if (n < .01) continue; for (int h = 0; h < uSz; h++) { vec3 u = uSb[h].xyz - uSa[h].xyz, w = p - uSa[h].xyz; float s = clamp(dot(w, u) / dot(u, u), 0., 1.); n *= mix(1., smoothstep(.05, uSb[h].w, length(w - u * s)), uSa[h].w); }
        float sch = exp(-wolke(o, e, p + vec3(.14, .5, .1) * (gas ? 1. : .8), y) * 1.9), dick = (gas ? 3.4 : 3.2 + 3. * exp(-e.y * 2.)) * n, t = exp(-dick * ds); vec3 li = raummittel(p) * mix(.24, 1.38, sch); for (int z = 0; z < uLZ; z++) { vec3 w = uLO[z].xyz - p; li += uLF[z].rgb * uLF[z].w * .10 / (dot(w, w) + .25); }
        vec3 c = li * (gas ? vec3(.86, .89, .94) : vec3(.20, .19, .185)); if (!gas) { float h = clamp(1.25 - e.y * 2.1 - x.y * .40 + (.52 - x.x) * 2.4, 0., 1.); c += mix(vec3(1., .07, .004), vec3(1., .36, .055), h) * h * h * (9. + 22. * exp(-e.y * 15.)); } // die Ballen werden zuerst dunkel, in den Ritzen glüht es nach
        ca += c * ct * (1. - t); ct *= t; if (ct < .02) break; } }
    float f = clamp(cd / max(l, .01), 0., 1.); a = a * mix(ct, 1., f) + ca * pow(tr, f); tr *= ct; }
  aus = vec4(a, tr);
}`;

export const RUNTER = `${KOPF} layout(location = 0) out vec4 aus; in vec2 v; uniform sampler2D t; uniform vec2 uP; uniform float uErst;
vec3 h(vec2 o) { vec3 c = texture(t, v + o * uP).rgb; return uErst > 0. ? strecken(c) : c; } float w(vec3 c) { return 1. / (1. + max(c.r, max(c.g, c.b)) * uErst); }
void main() { vec3 a = h(vec2(-1, 1)), b = h(vec2(1, 1)), c = h(vec2(-1, -1)), d = h(vec2(1, -1)), e = h(vec2(0)), f = h(vec2(-2, 0)), g = h(vec2(2, 0)), i = h(vec2(0, 2)), j = h(vec2(0, -2));
  float wa = w(a), wb = w(b), wc = w(c), wd = w(d), we = w(e); vec3 m = (a * wa + b * wb + c * wc + d * wd + e * we * 2.) / (wa + wb + wc + wd + we * 2.); aus = vec4(mix(m, (f + g + i + j) * .25, uErst > 0. ? 0. : .25), 1.); }`;
export const HOCH = `${KOPF} layout(location = 0) out vec4 aus; in vec2 v; uniform sampler2D t, tB; uniform vec2 uP; uniform float uM;
void main() { vec3 c = texture(t, v).rgb * 4.; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) if (x != 0 || y != 0) c += texture(t, v + vec2(x, y) * uP).rgb * (x == 0 || y == 0 ? 2. : 1.); aus = vec4(mix(texture(tB, v).rgb, c / 16., uM), 1.); }`;

export const FILM = `${KOPF} layout(location = 0) out vec4 aus; in vec2 v; uniform sampler2D tB, tG, tNe; uniform vec2 uPx, uNp; uniform float uBel, uGluehen, uZeit, uKorn, uRand, uTreffer, uGrau, uBlitz, uZoom; uniform vec3 uTon;
vec3 rrt(vec3 v) { vec3 a = v * (v + .0245786) - .000090537, b = v * (.983729 * v + .4329510) + .238081; return a / b; }
vec3 film(vec3 c) { const mat3 i = mat3(.59719, .07600, .02840, .35458, .90834, .13383, .04823, .01566, .83777), o = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); return clamp(o * rrt(i * c), 0., 1.); }
float z(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + uZeit * 7.1) * 43758.5453); }
void main() { vec2 q = v - .5; float r2 = dot(q, q);
  vec3 c; c.r = texture(tB, v - q * r2 * .005).r; c.g = texture(tB, v).g; c.b = texture(tB, v + q * r2 * .005).b;
#ifdef SCHARF
  vec3 u = (texture(tB, v + vec2(uPx.x, 0.)).rgb + texture(tB, v - vec2(uPx.x, 0.)).rgb + texture(tB, v + vec2(0., uPx.y)).rgb + texture(tB, v - vec2(0., uPx.y)).rgb) * .25; c = clamp(c + (c - u) * .24, 0., .985);
#endif
  c = strecken(c);
#ifdef NEBELBILD
  ivec2 ng = textureSize(tNe, 0), bg = textureSize(tB, 0) - 1; vec2 np = v * vec2(ng) - .5; ivec2 n0 = ivec2(floor(np)); vec2 nf = fract(np); float weg = texelFetch(tB, min(ivec2(v * vec2(bg + 1)), bg), 0).a, ws = 0., gs = 0., hoch = 0.; vec4 n = vec4(0.), glatt_ = vec4(0.);
  for (int y = -1; y <= 2; y++) for (int x = -1; x <= 2; x++) { ivec2 i = clamp(n0 + ivec2(x, y), ivec2(0), ng - 1); vec2 q = abs(vec2(x, y) - nf); float e = texelFetch(tB, min(i * 4 + 1, bg), 0).a, z = max(2. - q.x, 0.) * max(2. - q.y, 0.), w = z * exp(-abs(e - weg) / (.03 * weg + .02)) + 1e-5; vec4 t = texelFetch(tNe, i, 0); n += t * w; ws += w; glatt_ += t * z; gs += z; hoch = max(hoch, t.a * step(.01, z)); } n = mix(n / ws, glatt_ / gs, smoothstep(.40, .08, hoch)); c = c * n.a + n.rgb; // dichter Rauch davor: Kanten dahinter spielen keine Rolle
#endif
  c = mix(c, texture(tG, v).rgb, uGluehen); c *= uBel * (1. - uRand * smoothstep(.12, .62, r2)); c = film(c * uTon);
  float g = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(g), c, 1.08 * (1. - uGrau)); c = mix(c, c * vec3(.93, 1.0, 1.06), (1. - smoothstep(0., .45, c.g)) * .5); c = mix(c, c * vec3(1.03, 1., .96), smoothstep(.5, 1., c.g) * .6); c.gb *= 1. - uTreffer * smoothstep(.05, .5, r2); c = mix(c, vec3(1.), uBlitz);
  c = mix(c * 12.92, 1.055 * pow(max(c, vec3(0.)), vec3(1. / 2.4)) - .055, step(.0031308, c)); c += (z(v) - .5) * uKorn; aus = vec4(c, 1.); }`;

// Plättchen: Rauch, Funken, Feuer, Leuchtspur, Einschläge. Zwei Mischungen in einem Aufruf: a = Deckung, rgb schon malgenommen.
export const PUNKT_E = `${KOPF}
uniform mat4 projectionMatrix, viewMatrix; uniform vec3 cameraPosition; in vec3 position; in vec4 iA, iB, iC, iD; out vec2 vU; out vec4 vF; out float vW, vG; flat out float vArt; out vec3 vP;
// iA Ort+Grösse, iB Richtung+Streckung (0 = zur Kamera gedreht), iC Farbe+Deckung, iD Bildfeld, Drehung, Glut, Art (0 Luft, 1 flach auf der Fläche)
void main() { vec2 q = position.xy; float c = cos(iD.y), s = sin(iD.y); vec3 P = iA.xyz, r, u; vec3 b = cameraPosition - P;
  if (iD.w > .5) { vec3 n = normalize(iB.xyz); u = normalize(abs(n.y) > .9 ? cross(n, vec3(1., 0., 0.)) : cross(n, vec3(0., 1., 0.))); r = cross(u, n); q = vec2(q.x * c - q.y * s, q.x * s + q.y * c); P += n * .006; }
  else if (iB.w > 0.) { u = iB.xyz; r = normalize(cross(u, b)) * iA.w; u *= iB.w / max(iA.w, 1e-4); r /= iA.w; u *= iA.w; r *= iA.w / iA.w; }
  else { vec3 f = normalize(b); r = normalize(cross(vec3(0., 1., 0.), f)); u = cross(f, r); q = vec2(q.x * c - q.y * s, q.x * s + q.y * c); }
  if (iD.w < .5 && iB.w > 0.) P += r * q.x * iA.w + iB.xyz * iB.w * q.y; else P += (r * q.x + u * q.y) * iA.w;
  vU = position.xy * .5 + .5; float f = iD.x; vU = (vU + vec2(mod(f, 4.), floor(f / 4.))) / 4.; vF = iC; vG = iD.z; vArt = iD.w; vW = length(b); vP = P; gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.); if (iD.w > .5) gl_Position.z -= .0006 * gl_Position.w; if (iC.a <= 0.) gl_Position = vec4(2., 2., 2., 1.); }`;
export const PUNKT_F = `${KOPF} layout(location = 0) out vec4 aus; in vec2 vU; in vec4 vF; in float vW, vG; flat in float vArt; in vec3 vP; uniform sampler2D tP; ${LICHT} uniform vec4 uLO[4], uLF[4], uLR[4]; uniform int uLZ;
void main() { vec4 t = texture(tP, vU); float a = t.a * vF.a; if (a < .004) discard; vec3 e = vec3(0.); if (vG < 1.) { e = raummittel(vP) * 1.05; for (int i = 0; i < uLZ; i++) { vec3 d = uLO[i].xyz - vP; e += uLF[i].rgb * uLF[i].w * .12 / (dot(d, d) + .3); } }
  vec3 c = t.rgb * vF.rgb * mix(e, vec3(1.), min(vG, 1.)) * max(vG, 1.); float n = smoothstep(.05, .5, vW); aus = vec4(stauchen(c) * a * n, a * n * (1. - min(vG, 1.) * .85)); }`;

// Lichtkegel unter Lampen
export const KEGEL_E = `${KOPF} uniform mat4 projectionMatrix, viewMatrix; in vec3 position, normal; in vec4 farbe; out vec3 vP, vN; out vec4 vF; void main() { vP = position; vN = normal; vF = farbe; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }`;
export const KEGEL_F = `${KOPF} layout(location = 0) out vec4 aus; in vec3 vP, vN; in vec4 vF; uniform vec3 cameraPosition; uniform sampler2D tR; uniform float uZeit; void main() { vec3 V = cameraPosition - vP; float w = length(V), k = abs(dot(normalize(vN), V / w)); float s = .6 + .8 * texture(tR, vP.xz * .12 + vec2(uZeit * .01, vP.y * .17 - uZeit * .015)).r; float a = vF.a * pow(k, 2.2) * s * smoothstep(.3, 2.5, w); aus = vec4(stauchen(vF.rgb * a), 0.); }`;

// Schneefall als Punkte in einem Kasten
export const SCHNEE_E = `${KOPF} uniform mat4 projectionMatrix, viewMatrix; uniform vec3 uSLo, uSGr, cameraPosition; uniform float uZeit, uH; in vec3 position; out float vA; out vec3 vP; void main() { vec3 p = position; float f = fract(p.x * 91.7 + p.z * 37.3); p.y = fract(p.y - uZeit * (.07 + .05 * f)); p.x = fract(p.x + uZeit * (.018 + .012 * f) + sin(uZeit * .7 + f * 40.) * .006); p.z = fract(p.z + sin(uZeit * .5 + f * 70.) * .008); vP = p * uSGr + uSLo; float w = length(cameraPosition - vP); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); gl_PointSize = clamp(uH * (.011 + .012 * f) / gl_Position.w, 1., 26.); vA = smoothstep(.3, 1.4, w) * min(1., uH * .02 / gl_Position.w); }`;
export const SCHNEE_F = `${KOPF} layout(location = 0) out vec4 aus; in float vA; in vec3 vP; ${LICHT} void main() { vec2 q = gl_PointCoord * 2. - 1.; float a = smoothstep(1., .2, dot(q, q)) * vA * .85; if (a < .01) discard; aus = vec4(stauchen(raummittel(vP) * .95) * a, a); }`;

// Weicher Schatten unter Figuren
export const SCHATTEN_E = `${KOPF} uniform mat4 projectionMatrix, viewMatrix; in vec3 position; in vec4 iA, iB; out vec2 vQ; out float vK; void main() { vec3 n = vec3(iB.x, sqrt(max(1. - iB.x * iB.x - iB.y * iB.y, .1)), iB.y), d = vec3(cos(iB.z), 0., sin(iB.z)), r = normalize(d - n * dot(d, n)), u = cross(n, r); vQ = position.xy; vK = iB.w; gl_Position = projectionMatrix * viewMatrix * vec4(iA.xyz + n * .012 + (r * vQ.x * 1.35 + u * vQ.y) * iA.w, 1.); gl_Position.z -= .0005 * gl_Position.w; }`;
export const SCHATTEN_F = `${KOPF} layout(location = 0) out vec4 aus; in vec2 vQ; in float vK; void main() { float a = 1. - smoothstep(0., 1., length(vQ)); aus = vec4(0., 0., 0., a * a * vK); }`;
