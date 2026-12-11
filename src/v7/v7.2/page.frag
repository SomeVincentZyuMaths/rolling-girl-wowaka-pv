#version 330
in vec2 st;
uniform sampler2D stage,stock,piano,marks;
uniform float night,side,press,impact,smear,bands[152],clockT,beat,beatPhase;
uniform vec2 axis,barSpec;
uniform vec4 edges,keyboard,travel; // left/split/gate/right; viewport; low/high/speed/lead
uniform sampler2D lastSet;
uniform float coda,scoreFade,inlayGain=0.;
uniform vec3 capDay=vec3(.026,.47,.402),capNight=vec3(.026,.47,.402);
uniform vec3 sharpDay=vec3(.37,.92,.78),sharpNight=vec3(.37,.92,.78);
out vec4 pixel;

float cover(float x, float pixelWidth, float lo, float hi){
    return clamp((min(x+pixelWidth*.5,hi)-max(x-pixelWidth*.5,lo))/pixelWidth,0.,1.);
}
void main(){
    vec2 pg=vec2(st.x,1.-st.y),p=pg*vec2(1280.,720.);
    vec2 footprint=max(fwidth(p),vec2(.001));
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
    // The architecture is a watermark behind the notation. It regains depth after the last note.
    float upper=1.-smoothstep(245.,328.,p.y);
    float safe=abs(side)>.5 ? smoothstep(.11,.90,(side<0.?pg.x:1.-pg.x)) : .75;
    ink*=mix(.10,.22+.22*safe,upper);
    float model=texture(lastSet,st).r;
    float clearing=smoothstep(185.95,187.45,clockT);
    float closingInk=model*mix(.48,.95,clearing);
    ink=mix(ink,closingInk,coda);
    float foot=smoothstep(530.,598.,p.y+cloud*5.);
    ink=clamp(ink*(1.-mix(.97,0.,clearing)*foot)*mix(press,1.,coda),0.,1.);
    float originalInk=ink,keyGlow=0.,accidental=0.,inlay=0.;
    if(p.x>=edges.x-2. && p.x<edges.y+2. && p.y>598. && p.y<681.){
        float stride=(edges.y-edges.x)/float(bands.length());
        int nearest=int(floor((p.x-edges.x)/stride));
        float coverage=0., pigmentMass=0.;
        for(int d=-1;d<=1;++d){
            int j=nearest+d;
            if(j<0 || j>=bands.length())continue;
            float x=edges.x+float(j)*stride;
            float a=cover(p.x,footprint.x,x+.5*barSpec.x,x+stride-.5*barSpec.x)
                   *cover(p.y,footprint.y,barSpec.y-(1.5+70.*bands[j]),barSpec.y);
            coverage+=a; pigmentMass+=a*(.86+.12*bands[j]);
        }
        ink=ink*(1.-coverage)+pigmentMass;
        float rule=cover(p.x,footprint.x,edges.x,edges.y)*cover(p.y,footprint.y,678.25,678.95);
        ink=mix(ink,.46,rule);
    }
    float lo=travel.x,hi=travel.y,speed=travel.z;
    if(p.x>edges.z-54. && p.x<edges.w && p.y>hi-4. && p.y<lo+4.){
        float mask=smoothstep(edges.z-54.,edges.z-2.,p.x)*(1.-smoothstep(edges.w-2.,edges.w,p.x));
        float spacing=(lo-hi)/24.,l=clamp(floor((lo-p.y)/spacing+.5),0.,24.);
        float dl=abs(p.y-(lo-l*spacing));
        float major=mod(l,12.)==0.?1.:mod(l,12.)==7.?.64:0.;
        float horizontal=(1.-smoothstep(.10,.83,dl))*mix(.055,.255,major);
        float timeAt=clockT+(p.x-edges.z)/speed-beatPhase;
        float dist=abs(fract(timeAt/beat+.5)-.5)*beat*speed;
        float bar=abs(fract(timeAt/(beat*4.)+.5)-.5)*beat*4.*speed;
        float v=(1.-smoothstep(.08,.70,dist))*.11+(1.-smoothstep(.13,.88,bar))*.14;
        v*=smoothstep(hi-3.,hi+3.,p.y)*(1.-smoothstep(lo-3.,lo+3.,p.y));
        ink+=max(horizontal,v)*mask*(1.-ink);
    }
    vec2 unit=(p-keyboard.xy)/keyboard.zw;
    if(all(greaterThan(unit,vec2(0.))) && all(lessThan(unit,vec2(1.)))){
        vec4 obj=texture(piano,vec2(unit.x,1.-unit.y));
        float m=obj.r/max(.004,obj.a),g=clamp(obj.g/max(.004,obj.a),0.,1.);
        vec2 rim=min(unit,1.-unit);
        float cov=obj.a*(obj.a>.70?1.:smoothstep(.008,.14,min(rim.x,rim.y)));
        float receiver=g*(1.-smoothstep(.54,.82,obj.a));
        ink=mix(ink,clamp(mix(m,(.984-.80*m)*(1.-receiver),night),0.,1.),cov);
        keyGlow=obj.b;accidental=keyGlow>.008?clamp(obj.g/max(keyGlow,.001),0.,1.):0.;
        // Subtract the sharp-key lamp; discard the ground's translucent shadow.
        inlay=inlayGain*max(0.,obj.g-obj.b)*smoothstep(.80,.98,obj.a);
    }
    if(p.y>548. && p.y<712.){
        float type=texture(marks,vec2(pg.x,(p.y-548.)/164.)).r;
        ink=mix(ink,.72,type*.92);
    }
    vec3 print=mix(paper,pigment,clamp(ink,0.,1.));
    print=mix(print,mix(capDay,capNight,.26*night)+(fiber.g-.5)*.035,inlay);
    vec3 cap=mix(mix(capDay,capNight,night),mix(sharpDay,sharpNight,night),accidental);
    cap+=((fiber.g-.5)*.055);
    print=mix(print,cap,clamp(keyGlow,0.,1.));
    pixel=vec4(mix(mix(paper,pigment,originalInk),print,scoreFade),1.);
}
