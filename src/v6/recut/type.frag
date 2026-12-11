#version 330
in vec2 uv,ab;
in float part;
uniform sampler2D letters,stock;
uniform vec2 screenSize;
uniform float time,opacity,ghost,night;
out vec4 pixel;
void main(){
    if(ghost>.5 && part>.5)discard;
    bool current=time>=ab.x && time<ab.y, sung=ab.x>=0. && time>=ab.y;
    vec4 grain=texture(stock,gl_FragCoord.xy/screenSize*vec2(1280.,720.)/177.);
    float coverage,ink;
    if(part>2.5 && part<4.5){
        if(!current)discard;
        float f=clamp((time-ab.x)/max(.008,ab.y-ab.x),0.,1.);
        if(part<3.5 && uv.x>.21+.79*f)discard;
        coverage=smoothstep(0.,.19,uv.y+(grain.g-.5)*.42)*(1.-smoothstep(.73,1.,uv.y+(grain.g-.5)*.4)); ink=1.;
    }else{
        coverage=texture(letters,uv).r;
        if(coverage<.006)discard;
        ink=part>5.5?.73:part>4.5?.96:current?1.:sung?.78:(part<.5?.58:.66);
    }
    float wear=.016+(ghost>.5?.33:(part>4.5?.083:.045));
    coverage*=1.-wear*smoothstep(.57,.94,grain.r+grain.g*.11);
    if(ghost>.5)ink=.79;
    pixel=vec4(mix(vec3(.017,.030,.033),vec3(.966,.965,.952),night),opacity*coverage*ink);
}
