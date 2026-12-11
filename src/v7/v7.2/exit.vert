#version 330
in vec3 pos,normal;in vec2 uv,dims;in float material,part;
uniform mat4 camera,sun;uniform float fold[7];
out vec3 N,P,S;out vec2 UV,extent;flat out int M;
void main(){
 vec3 p=pos,n=normal;int i=int(round(part));
 if(i>0 && i<7){float a=fold[i-1],c=cos(a),s=sin(a);vec2 h=vec2(1.83-.29*float(i-1),.29+.505*float(i-1));
 mat2 r=mat2(c,-s,s,c);p.yz=h+r*(p.yz-h);n.yz=r*n.yz;}
 if(i==7){float a=fold[6];mat2 r=mat2(cos(a),-sin(a),sin(a),cos(a));vec2 h=vec2(-1.00,-.32);
 p.xz=h+r*(p.xz-h);n.xz=r*n.xz;}
 P=p;N=n;UV=uv;extent=dims;M=int(material+.1);S=(sun*vec4(p,1.)).xyz*.5+.5;gl_Position=camera*vec4(p,1.);
}
