#version 330
in vec3 pos,normal;
in float material,key;
uniform float keys[25];
uniform mat4 camera,sun;
out vec3 N,P,lightspace;
out float strike;
flat out int mat;
void main(){
    vec3 p=pos;N=normal;mat=int(material+.5);strike=0.;
    if(key>=-.1){
        bool hammer=key>24.5;int idx=int(key+.3)-(hammer?25:0);
        strike=keys[idx];bool black=(mat==4||mat==6);
        float theta=strike*(hammer?-.45:(black?.185:.127));
        mat2 rot=mat2(cos(theta),sin(theta),-sin(theta),cos(theta));
        vec2 hinge=hammer?vec2(1.069,.090):vec2(black?.866:.779,-.068);
        p.yz=hinge+rot*(p.yz-hinge);N.yz=rot*N.yz;
    }
    P=p;lightspace=(sun*vec4(p,1.)).xyz*.5+.5;
    gl_Position=camera*vec4(p,1.);
}
