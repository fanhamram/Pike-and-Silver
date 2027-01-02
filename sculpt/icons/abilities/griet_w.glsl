//use abilities/griet.glsl
// Four claws on forty ells of rope.
#define VIEW vec3(.42, -.30, .80)
#define SHIFT vec2(.11, .11)
#define ZOOM .94
Hit map(vec3 p) { Hit h = none(); grapnel(h, p); vec3 r = p - vec3(0, -.84, 0); float a = atan(r.x, r.z), s = .030 * cos(a * 3. - r.y * 26.); add(h, max(length(r.xz) - .088 - s, max(r.y, -r.y - 2.4)) * .6, ROPE, r); add(h, tor(r - vec3(0, .02, 0), .07, .060), ROPE, r); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); if (m == ROPE) { float r = atan(q.x, q.z); a.c = mix(vec3(.30, .18, .08), vec3(.90, .68, .36), sst(-.5, .8, cos(r * 3. - q.y * 26.))); } if (m == STEEL) { a.c *= 1.15; } }
void behind(vec2 u, inout vec3 c) { vec2 d = normalize(vec2(.72, .70)), s = vec2(d.y, -d.x); for (int i = 0; i < 4; i++) { float f = float(i) - 1.5; vec2 o = s * f * .44 + d * (.25 - .16 * abs(f)); c += (HUE + .1) * (.85 - .12 * abs(f)) * streak(u, o, o - d * 1.5, .075); } }
