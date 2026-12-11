#version 330
in vec2 page;out vec4 pixel;
uniform sampler2D voice,stock;uniform float clockT,night,origin;uniform vec2 registers;uniform int n;
vec4 sampleAt(int i){if(i<0||i>=n)return vec4(0.);return texelFetch(voice,ivec2(i%1024,i/1024),0);}
float altitude(float m){return 112.-clamp((m-registers.x)/(registers.y-registers.x),-.035,1.035)*58.;}
float seg(vec2 p,vec2 a,vec2 b){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/max(.0001,dot(d,d)),0.,1.));}
void main(){
    float x=page.x-origin,y=page.y;const float cursor=230.,speed=137.,end=435.;
    float soft=smoothstep(-11.,5.,x)*(1.-smoothstep(end-5.,end+12.,x))*smoothstep(27.,40.,y)*(1.-smoothstep(114.,126.,y));
    float field=.66*soft;float grain=(texture(stock,page/245.).g-.5)*.060;
    vec3 base=mix(vec3(.943,.944,.938),vec3(.032,.040,.040),night)+grain;
    vec3 ink=mix(vec3(.033,.052,.050),vec3(.91,.93,.91),night);
    vec3 mint=mix(vec3(.025,.390,.344),vec3(.45,.86,.80),night);
    float guide=0.,trace=0.,tip=0.;
    if(x>=0. && x<=end && y>48. && y<119.){
        for(int m=60;m<=84;m+=6){
            float dy=abs(y-altitude(float(m)));
            float v=(1.-smoothstep(.14,.87,dy))*(m%12==0?.20:.09);
            guide=max(guide,v);
        }
        guide=max(guide,(1.-smoothstep(.10,.84,abs(x-cursor)))*.31*smoothstep(49.,54.,y)*(1.-smoothstep(110.,117.,y)));
        float t=clockT+(x-cursor)/speed;int i=int(floor(t*100.));
        for(int j=i-1;j<=i+1;++j){
            vec4 a=sampleAt(j),b=sampleAt(j+1);float xx=cursor+(float(j)*.01-clockT)*speed;
            if(a.z>.5){float tick=(1.-smoothstep(.14,.88,abs(x-xx)))*(1.-smoothstep(.95,2.6,abs(y-115.)));guide=max(guide,tick*.41);}
            if(a.x<1.)continue;
            vec2 pa=vec2(xx,altitude(a.x));float d=length(vec2(x,y)-pa);
            if(b.x>1. && abs(a.x-b.x)<6.3)d=min(d,seg(vec2(x,y),pa,vec2(xx+speed*.01,altitude(b.x))));
            float w=.90+.70*a.y;float s=1.-smoothstep(w-.23,w+.50,d);
            trace=max(trace,s);
        }
        float past=.63+.35*smoothstep(0.,cursor,x);
        float future=.40*(1.-.70*smoothstep(4.6,5.6,mod(x-cursor,8.)));
        trace*=x<=cursor?past:future;
        vec4 a=sampleAt(int(floor(clockT*100.+.5)));
        if(a.x>0.){
            float dd=length(vec2(x-cursor,y-altitude(a.x)));
            float ring=1.-smoothstep(3.9,4.8,dd);
            guide*=1.-ring;
            tip=1.-smoothstep(2.85,3.8,dd);
        }
    }
    // Composite translucent ink over the same stock; the edge never becomes a panel border.
    float t=max(trace,tip),alpha=field;vec3 prem=base*alpha;
    prem=mix(prem,ink,guide);alpha=guide+alpha*(1.-guide);
    prem=mix(prem,mint,t);alpha=t+alpha*(1.-t);
    if(alpha<.002)discard;pixel=vec4(prem/max(.001,alpha),alpha);
}
