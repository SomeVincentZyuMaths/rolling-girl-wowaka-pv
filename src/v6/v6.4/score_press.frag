#version 330
in vec2 st;
uniform sampler2D stage,stock,piano,marks;
uniform float night,side,press,impact,smear,bands[96],clockT,beat,beatPhase;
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
    // A continuous press margin instead of three instrument-panel screens.
    float foot=(1.-smoothstep(.756,.853,pg.x))*smoothstep(.746,.832,pg.y);
    ink*=1.-.981*foot;ink=clamp(ink*press,0.,1.);
    if(night>.5)ink=pow(ink,.90);
    if(p.x>=30. && p.x<327. && p.y>593. && p.y<686.){
        const float left=32.,wid=292.,base=675.;float x=p.x-left;
        if(x>=0.&&x<wid){
            float step=wid/96.;int j=int(floor(x/step));
            float dx=abs(mod(x,step)-.5*step)-.5*(step-.53);
            float h=1.5+70.*bands[j];float dy=max(p.y-base,base-h-p.y);
            float cover=1.-smoothstep(-.38,.44,max(dx,dy));
            ink=mix(ink,.86+.12*bands[j],cover);
            ink=mix(ink,.45,1.-smoothstep(.28,1.,abs(p.y-678.6)));
        }
    }
    if(p.x>516. && p.x<982. && p.y>580. && p.y<688.){
        float mask=smoothstep(516.,568.,p.x)*(1.-smoothstep(964.,982.,p.x));
        float lane=(682.-p.y)/((682.-585.)/24.);
        float l=clamp(floor(lane+.5),0.,24.);
        float dl=abs(p.y-(682.-l*((682.-585.)/24.)));
        float major=mod(l,12.)==0.?1.:mod(l,12.)==7.?.64:0.;
        float horizontal=(1.-smoothstep(.10,.83,dl))*mix(.048,.245,major);
        float timeAt=clockT+(p.x-570.)/177.-beatPhase;
        float dist=abs(fract(timeAt/beat+.5)-.5)*beat*177.;
        float bar=abs(fract(timeAt/(beat*4.)+.5)-.5)*beat*4.*177.;
        float v=(1.-smoothstep(.08,.70,dist))*.10+(1.-smoothstep(.13,.88,bar))*.13;
        v*=smoothstep(582.,588.,p.y)*(1.-smoothstep(679.,685.,p.y));
        ink+=max(horizontal,v)*mask*(1.-ink);
    }
    vec2 unit=(p-vec2(322.,549.))/vec2(224.,158.);
    if(all(greaterThan(unit,vec2(0.)))&&all(lessThan(unit,vec2(1.)))){
        vec4 obj=texture(piano,vec2(unit.x,1.-unit.y));float m=obj.r/max(.004,obj.a),g=clamp(obj.g/max(.004,obj.a),0.,1.);
        float pin=mix(m,(.984-.80*m)*(1.-g),night);vec2 rim=min(unit,1.-unit);
        float cov=obj.a*(obj.a>.70?1.:smoothstep(.008,.14,min(rim.x,rim.y)));
        ink=mix(ink,clamp(pin,0.,1.),cov);
    }
    if(p.x<1020.&&p.y>548.&&p.y<712.){
        float type=texture(marks,vec2(p.x/1020.,(p.y-548.)/164.)).r;
        ink=mix(ink,.72,type*.92);
    }
    pixel=vec4(mix(paper,pigment,clamp(ink,0.,1.)),1.);
}
