#version 330
in vec2 corner;in vec4 item;in vec2 value;uniform float clockT;
out vec2 uv,pg;flat out float track,vel,flash,hollow;
const float row[7]=float[7](300.,342.,384.,426.,463.,492.,521.);
void main(){
 int k=int(item.z+.2);track=item.z;vel=value.x;hollow=value.y;float at=item.x,end=item.y,age=clockT-at;
 float head=151.+(at-clockT)*211.,tail=151.+(end-clockT)*211.;
 float y=row[k],x;float m=item.w;
 if(k<4){
   y-=k==0?clamp((m-71.)*.68,-16.2,16.2):k==1?clamp((m-70.)*.99,-16.,16.):k==2?clamp((m-53.)*.88,-16.,16.):clamp((m-40.)*1.14,-16.,16.);
   x=mix(head,max(head+2.3,tail),corner.x);
   y+=corner.y*(1.4+.75*vel);
   flash=age>=-.000001&&clockT<=end+.035?(.46+.54*exp(-max(0.,age)/.072)):0.;
 }else{
   float w=k==4?3.4+2.*vel:k==5?4.8:3.3;
   x=head+(corner.x*2.-1.)*w;
   y+=corner.y*(k==4?3.0+1.7*vel:k==5?4.8:3.8);
   flash=age>=-.000001?exp(-max(0.,age)/.065):0.;
 }
 uv=corner;pg=vec2(x,y);gl_Position=vec4(x/640.-1.,1.-y/360.,0.,1.);
}
