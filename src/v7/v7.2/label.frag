#version 330
in vec2 uv;in vec3 s;uniform sampler2D glyphs;uniform float night;out vec4 pixel;
uniform vec3 spotDay=vec3(.023,.415,.35),spotNight=vec3(.53,.95,.83);
uniform vec3 tabTextDay=vec3(.98,.995,.96),tabTextNight=vec3(.012,.072,.060);
void main(){float a=texture(glyphs,uv).r*s.x;if(a<.003)discard;
 vec3 ink=mix(vec3(.039,.053,.051),vec3(.93,.947,.934),night);
 vec3 aqua=mix(spotDay,spotNight,night);
 vec3 cut=mix(tabTextDay,tabTextNight,night);
 pixel=vec4(mix(mix(ink,aqua,s.y),cut,smoothstep(.17,.54,s.z)),a);}
