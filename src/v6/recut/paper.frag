#version 330
in vec2 st;
uniform sampler2D stock;
uniform vec2 screenSize;
uniform float night,shift;
out vec4 pixel;
void main(){
    vec2 pg=vec2(st.x,1.-st.y);
    vec2 p=pg*vec2(1280.,720.);
    vec4 paper=texture(stock,(p+vec2(shift,.10*shift))/245.);
    float cloud=texture(stock,pg*vec2(1.41,.89)+vec2(shift*.00032,.19)).b-.5;
    float rough=(paper.r-.5)*.020+(paper.g-.5)*.029+(paper.a-.5)*.033+cloud*.042;
    float rim=dot((pg-.48)*vec2(1.,.81),(pg-.48)*vec2(1.,.81));
    vec3 white=vec3(.946,.946,.939)+rough-rim*.020;
    vec3 black=vec3(.046,.054,.057)+rough*.62+cloud*.035+rim*.026;
    pixel=vec4(mix(white,black,night),1.);
}
