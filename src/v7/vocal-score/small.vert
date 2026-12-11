#version 330
in vec2 pos,coord;in float tone;out vec2 uv;out float ink;
void main(){uv=coord;ink=tone;gl_Position=vec4(pos.x/640.-1.,1.-pos.y/360.,0.,1.);}
