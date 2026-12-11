#version 330
in vec2 uv,page;flat in float lightOn,live,velocity,isBlack,kind,fade;
uniform sampler2D instrument;uniform vec4 edges,keyboard;uniform float night,scoreFade;out vec4 pixel;
uniform vec3 spotDay=vec3(.010,.465,.380),spotNight=vec3(.41,.95,.81);
uniform vec3 coreDay=vec3(.016,.57,.46),coreNight=vec3(.80,1.,.91),glint=vec3(.73,1.,.88);
uniform float approachingTint=0.;
void main(){
 if(fade<.002||page.x>=edges.w)discard;
 vec3 chalk=vec3(.949,.951,.940),carbon=vec3(.026,.040,.042);
 float brightness=1.-night;vec2 u=(page-keyboard.xy)/keyboard.zw;
 if(all(greaterThan(u,vec2(0.)))&&all(lessThan(u,vec2(1.)))){
   vec4 o=texture(instrument,vec2(u.x,1.-u.y));float m=o.r/max(o.a,.002);
   brightness=mix(brightness,mix(1.-m,.984-.80*m,night),smoothstep(.5,.94,o.a));
 }
 vec3 neutral=mix(chalk,carbon,smoothstep(.33,.67,brightness));
 vec3 accent=mix(spotDay,spotNight,night);
 float a=0.;vec3 col=neutral;
 if(kind>.5){
   float d=max(abs(2.*uv.x-1.),abs(uv.y));a=(1.-smoothstep(.76,1.,d))*fade;
   col=mix(carbon,glint,1.-smoothstep(.35,.72,d));
 }else{
   col=mix(neutral,accent,approachingTint);
   float cover=1.-smoothstep(.68,1.,abs(uv.y));
   float notch=isBlack*(1.-smoothstep(.08,.40,abs(uv.y)))*smoothstep(.07,.19,uv.x);
   a=(.62+.20*velocity+.14*lightOn)*cover*fade*(1.-.40*notch*(1.-live));
   if(live>.5){
     float core=1.-smoothstep(.19,.50,abs(uv.y));
     col=mix(neutral,mix(accent,mix(coreDay,coreNight,night),core),min(1.,.43+.88*lightOn));
     a=cover*fade;
   }
 }
 pixel=vec4(col,a*scoreFade*(1.-smoothstep(edges.w-4.,edges.w,page.x)));
}
