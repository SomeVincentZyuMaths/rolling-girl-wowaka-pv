#version 330
in vec2 page;out vec4 pixel;
uniform sampler2D stock;uniform float clockT,night,beat,gain,hit[7];
uniform vec3 spotDay=vec3(.016,.395,.330),spotNight=vec3(.46,.92,.79);
const float G=151.,R=1243.,V=211.;
const float mid[7]=float[7](300.,342.,384.,426.,463.,492.,521.);
float stroke(float d,float w){return 1.-smoothstep(w-.28,w+.53,d);}
void main(){
 float x=page.x,y=page.y;
 float mask=smoothstep(16.,45.,x)*(1.-smoothstep(1247.,1274.,x))*smoothstep(263.,287.,y)*(1.-smoothstep(535.,556.,y));
 vec3 paper=mix(vec3(.946,.946,.939),vec3(.032,.041,.041),night)+(texture(stock,page/245.).g-.5)*.059;
 vec3 ink=mix(vec3(.045,.065,.059),vec3(.91,.934,.923),night),aqua=mix(spotDay,spotNight,night);
 float grid=0.,hot=0.,xx=x-G;int k=0;float best=1e5;
 for(int i=0;i<7;++i)if(abs(y-mid[i])<best){best=abs(y-mid[i]);k=i;}
 float dy=y-mid[k];float w=hit[k];
 if(x>115. && x<R && y>282. && y<536.){
   float tx=clockT+xx/V;float d=abs(fract(tx/beat+.5)-.5)*beat*V;
   float down=abs(fract(tx/(beat*4.)+.5)-.5)*beat*4.*V;
   grid=max(stroke(d,.26)*.105,stroke(down,.51)*.235);
   if(k<4){for(int z=-1;z<=1;++z)grid=max(grid,stroke(abs(dy-float(z)*12.),.22)*(z==0?.19:.11));}
   else grid=max(grid,stroke(abs(dy),.31)*.235);
   grid*=smoothstep(115.,135.,x)*(1.-smoothstep(R-6.,R,x));
   grid=max(grid,stroke(abs(xx),.58)*.46);
   hot=max(stroke(abs(xx),1.1+1.05*w)*(1.-smoothstep(8.,14.,abs(dy)))*w,
           exp(-abs(xx)*.105)*exp(-abs(dy)*.27)*w*.46);
   if(k>=4 && abs(xx)<7. && abs(dy)<5.){
     float d=k==4?max(abs(xx)-3.4,abs(dy)-2.65):k==5?max(abs(abs(xx+dy*.43)-2.)-.59,abs(dy)-3.6):max(min(abs(xx+dy*.8),abs(xx-dy*.8))-.52,abs(dy)-3.2);
     hot=max(hot,stroke(d,0.)*w);
   }
 }
 // The printed tab and a short slice of the needle belong only to this instrument.
 float tab=stroke(max(abs(x-75.)-39.,abs(dy)-9.3),0.);
 hot=max(hot,tab*w*.92);
 float a=.76*mask;vec3 prem=paper*a;prem=mix(prem,ink,grid);a=grid+a*(1.-grid);
 prem=mix(prem,aqua,hot);a=hot+a*(1.-hot);
 if(a*gain<.002)discard;pixel=vec4(prem/max(.001,a),a*gain);
}
