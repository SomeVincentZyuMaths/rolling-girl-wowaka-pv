#version 330
out vec2 uv;
uniform vec2 center,size;
uniform float angle;
void main(){
    vec2 corners[6]=vec2[6](vec2(0,0),vec2(1,0),vec2(1,1),vec2(0,0),vec2(1,1),vec2(0,1));
    uv=corners[gl_VertexID];vec2 v=(uv-.5)*size;
    float c=cos(angle),s=sin(angle);v=mat2(c,s,-s,c)*v+center;
    gl_Position=vec4(v.x/640.-1.,1.-v.y/360.,0.,1.);
}
