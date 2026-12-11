#version 330
in vec3 pos,normal;
in float material,key;
uniform mat4 camera,sun;
uniform float keys[25],lights[25];
out float keyLamp;
out vec3 N,P,lightspace;
out float strike;
flat out int mat;
void main(){
    vec3 p=pos;N=normal;mat=int(material+.5);strike=0.;keyLamp=0.;
    if(key>=-.1){
        keyLamp=lights[int(key+.3)];strike=keys[int(key+.3)];bool black=(mat==4||mat==6);
        float a=strike*(black?.215:.165);mat2 rot=mat2(cos(a),sin(a),-sin(a),cos(a));
        vec2 h=vec2(black?.335:.247,.005);p.yz=h+rot*(p.yz-h);N.yz=rot*N.yz;
    }
    P=p;lightspace=(sun*vec4(p,1.)).xyz*.5+.5;gl_Position=camera*vec4(p,1.);
}
