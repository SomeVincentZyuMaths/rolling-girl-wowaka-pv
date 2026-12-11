#version 330
in vec2 page;out vec4 pixel;
uniform sampler2D stock;uniform float clockT,night,beat,gain,hit[7];
uniform vec3 rowDay[7],rowNight[7];uniform vec4 lanes[7];
const float G=151.,R=1243.,V=211.;
float stroke(float d,float w){return 1.-smoothstep(w-.26,w+.55,d);}
void main(){
 float x=page.x,y=page.y;int k=-1;
 for(int i=0;i<7;i++)if(lanes[i].w>.012 && abs(y-lanes[i].x)<lanes[i].y){k=i;break;}
 if(k<0)discard;
 vec4 row=lanes[k];float h=row.y,dy=y-row.x,w=hit[k];
 float border=smoothstep(0.,min(3.,max(.4,h*.12)),h-abs(dy));
 float mask=smoothstep(16.,45.,x)*(1.-smoothstep(1247.,1274.,x))*border;
 vec3 paper=mix(vec3(.946,.946,.939),vec3(.032,.041,.041),night)+(texture(stock,page/245.).g-.5)*.059;
 vec3 ink=mix(vec3(.045,.065,.059),vec3(.91,.934,.923),night),accent=mix(rowDay[k],rowNight[k],night);
 float grid=0.,hot=0.,xx=x-G;
 if(x>115. && x<R){
   float tx=clockT+xx/V,d=abs(fract(tx/beat+.5)-.5)*beat*V,down=abs(fract(tx/(beat*4.)+.5)-.5)*beat*4.*V;
   grid=max(stroke(d,.26)*.105,stroke(down,.51)*.235);
   if(k<4){float ys=max(3.,row.z*9.),n=round(dy/ys);
     if(abs(n)<=3.)grid=max(grid,stroke(abs(dy-n*ys),n==0.?.33:.24)*(n==0.?.22:.115));
   }else grid=max(grid,stroke(abs(dy),.31)*.23);
   grid=max(grid*smoothstep(115.,135.,x)*(1.-smoothstep(R-6.,R,x)),stroke(abs(xx),.60)*.42);
   float reach=min(h-1.,9.+h*.34);
   hot=max(stroke(abs(xx),1.08+1.10*w)*(1.-smoothstep(reach*.69,max(1.,reach),abs(dy)))*w,
           exp(-abs(xx)*.105)*exp(-abs(dy)*.22)*w*.46);
 }
 // A small unbroken swatch survives between attacks. Only this row's tab washes in.
 float halfTab=min(12.5,min(h*.68,8.5+h*.045));
 float tab=stroke(max(abs(x-75.)-38.5,abs(dy)-halfTab),0.);
 float spine=stroke(max(abs(x-38.)-1.55,abs(dy)-halfTab),0.);
 float colour=max(hot,max(spine*.98,tab*mix(.085,.46-mix(0.,.11,night),w)));
 float a=.72*mask;vec3 pre=paper*a;pre=mix(pre,ink,grid);a=grid+a*(1.-grid);
 pre=mix(pre,accent,colour);a=colour+a*(1.-colour);
 float opacity=gain*row.w*border;if(a*opacity<.002)discard;
 pixel=vec4(pre/max(.001,a),a*opacity);
}
