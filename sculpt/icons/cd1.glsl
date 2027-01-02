//use hourglass.glsl
#define VIEW vec3(.35, .22, -.28)
#define ZOOM .98
Hit map(vec3 p) { Hit h = none(); frame(h, p, WOOD, GOLD); sand(h, p, SAND); return h; }
