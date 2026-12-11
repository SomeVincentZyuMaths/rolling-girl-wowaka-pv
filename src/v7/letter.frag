#version 330
in vec2 uv,ab;
in float part,dist;
uniform sampler2D cast;
uniform float time,dark,opacity,depart,veil;
uniform vec2 frameSize,reading;
out vec4 pixel;
void main(){
    bool on=(time>=ab.x && time<ab.y);
    bool sung=ab.x>=0. && time>=ab.y;
    float q,coverage;
    if(part>2.5 && part<4.5){
        if(!on)discard;
        if(part<3.5 && uv.x>.13+.87*clamp((time-ab.x)/max(.008,ab.y-ab.x),0.,1.))discard;
        coverage=1.;q=.98;
    }else{
        float def=max(1.-smoothstep(.35,5.9,dist),veil*(.36+.46*depart));
        vec2 dx=dFdx(uv)*(1.0+7.5*def)*def,dy=dFdy(uv)*(1.0+7.5*def)*def;
        float bias=1.85*def;
        coverage=texture(cast,uv,bias).r*.22;
        coverage+=(texture(cast,uv+dx,bias).r+texture(cast,uv-dx,bias).r+texture(cast,uv+dy,bias).r+texture(cast,uv-dy,bias).r)*.125;
        coverage+=(texture(cast,uv+.67*(dx+dy),bias).r+texture(cast,uv-.67*(dx+dy),bias).r+
                   texture(cast,uv+.67*(dx-dy),bias).r+texture(cast,uv-.67*(dx-dy),bias).r)*.07;
        if(coverage<.006)discard;
        q=part>4.5 ? .91 : on ? 1. : (part<.5 ? (sung?.73:.55) : (sung?.71:.58));
    }
    vec3 color=mix(mix(vec3(.941),vec3(.017,.030,.035),q),
                   mix(vec3(.069,.074,.078),vec3(.955,.954,.945),q),dark);
    vec2 r=(gl_FragCoord.xy/frameSize-reading)/vec2(.40,.235);
    float paper=1.-veil*(.34+.65*(1.-smoothstep(.19,1.2,length(r))));
    pixel=vec4(color,coverage*opacity*paper*(1.-.19*depart));
}
