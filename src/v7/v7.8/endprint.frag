#version 330
in vec2 st;out vec4 pixel;
uniform sampler2D picture,stock,credit,lastSet,typePlate;
uniform float clockT,night,firstVoice;uniform vec4 times,openArea;
uniform vec3 spot,fineInk,nightSpot;
void main(){
 vec2 front=vec2(st.x,1.-st.y),size=vec2(1280.,720.),pg=st*size;
 vec3 c=texture(picture,front).rgb;
 if(clockT<firstVoice){
    vec2 uv=(pg-openArea.xy)/openArea.zw;
    if(all(greaterThanEqual(uv,vec2(0.)))&&all(lessThanEqual(uv,vec2(1.)))){
       // A single impression for the whole prelude. Finish lifting the type just
       // before the first Japanese glyphs enter, not at a background camera cut.
       float a=mix(.5,1.,smoothstep(0.,.50,clockT))*(1.-smoothstep(firstVoice-.72,firstVoice-.135,clockT));
       vec3 inks=texture(credit,uv).rgb*a;
       c=mix(c,mix(vec3(.031,.048,.057),vec3(.94,.951,.936),night),inks.r);
       c=mix(c,mix(vec3(.255,.294,.309),vec3(.677,.730,.708),night),inks.g);
       c=mix(c,mix(fineInk,nightSpot,night),inks.b);
    }
 }
 if(clockT>=times.x){
    vec4 g=texture(stock,pg/245.);
    float grain=(g.r-.5)*.017+(g.g-.5)*.031+(g.a-.5)*.015+(texture(stock,pg/951.).b-.5)*.017;
    vec3 paper=mix(vec3(.946,.946,.940),vec3(.041,.049,.048),night)+grain*mix(1.,.68,night);
    float door=.88*texture(lastSet,front).r;
    vec3 blank=mix(paper,mix(vec3(.040,.048,.052),vec3(.825,.857,.835),night),door);
    c=mix(c,blank,smoothstep(times.x,times.y,clockT));
    if(clockT>times.z){
       float delay=pg.y<83.?.0:pg.y<304.?.06:pg.y<480.?.20:pg.y<652.?.37:.46;
       float a=smoothstep(times.z+delay,times.z+delay+.64,clockT);
       vec2 uv=(pg-vec2(0.,(1.-a)*5.))/size;vec3 inks=texture(typePlate,uv).rgb*a;
       c=mix(c,mix(vec3(.031,.048,.057),vec3(.94,.951,.936),night)+grain*.24,inks.r);
       c=mix(c,mix(vec3(.255,.294,.309),vec3(.677,.730,.708),night)+grain*.32,inks.g);
       bool index=uv.y*720.>320. && uv.y*720.<529.;
       c=mix(c,mix(index?fineInk:spot,nightSpot,night)+grain*.25,inks.b);
    }
 }
 pixel=vec4(c,1.);
}
