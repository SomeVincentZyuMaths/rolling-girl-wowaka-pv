#version 330
in vec2 st;
uniform sampler2D stage,stock;
uniform float night,side,press,closeup,impact;
out vec4 pixel;
void main(){
    vec2 pg=vec2(st.x,1.-st.y),p=pg*vec2(1280,720);
    vec4 fiber=texture(stock,p/245.0);
    float cloud=texture(stock,p/943.+vec2(.32,.23)).b-.5;
    float rough=(fiber.r-.5)*.025+(fiber.g-.5)*.073+(fiber.a-.5)*.047+cloud*.058;
    vec3 paper=mix(vec3(.944,.944,.940),vec3(.034,.042,.043),night)+rough*mix(.83,.67,night);
    vec3 pigment=mix(vec3(.021,.034,.037),vec3(.947,.950,.942),night);
    float ink=texture(stage,st).r;
    // The fine second impression is local to edges. It is a printing error, not motion blur.
    float off=texture(stage,st+vec2(1.08+.51*impact,-.72)/vec2(1280,720)).r;
    ink+=max(0.,off-ink)*.13;
    float mott=clamp(.27+.94*ink,0.,1.);
    ink+=((fiber.g-.5)*.095+(fiber.a-.5)*.075+cloud*.135)*mott*smoothstep(0.,.07,ink);
    float pin=smoothstep(.79,.98,fiber.r+.14*(fiber.g-.5));
    ink-=ink*pin*(.072+.095*smoothstep(.52,.94,ink));
    float fromType=side<0.?pg.x:1.-pg.x;
    if(abs(side)>.5){
        // Different print pressure across the stock; the reading margin is uninked.
        float rake=(pg.y-.48)*.092+cloud*.066+(fiber.g-.5)*.010;
        float margin=smoothstep(mix(.37,.42,closeup),mix(.67,.735,closeup),fromType+rake);
        ink*=mix(.024,1.,pow(margin,1.27));
    }
    if(night>.5)ink=pow(clamp(ink,0.,1.),.87);
    pixel=vec4(mix(paper,pigment,clamp(ink*press,0.,1.)),1.);
}
