#version 330
in vec3 N,P,lightspace;
in float strike;
flat in int mat;
uniform sampler2DShadow castMap;
uniform sampler2D stock,rubbing;
out vec4 pixel;
void main(){
    vec3 n=normalize(gl_FrontFacing?N:-N);float sun=max(dot(n,normalize(vec3(-3.,6.,3.5))),0.);
    vec3 s=lightspace;s.z-=.00125+.00145*(1.-sun);
    vec2 e=1.5/vec2(textureSize(castMap,0));
    float light=.25*(texture(castMap,s+vec3(e*vec2(-.8,-.5),0.))+texture(castMap,s+vec3(e*vec2(.8,-.6),0.))+
                     texture(castMap,s+vec3(e*vec2(-.5,.9),0.))+texture(castMap,s+vec3(e*vec2(.6,.7),0.)));
    if(mat==8){
        vec2 edge=max(abs(P.xz)-vec2(.95,.47),vec2(0.));
        float a=.28*(1.-light)+.18*exp(-17.*length(edge));
        pixel=vec4(.72*a,a,0.,a);return;
    }
    float v=mat==5?.996:mat==0?.973:mat==1?.80:mat==2?.53:mat==3?.72:mat==4?.218:mat==6?.045:mat==9?.57:.33;
    float bright=v*(.61+.34*sun+.045*n.y)*(.77+.23*light);
    if(mat==5)bright=.962-.43*strike-.063*(1.-light);
    if(mat==4||mat==6)bright+=strike*.205;
    vec2 q=abs(n.y)>.62?P.xz:abs(n.x)>.64?P.zy:P.xy;
    vec4 gr=texture(rubbing,q*.71);float tooth=texture(stock,q*.84).g-.5;
    float ink=1.-bright+(gr.a-.5)*.080+(gr.r-.14)*.045+tooth*.080;
    pixel=vec4(clamp(ink,.009,.979),0.,0.,1.);
}
