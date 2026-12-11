#version 330
in vec2 uv;
uniform sampler2D keys,holes,chalk,stock;
uniform int kind;
uniform float opacity,night,impact,registration,paperTime,windowSec,duration;
uniform float pitches[36];
uniform vec4 island,foot,previous;
uniform float relief;
uniform vec2 screenSize;
out vec4 pixel;
float readZone(vec2 p,vec4 b){
    vec2 d=abs(p-b.xy)-b.zw;
    return 1.-smoothstep(0.,91.,length(max(d,0.)));
}
void main(){
    vec2 page=vec2(gl_FragCoord.x/screenSize.x,1.-gl_FragCoord.y/screenSize.y)*vec2(1280.,720.);
    vec2 v=uv;
    vec4 tooth=texture(stock,page/239.);
    v+=vec2(tooth.g-.5,tooth.b-.5)*vec2(.0007,.0014);
    float q=0.;
    if(kind==0){
        vec4 key=texture(keys,v);
        int which=int(floor(key.g*255.+.5))-1;
        float held=which>=0 && which<36 ? pitches[clamp(which,0,35)] : 0.;
        float gesture=smoothstep(.47,.95,held)*(.16+.14*impact)*key.b;
        q=key.r+gesture*(1.-key.r)*smoothstep(.13,.85,v.y);
        float ghost=texture(keys,v+vec2(.0039,.0092)*(.78+.64*impact)).r;
        q+=registration*.17*ghost*(1.-q);
    }else if(kind==1){
        vec2 u=vec2((paperTime+(v.x-.5)*windowSec)/duration,v.y);
        float notes=texture(holes,u).r;
        float side=smoothstep(0.,.023,v.y)*(1.-smoothstep(.977,1.,v.y));
        float ledge=exp(-abs(v.y-.030)*440.)+.82*exp(-abs(v.y-.970)*440.);
        float sprocket=1.-smoothstep(.010,.018,length(vec2((fract((paperTime+(v.x-.5)*windowSec)*2.4)-.5)*.16,(v.y-.075))));
        q=notes*(.85+.23*tooth.g)*side+.25*ledge+.28*sprocket;
        q*=smoothstep(0.,.06,v.x)*(1.-smoothstep(.94,1.,v.x));
    }else{
        q=texture(chalk,v).r;
    }
    q*=clamp(1.+(tooth.r-.5)*.14+(tooth.a-.5)*.09,0.,1.10);
    float lift=max(island.z>0.?readZone(page,island):0.,foot.z>0.?readZone(page,foot):0.);
    if(previous.z>0.)lift=max(lift,relief*readZone(page,previous));
    q=clamp(q*opacity*(1.-.91*lift),0.,1.);
    if(q<.003)discard;
    pixel=vec4(mix(vec3(.020,.034,.039),vec3(.944,.944,.934),night),q);
}
