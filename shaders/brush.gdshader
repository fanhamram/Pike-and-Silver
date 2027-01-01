shader_type spatial;
render_mode cull_disabled;
// Brush, which heroes hide in. It is its own shader because its holes would slow down everything else.
#define BRUSH
#include "res://shaders/scenery.gdshaderinc"
