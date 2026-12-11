#version 330
in vec3 vertex, origin;
in float density, special, band;
in vec2 texcoord;
in vec4 action;
uniform vec3 eye, angles;
uniform float time, accent;
uniform float levels[24];
out float tone, depth, kind;
out vec2 uv;
const float F=2.12;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
void main(){
    vec3 p=vertex;
    p.xz=rot(action.z*sin(time*.62+action.x))*p.xz;
    p.xy=rot(action.y*sin(time*.89+action.x)+action.y*.16*accent)*p.xy;
    p.y+=action.w*sin(time*.77+action.x);
    if(special>1.5 && special<2.5)p.y+=texcoord.y*(.016+levels[int(band+.2)]*(.11+.30*accent));
    if(special>2.5)p.y+=.26*exp(-12.*max(0.,time-action.x));
    p+=origin-eye;
    p.xz=rot(angles.x)*p.xz; p.yz=rot(angles.y)*p.yz;p.xy=rot(angles.z)*p.xy;
    gl_Position=vec4(p.x*F/(16./9.),p.y*F,1.00267*p.z-.12016,p.z);
    uv=texcoord; depth=p.z;tone=density;kind=special;
    if(special>2.5)tone*=smoothstep(-.018,.055,time-action.x);
}
