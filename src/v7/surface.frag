#version 330
in float tone, depth, kind;
in vec2 uv;
uniform float dark;
uniform sampler2D stock;
out vec4 pixel;
vec3 grey(float q){
    return mix(mix(vec3(.941),vec3(.020,.035,.039),q),
               mix(vec3(.055,.062,.065),vec3(.940,.938,.931),q),dark);
}
void main(){
    if(kind>2.5 && tone<.012)discard;
    if(kind>.5 && kind<1.5){
        float a=exp(-4.5*dot(uv,uv))*(1.-smoothstep(.76,1.,length(uv)))*tone;
        if(a<.006)discard;
        pixel=vec4(grey(.6),a);return;
    }
    float fibres=texture(stock,uv*.79).g-.50;
    float fleck=texture(stock,uv*3.7).r-.5;
    float haze=mix(.022,.52,smoothstep(5.,25.,depth));
    float q=clamp(tone*(1.-haze)+fibres*.064+fleck*.026,.0,1.);
    float coc=clamp(.075+1.25*(1.-smoothstep(.55,3.7,depth))+.44*smoothstep(7.,27.,depth),0.,1.);
    pixel=vec4(grey(q),coc);
}
