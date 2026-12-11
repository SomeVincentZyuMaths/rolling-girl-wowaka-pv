#version 330
in vec2 pos, texcoord, interval;
in float role;
uniform vec2 anchor, pivot;
uniform vec3 turn;
uniform float distanceZ;
out vec2 uv,ab;
out float part, dist;
void main(){
    vec2 p=pos-pivot;
    float z=distanceZ+p.x*.0092*sin(turn.x)+p.y*.0092*sin(turn.y);
    p*=vec2(cos(turn.x),cos(turn.y));
    float c=cos(turn.z),s=sin(turn.z);
    p=mat2(c,s,-s,c)*p+anchor;
    gl_Position=vec4(p.x*7./640.,-p.y*7./360.,1.00267*z-.12016,z);
    uv=texcoord;ab=interval;part=role;dist=z;
}
