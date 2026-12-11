#version 330
in vec2 st;
uniform sampler2D stock;
uniform float dark,time,seed,travel;
out vec4 pixel;
void main(){
    vec2 p=(st-.5)*vec2(1.7778,1.);
    vec2 u=p+vec2(seed*.117,.045*sin(time*.22));
    float cloud=texture(stock,u*.76).b-.50;
    float fold=abs(dot(p,normalize(vec2(.66+.16*sin(seed),1.)))+.35+.065*sin(travel*.32));
    float crease=exp(-fold*8.)*.040+exp(-fold*120.)*.014;
    float vign=clamp(dot(p-vec2(-.10,.12),p-vec2(-.10,.12)),0.,1.3);
    vec3 light=vec3(.950,.950,.947)-vign*.048-crease+cloud*.080;
    vec3 night=vec3(.067,.073,.077)+(.85-vign)*.026+crease*.46+cloud*.049;
    pixel=vec4(mix(light,night,dark),.06);
}
