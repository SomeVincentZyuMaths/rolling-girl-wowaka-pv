#version 330
in vec2 st;
uniform sampler2D field,softened;
uniform vec2 reading;
uniform float dark,voice;
out vec4 pixel;
void main(){
    vec4 h=texture(field,st),b=texture(softened,st);
    float trim=max(h.a,smoothstep(.12,.84,b.a)*.92);
    vec3 color=mix(h.rgb,b.rgb,clamp(trim,0.,1.));
    // A gently lit reading plane leaves the sides free for the passing silhouette.
    vec2 r=(st-reading)/vec2(.34,.205);
    float light=exp(-dot(r,r)*1.65)*voice;
    color=mix(color,mix(vec3(.94),vec3(.072,.077,.080),dark),light*.79);
    pixel=vec4(color,1.);
}
