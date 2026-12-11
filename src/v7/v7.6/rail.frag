#version 330
in vec2 uv;uniform sampler2D glyphs;uniform float night,opacity;out vec4 pixel;
void main(){
 float a=texture(glyphs,uv).r*opacity;if(a<.003)discard;
 pixel=vec4(mix(vec3(.21,.247,.241),vec3(.745,.785,.766),night),a);
}
