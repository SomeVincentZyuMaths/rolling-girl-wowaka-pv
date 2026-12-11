#version 330
in vec3 world,normal;
flat in int material;
uniform vec3 eye,paint[25];
uniform float gloss[25],night;
uniform int rail;
uniform mat4 sun;
uniform sampler2D shadow,grain;
out vec4 result;
float ellipse(vec2 d,vec2 r){return exp(-dot(d/r,d/r));}
float visibility(vec3 p,float nl){
    vec4 proj=sun*vec4(p,1.);vec3 u=proj.xyz/proj.w*.5+.5;
    if(min(u.x,u.y)<.002||max(u.x,u.y)>.998||u.z>1.)return 1.;
    vec2 px=1./vec2(textureSize(shadow,0));float bias=.00048+.0011*(1.-abs(nl)),sum=0.;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        float dep=texture(shadow,u.xy+vec2(i,j)*px*1.65).r;
        sum+=smoothstep(-.00043,.00043,dep+bias-u.z);
    }return sum/9.;
}
void main(){
    int m=material;vec3 v=normalize(eye-world),n=normalize(normal);
    if(dot(n,v)<0.)n=-n;
    vec3 light=normalize(vec3(2.25,3.73,-1.70));float nd=dot(n,light);
    float vis=visibility(world,nd);
    if(m==0){
        float ao=0.;
        if(rail==0){
            vec2 x=world.xz;
            ao=.21*ellipse(x-vec2(-.04,-.42),vec2(1.04,1.42))+.12*ellipse(x-vec2(.01,.936),vec2(.53,.36));
            ao+=.35*(ellipse(x-vec2(-.682,.383),vec2(.09,.10))+ellipse(x-vec2(.682,.383),vec2(.09,.10))+ellipse(x-vec2(-.42,-1.41),vec2(.10,.11)));
        }
        float stage=mix(.942,.050,night);
        float tone=stage-(1.-vis)*mix(.165,.024,night)-ao*mix(.35,.08,night);
        result=vec4(vec3(tone),1.);return;
    }
    float tx=texture(grain,(world.xy*2.7+world.zx*1.31)).g-.5;
    float facing=abs(dot(n,v)),edge=pow(1.-facing,2.45);vec3 col=paint[m];
    if((m>=11 && m<=20)||m==24){
        // Inked paper is matte. Keep the drawn profile luminous even on the black stage.
        float face=.75+.24*smoothstep(-.4,.75,nd)+.035*edge;
        col*=face*mix(.96,1.,vis);
        if(m>=18)col*=mix(1.,1.13,night);
        col+=vec3(tx*.014);
    }else{
        float lam=.71+.25*smoothstep(-.33,.79,nd)+.055*max(n.y,0.);
        float g=gloss[m];vec3 r=reflect(-v,n);
        float strip=exp(-pow((dot(r,normalize(vec3(-.33,.83,.46)))-.79)/.10,2.));
        float strip2=exp(-pow((dot(r,normalize(vec3(.67,.51,-.63)))-.92)/.066,2.));
        float dark=(m==1||m==2||m==4||m==10)?1.:0.;
        col=col*lam*mix(.73,1.,vis)+vec3(g*((.018+.090*dark)*strip+.051*strip2+.056*edge));
        col+=vec3(night*(.013+.090*edge)*(.40+.60*dark)+tx*.012);
        if(m==3)col*=mix(1.,.91,night);
    }
    result=vec4(clamp(col,0.,1.),1.);
}
