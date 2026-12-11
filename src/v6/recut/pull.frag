#version 330
in vec2 st;
uniform sampler2D picture;
uniform float release;
out vec4 pixel;
void main(){
    vec3 c=texture(picture,vec2(st.x,1.-st.y)).rgb;
    pixel=vec4(mix(c,vec3(.941,.941,.937),release),1.);
}
