#version 330
in vec2 page;out vec4 pixel;
uniform sampler2D score,stock;uniform float clockT,night,gain,piano;uniform vec2 origin;uniform int n;
uniform vec3 spotDay=vec3(.015,.405,.350),spotNight=vec3(.43,.94,.81);
vec4 at(int i){return i<0||i>=n?vec4(0.):texelFetch(score,ivec2(i%1024,i/1024),0);}
float alt(float m){return 176.-clamp((m-58.)/30.,-.05,1.15)*85.;}
float stroke(float d,float w){return 1.-smoothstep(w-.34,w+.49,d);}
float line(vec2 p,vec2 a,vec2 b){vec2 e=b-a;return length(p-a-e*clamp(dot(p-a,e)/max(dot(e,e),.0001),0.,1.));}
void main(){
 vec2 p=page-origin;float x=p.x,y=p.y;const float cursor=235.,speed=151.,last=544.;
 float soft=smoothstep(-17.,8.,x)*(1.-smoothstep(last-7.,last+11.,x))*smoothstep(33.,55.,y)*(1.-smoothstep(195.,216.,y));
 vec3 paper=mix(vec3(.944,.944,.937),vec3(.035,.043,.042),night)+(texture(stock,page/245.).g-.5)*.056;
 vec3 ink=mix(vec3(.044,.058,.059),vec3(.91,.93,.92),night);
 vec3 aqua=mix(spotDay,spotNight,night);
 float grid=0.,trace=0.,ref=0.,tip=0.;float t=clockT+(x-cursor)/speed;int i=int(floor(t*100.));
 if(x>=0.&&x<=last&&y>72.&&y<192.){
   for(int m=60;m<=88;m+=4)grid=max(grid,stroke(abs(y-alt(float(m))),m%12==0?.42:.21)*(m%12==0?.28:.12));
   grid=max(grid,stroke(abs(x-cursor),.64)*.36);
   for(int j=i-1;j<=i+1;++j){
     vec4 a=at(j),b=at(j+1);float xx=cursor+(float(j)*.01-clockT)*speed;
     float guide=piano>.5?a.w:a.z;
     if(guide>0.&&abs(x-xx)<.9)ref=max(ref,stroke(abs(y-alt(guide)),piano>.5?1.55:.82));
     if(piano>.5||a.x<=0.)continue;
     vec2 v=vec2(xx,alt(a.x));float d=length(p-v);
     if(b.x>0.&&abs(a.x-b.x)<5.7)d=min(d,line(p,v,vec2(xx+speed*.01,alt(b.x))));
     trace=max(trace,stroke(d,1.08+.65*a.y));
   }
   if(piano<.5)ref*=.44*(.48+.52*step(2.35,mod(x+clockT*speed,6.)));
   trace*=x<=cursor?.93:.48;
   vec4 now=at(int(floor(clockT*100.+.5)));float m=piano>.5?now.w:now.x;
   if(m>0.)tip=stroke(length(p-vec2(cursor,alt(m))),3.9);
 }
 float a=.62*soft;vec3 pre=paper*a;
 float graphite=max(grid,ref*(piano>.5?.78:1.));pre=mix(pre,ink,graphite);a=graphite+a*(1.-graphite);
 float green=max(trace,tip);pre=mix(pre,aqua,green);a=green+a*(1.-green);
 if(a*gain<.002)discard;pixel=vec4(pre/max(a,.001),a*gain);
}
