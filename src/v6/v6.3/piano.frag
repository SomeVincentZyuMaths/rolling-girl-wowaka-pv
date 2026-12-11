#version 330
in vec3 N,P,lightspace;
in float strike;
flat in int mat;
uniform sampler2DShadow castMap;
uniform sampler2D stock,rubbing;
out vec4 pixel;
void main(){
    vec3 n=normalize(gl_FrontFacing?N:-N),l=normalize(vec3(-3.,6.,3.5));
    float direct=max(dot(l,n),0.);
    vec3 sh=lightspace;sh.z-=.0016+.0015*(1.-direct);
    vec2 e=1.7/vec2(textureSize(castMap,0));
    float light=.25*(texture(castMap,sh+vec3(e*vec2(-.8,-.5),0.))+
        texture(castMap,sh+vec3(e*vec2(.85,-.6),0.))+texture(castMap,sh+vec3(e*vec2(-.5,.9),0.))+
        texture(castMap,sh+vec3(e*vec2(.6,.7),0.)));
    if(mat==8){
        float a=.24*(1.-light);
        vec2 d=max(abs(P.xz-vec2(0.,-.08))-vec2(1.04,.22),vec2(0.));
        a+=.20*exp(-12.*length(d));
        pixel=vec4(a*.74,a,0.,a);return;
    }
    float val=mat==5?.995:mat==0?.93:mat==1?.77:mat==2?.59:mat==3?.77:
              mat==4?.215:mat==6?.059:mat==9?.62:.32;
    float lum=val*(.64+.36*direct)*(.75+.25*light);
    if(mat==5)lum=.93+.065*direct-.22*strike;
    vec2 plane=abs(n.y)>.68?P.xz:abs(n.x)>.68?P.zy:P.xy;
    float grain=texture(stock,plane*.85).g-.5;
    vec4 graphite=texture(rubbing,plane*.79);
    float ink=clamp(1.-lum+.091*grain+(graphite.a-.5)*.11+(graphite.r-.14)*.066,0.,.979);
    pixel=vec4(ink,0.,0.,1.);
}
