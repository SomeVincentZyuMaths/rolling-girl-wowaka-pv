#version 330
in vec2 st;
uniform sampler2D field;
uniform vec2 offset;
out vec4 pixel;
void main(){
    pixel=texture(field,st)*.227027;
    pixel+=(texture(field,st+offset*1.384615)+texture(field,st-offset*1.384615))*.316216;
    pixel+=(texture(field,st+offset*3.230769)+texture(field,st-offset*3.230769))*.070270;
}
