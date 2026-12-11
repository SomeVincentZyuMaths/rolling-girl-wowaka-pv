#version 330
in vec2 st;out vec4 color;
uniform sampler2D scene,depths,grain;
uniform vec2 res;
uniform float night,side,focus,softness;
void main(){
    vec2 dp=1./res;
    float z=texture(depths,st).r,near=.033,far=32.;
    float dist=2.*far*near/(far+near-(z*2.-1.)*(far-near));
    float radius=clamp(abs(1.-focus/max(.05,dist))*softness*3.,0.,3.3)*res.x/1280.;
    vec3 c=texture(scene,st).rgb;
    vec3 aa=(texture(scene,st+dp*vec2(.61,.37)).rgb+texture(scene,st-dp*vec2(.61,.37)).rgb+
             texture(scene,st+dp*vec2(.32,-.61)).rgb+texture(scene,st-dp*vec2(.32,-.61)).rgb)*.25;
    c=mix(c,aa,.53);
    if(radius>.32){
        vec3 b=vec3(0.);for(int i=0;i<8;i++){
           float a=float(i)*2.39996;vec2 off=vec2(cos(a),sin(a))*sqrt((float(i)+.7)/8.);
           b+=texture(scene,st+off*dp*radius).rgb;
        } c=mix(c,b*.125,smoothstep(.32,1.3,radius)*.84);
    }
    vec2 pg=vec2(st.x,1.-st.y)*vec2(1280,720);vec4 paper=texture(grain,(pg+vec2(12.,33.))/211.);
    float field=side<0.?st.x:1.-st.x;
    float edge=.478+(paper.g-.5)*.0011;
    float lift=(1.-smoothstep(edge-.0009,edge+.0009,field))*abs(side);
    vec3 stock=vec3(mix(.941,.043,night));
    c=mix(c,stock,lift);
    c+=vec3((paper.r-.5)*.027+(paper.g-.5)*.022+(paper.a-.5)*.021);
    vec2 rad=(st-.5)*vec2(1.12,.98);c-=dot(rad,rad)*mix(.018,.011,night);
    color=vec4(clamp(c,0.,1.),1.);
}
