#version 330
in vec2 uv,page;
flat in float playing,strength,black,spot,fade;
uniform sampler2D instrument;
uniform float night;
uniform vec4 edges,keyboard;
out vec4 pixel;
void main(){
    if(fade<.005 || page.x>=edges.w)discard;
    vec3 graphite=vec3(.022,.034,.036),chalk=vec3(.951,.952,.944);
    float brightness=1.-night;
    vec2 u=(page-keyboard.xy)/keyboard.zw;
    if(all(greaterThan(u,vec2(0.))) && all(lessThan(u,vec2(1.)))){
        vec4 o=texture(instrument,vec2(u.x,1.-u.y));
        float m=o.r/max(o.a,.003);
        brightness=mix(brightness,mix(1.-m,.984-.80*m,night),smoothstep(.5,.94,o.a));
    }
    vec3 color=mix(chalk,graphite,smoothstep(.33,.67,brightness));
    float a;
    if(spot>.5){
        float d=abs(2.*uv.x-1.)+abs(uv.y);
        a=(1.-smoothstep(.79,1.04,d))*fade;
    }else{
        float line=1.-smoothstep(.68,1.0,abs(uv.y));
        float edge=1.-smoothstep(.06,.20,uv.x);
        float hollow=black>.5?(1.-.48*(1.-smoothstep(.08,.37,abs(uv.y)))*smoothstep(.10,.2,uv.x)):1.;
        a=(.66+.15*strength+.16*edge+.07*playing)*line*hollow*fade;
    }
    a*=1.-smoothstep(edges.w-6.,edges.w,page.x);
    pixel=vec4(color,clamp(a,0.,1.));
}
