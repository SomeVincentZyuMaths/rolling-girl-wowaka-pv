#version 330
in vec2 uv,ab;
in float part;
uniform sampler2D letters,stock;
uniform vec2 screenSize;
uniform float time,opacity,ghost,night;
out vec4 pixel;
void main(){
    bool active=time>=ab.x && time<ab.y;
    if(ghost>.5 && part>.5)discard;
    vec2 p=gl_FragCoord.xy/screenSize*vec2(1280.,720.);
    vec4 speck=texture(stock,p/227.);
    float alpha,ink;
    vec3 black=vec3(.019,.034,.037),white=vec3(.951,.952,.944);
    vec3 color=mix(black,white,night);
    if(part==7.){
        if(!active)discard;
        float rim=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
        alpha=smoothstep(.001,.014,rim+(speck.g-.5)*.013);
        ink=.97;
    }else if(part==3.||part==4.){
        if(!active)discard;
        if(part==3. && uv.x>.19+.81*clamp((time-ab.x)/max(.008,ab.y-ab.x),0.,1.))discard;
        alpha=.94;ink=1.;
    }else{
        alpha=texture(letters,uv).r;if(alpha<.009)discard;
        if(ghost>.5)ink=.83;
        else if(part==0. && active){color=mix(white,black,night);ink=1.;}
        else if(part>4.)ink=part>5.5?.78:.99;
        else ink=active?1.:ab.x>=0.&&time>=ab.y?.78:(part==0.?.57:.71);
    }
    alpha*=1.-(ghost>.5?.27:part==7.?.083:.044)*smoothstep(.68,.97,speck.r+.13*speck.g);
    pixel=vec4(color,opacity*ink*alpha);
}
