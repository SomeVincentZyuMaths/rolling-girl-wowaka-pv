#version 330
uniform sampler2D glyphs;uniform float night;
in vec2 uv;in float ink;out vec4 pixel;
void main(){float a=texture(glyphs,uv).r;if(a<.01)discard;
vec3 graphite=mix(vec3(.035,.052,.050),vec3(.94,.95,.93),night);
vec3 sea=mix(vec3(.055,.335,.309),vec3(.46,.85,.80),night);
pixel=vec4(ink<0.?sea:graphite,a*abs(ink));}
