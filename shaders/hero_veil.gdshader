shader_type spatial;
render_mode depth_draw_always;
// A hero nobody is meant to see. Worn only while that lasts, as it has to read back what is already on the screen.
#define VEILED
#include "res://shaders/hero_body.gdshaderinc"
