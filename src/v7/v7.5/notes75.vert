#version 330
in vec2 corner;in vec4 item;in vec2 value;uniform float clockT;uniform vec4 lanes[7];
out vec2 uv,pg;flat out float track,vel,flash,hollow;
void main(){
 int k=int(item.z+.2);vec4 row=lanes[k];track=item.z;vel=value.x;hollow=value.y;
 float age=clockT-item.x,hed=151.+(item.x-clockT)*211.,tail=151.+(item.y-clockT)*211.;
 float y=row.x,x,m=item.w;
 if(k<4){
    float p=k==0?(m-71.)*.68:k==1?(m-70.)*.99:k==2?(m-53.)*.88:(m-40.)*1.14;
    y-=clamp(p,-16.,16.)*row.z;
    x=mix(hed,max(hed+2.3,tail),corner.x);
    y+=corner.y*(1.30+.75*vel)*clamp(.94+row.z*.11,.8,1.55);
    flash=age>=-.000001&&clockT<=item.y+.035?(.46+.54*exp(-max(0.,age)/.072)):0.;
 }else{
    float z=clamp(.90+row.y*.008,.85,1.55);
    x=hed+(corner.x*2.-1.)*(k==4?3.4+2.*vel:k==5?4.8:3.3)*z;
    y+=corner.y*(k==4?3.0+1.7*vel:k==5?4.8:3.8)*z;
    flash=age>=-.000001?exp(-max(0.,age)/.065):0.;
 }
 pg=vec2(x,y);uv=corner;
 gl_Position=row.w<.01?vec4(-3.,-3.,0.,1.):vec4(x/640.-1.,1.-y/360.,0.,1.);
}
