#version 330
in vec2 st;
uniform sampler2D stage,stock,piano;
uniform float night,side,press,impact,smear,bands[24];
uniform vec2 axis;
out vec4 pixel;
void main(){
    vec2 pg=vec2(st.x,1.-st.y),p=pg*vec2(1280.,720.);
    vec4 fiber=texture(stock,p/245.);
    float cloud=texture(stock,p/943.+vec2(.32,.23)).b-.5;
    float rough=(fiber.r-.5)*.024+(fiber.g-.5)*.068+(fiber.a-.5)*.044+cloud*.055;
    vec3 paper=mix(vec3(.944,.944,.941),vec3(.031,.038,.039),night)+rough*mix(.86,.64,night);
    vec3 pigment=mix(vec3(.021,.035,.037),vec3(.946,.949,.944),night);
    float ink=texture(stage,st).r;
    // Partial rotary exposure only on the rotating plate. All three baselines and
    // the little action remain optically sharp, as does the actual end aperture.
    vec2 radi=(st-axis)*vec2(1.77778,1.),ds=vec2(-radi.y/1.77778,radi.x)*smear;
    ink=.56*ink+.22*(texture(stage,st+ds*.52).r+texture(stage,st-ds*.52).r);
    float off=texture(stage,st+vec2(1.10+.34*impact,-.60)/vec2(1280.,720.)).r;
    ink+=max(0.,off-ink)*.095;
    ink+=((fiber.g-.5)*.085+(fiber.a-.5)*.067+cloud*.115)*smoothstep(.0,.40,ink);
    ink-=ink*smoothstep(.79,.98,fiber.r+.14*(fiber.g-.5))*.082;
    float fromType=side<0.?pg.x:1.-pg.x;
    if(abs(side)>.5){
        float rake=(pg.y-.48)*.070+cloud*.049+(fiber.g-.5)*.008;
        float line=smoothstep(.12,.28,pg.y)*(1.-smoothstep(.72,.86,pg.y));
        float margin=smoothstep(mix(.351,.428,line),mix(.690,.749,line),fromType+rake);
        ink*=mix(.019,1.,pow(margin,1.23));
    }
    // A locally unprinted foot margin. No opaque video inset or rectangular HUD.
    float foot=(1.-smoothstep(.252,.414,pg.x)) * smoothstep(.697,.872,pg.y);
    ink*=1.-.975*foot;
    ink=clamp(ink*press,0.,1.);
    if(night>.5)ink=pow(ink,.90);
    vec2 unit=(p-vec2(39.,547.))/vec2(222.,166.);
    if(all(greaterThan(unit,vec2(0.))) && all(lessThan(unit,vec2(1.)))){
        vec4 obj=texture(piano,vec2(unit.x,1.-unit.y));
        float material=obj.r/max(.004,obj.a);
        // The ink changes polarity on the walls. Under its own small lamp the
        // instrument keeps physical dark sharps and light naturals on black stock.
        float ground=clamp(obj.g/max(.004,obj.a),0.,1.);
        float pin=mix(material,(.976-.765*material)*(1.-ground),night);
        vec2 rim=min(unit,1.-unit);
        float cov=obj.a*(obj.a>.70?1.:smoothstep(.008,.12,min(rim.x,rim.y)));
        ink=mix(ink,clamp(pin,0.,1.),cov);
    }
    if(p.x>254. && p.x<393. && p.y>629. && p.y<681.){
        // Twenty-four individually driven bars in four little quires of six.
        float x=p.x-257.;float group=floor(x/33.7);float xx=x-group*33.7;
        float cell=floor(xx/5.05);int index=int(group*6.+cell);
        if(x>=0. && group<4. && cell<6. && index>=0 && index<24){
            float dx=abs(xx-(cell+.5)*5.05)-1.64;
            float h=1.25+36.*bands[index];
            float dy=max(p.y-672.,672.-h-p.y);
            float cov=1.-smoothstep(-.42,.54,max(dx,dy));
            ink=mix(ink,.81+.13*bands[index],cov);
        }
        if(x>=0. && x<131.8){
            float base=1.-smoothstep(.19,1.02,abs(p.y-675.));
            ink=mix(ink,.40,base);
            float tick=(1.-smoothstep(.22,1.,abs(xx-.9)))*(1.-smoothstep(.55,1.55,abs(p.y-677.2)));
            ink=mix(ink,.52,tick);
        }
    }
    pixel=vec4(mix(paper,pigment,clamp(ink,0.,1.)),1.);
}
