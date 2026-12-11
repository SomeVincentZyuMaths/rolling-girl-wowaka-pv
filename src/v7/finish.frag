#version 330
in vec2 st;
uniform sampler2D picture,stock;
uniform float time,fade;
uniform vec2 size;
out vec4 pixel;
void main(){
    vec2 p=vec2(st.x,1.-st.y); // CPU receives GL's bottom row first.
    vec3 c=texture(picture,p).rgb;
    vec2 px=p*size;
    vec4 n=texture(stock,px/256.);
    float k=floor(time*12.);
    float g=texture(stock,(px+vec2(mod(k*37.,253.),mod(k*73.,251.)))/256.).r-.5;
    c+=(n.g-.50)*.025+g*.030+(n.r-.5)*.012;
    c=mix(c,vec3(.941),fade);
    pixel=vec4(c,1.);
}
