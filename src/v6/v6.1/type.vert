#version 330
in vec2 pos,texcoord,interval;
in float role;
uniform vec2 origin,translation;
uniform float time,ghost,scale,zhScale;
out vec2 uv,ab;
out float part;
void main(){
    bool lower=role==2.||role==4.;
    vec2 p=pos*(lower?zhScale:scale)+(lower?translation:origin);
    float life=time-interval.x;
    if((role==0.||role==7.) && ghost<.5 && life>=0. && time<interval.y)
        p.y-=1.7*exp(-life*33.);
    uv=texcoord;ab=interval;part=role;
    gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);
}
