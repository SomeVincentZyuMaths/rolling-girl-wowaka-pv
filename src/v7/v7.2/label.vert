#version 330
in vec2 pos,coord;in vec3 style;out vec2 uv;out vec3 s;
void main(){uv=coord;s=style;gl_Position=vec4(pos.x/640.-1.,1.-pos.y/360.,0.,1.);}
