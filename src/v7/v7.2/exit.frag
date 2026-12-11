#version 330
in vec3 N,P,S;in vec2 UV,extent;flat in int M;
uniform sampler2DShadow shadowMap;uniform sampler2D grain,tooth;out vec4 pixel;
void main(){
 vec3 n=normalize(gl_FrontFacing?N:-N);float nl=max(0.,dot(n,normalize(vec3(-4.8,7.6,-5.3))));
 vec3 q=S;q.z-=.00065+.0011*(1.-nl);float light=0.;vec2 e=2.3/vec2(textureSize(shadowMap,0));
 for(int j=-1;j<=1;++j)for(int k=-1;k<=1;++k)light+=texture(shadowMap,q+vec3(vec2(j,k)*e,0.))/9.;
 float ink;
 if(M==8){ink=(1.-light)*.247*exp(-.12*length(P.xz-vec2(.2,1.4)));}
 else{vec2 atlas=abs(n.y)>.7?P.xz:abs(n.x)>.7?P.zy:P.xy;
 float g=texture(grain,atlas*.54).g-.5,h=texture(tooth,atlas*.37).a-.5;
 float white=M==0?.955:M==1?.89:M==2?.72:.16;
 float edge=min(min(UV.x,1.-UV.x)*extent.x,min(UV.y,1.-UV.y)*extent.y);
 ink=1.-white*(.70+.26*nl+.04*abs(n.y))*(.76+.24*light);
 ink+=.085*(1.-smoothstep(.005,.014+fwidth(edge),edge))+g*.095+h*.10;}
 pixel=vec4(clamp(ink,0.,.92),0,0,1);
}
