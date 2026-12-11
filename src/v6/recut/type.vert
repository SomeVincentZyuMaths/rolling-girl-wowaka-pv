#version 330
in vec2 pos,texcoord,interval;
in float role;
uniform vec2 origin,translation;
uniform float time,ghost;
out vec2 uv,ab;
out float part;
void main(){
    bool lower=(role>1.5 && role<2.5)||(role>3.5 && role<4.5);
    vec2 p=pos+(lower?translation:origin);
    float life=time-interval.x;
    if(role<.5 && ghost<.5 && life>=0. && time<interval.y)
        p.y-=2.8*exp(-life*29.);
    uv=texcoord;ab=interval;part=role;
    gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);
}
