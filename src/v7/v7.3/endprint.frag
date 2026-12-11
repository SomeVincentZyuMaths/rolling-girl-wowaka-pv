#version 330
in vec2 st;
out vec4 pixel;
uniform sampler2D picture,stock,credit,lastSet,typePlate;
uniform float clockT,night;
uniform vec4 times;

// The base is a two-ink print: only the performance ink has G > R and G > B.
// Change that separation before 4:2:0 packing. Paper, graphite, glyphs and grain
// keep their own tone, including at the edges of antialiased note heads.
vec3 blueInk(vec3 c){
    float lead=c.g-c.r;
    float mask=smoothstep(.018,.065,lead)*smoothstep(.003,.026,c.g-c.b);
    float k=max(0.,lead);
    vec3 blue=vec3(max(0.,c.r-.018*k),
                   c.r+mix(.99,.86,night)*k,
                   min(1.,c.r+mix(1.43,1.22,night)*k));
    return mix(c,blue,mask);
}
void main(){
    vec2 upright=vec2(st.x,1.-st.y),size=vec2(1280.,720.),pg=st*size;
    vec3 c=blueInk(texture(picture,upright).rgb);
    if(clockT<15.){
        float a=smoothstep(5.10,5.55,clockT)*(1.-smoothstep(13.88,14.36,clockT));
        vec2 uv=(pg-vec2(60.,191.))/(vec2(448.,82.)*.82);
        if(all(greaterThanEqual(uv,vec2(0.)))&&all(lessThanEqual(uv,vec2(1.))))
            c=mix(c,mix(vec3(.026,.042,.041),vec3(.943,.944,.938),night),a*texture(credit,uv).r);
    }
    if(clockT>=times.x){
        vec4 g=texture(stock,pg/245.);
        float grain=(g.r-.5)*.017+(g.g-.5)*.031+(g.a-.5)*.015+(texture(stock,pg/951.).b-.5)*.017;
        vec3 paper=vec3(.946,.946,.940)+grain;
        float model=texture(lastSet,upright).r;
        vec3 blank=mix(paper,vec3(.040,.048,.052),.88*model);
        c=mix(c,blank,smoothstep(times.x,times.y,clockT));
        if(clockT>times.z){
            float delay=pg.y<83.?.0:pg.y<304.?.06:pg.y<480.?.20:pg.y<652.?.37:.46;
            float a=smoothstep(times.z+delay,times.z+delay+.64,clockT);
            vec2 uv=(pg-vec2(0.,(1.-a)*5.))/size;
            vec3 inks=texture(typePlate,uv).rgb*a;
            c=mix(c,vec3(.031,.048,.057)+grain*.24,inks.r);
            c=mix(c,vec3(.255,.294,.309)+grain*.32,inks.g);
            c=mix(c,vec3(.012,.453,.624)+grain*.25,inks.b);
        }
    }
    pixel=vec4(c,1.);
}
