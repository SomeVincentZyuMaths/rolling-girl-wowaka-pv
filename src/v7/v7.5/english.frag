#version 330
in vec2 page;uniform vec4 bounds;uniform sampler2D glyphs;uniform float rows,which,night,opacity;
uniform vec2 hot[8];out vec4 pixel;
void main(){
 vec2 q=page-bounds.xy;float g=texture(glyphs,vec2(q.x/bounds.z,(which+q.y/bounds.w)/rows)).r;
 float active=0.;
 for(int i=0;i<8;i++){vec2 h=hot[i];active=max(active,smoothstep(h.x-1.6,h.x-.6,q.x)*(1.-smoothstep(h.y+.65,h.y+1.65,q.x)));}
 float back=active*smoothstep(2.,3.1,q.y)*(1.-smoothstep(26.3,27.2,q.y))*mix(.42,.22,night);
 float line=active*smoothstep(27.,27.8,q.y)*(1.-smoothstep(29.,29.9,q.y));
 vec3 mint=mix(vec3(.224,.773,.694),vec3(.518,.922,.824),night);
 vec3 letters=mix(mix(vec3(.21,.247,.241),vec3(.745,.785,.766),night),
                  mix(vec3(.031,.234,.194),vec3(.718,.985,.888),night),active);
 vec3 pre=mint*back;float a=back;
 pre=mix(pre,mint,line);a=line+a*(1.-line);
 pre=mix(pre,letters,g);a=g+a*(1.-g);
 if(a*opacity<.002)discard;
 pixel=vec4(pre/max(a,.001),a*opacity);
}
