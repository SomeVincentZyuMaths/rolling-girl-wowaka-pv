#version 330
in vec3 pos, normal;
in vec2 coord, extent;
in float material;
uniform mat4 camera,sun;
out vec3 world,n,lightspace;
out vec2 uv,faceSize;
flat out int mat;
void main(){
    world=pos;n=normal;uv=coord;faceSize=extent;mat=int(material+.5);
    lightspace=(sun*vec4(pos,1.)).xyz*.5+.5;
    gl_Position=camera*vec4(pos,1.);
}
