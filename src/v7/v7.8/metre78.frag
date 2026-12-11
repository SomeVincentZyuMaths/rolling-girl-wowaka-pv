#version 330
in vec2 page;out vec4 pixel;
uniform vec4 bounds;uniform float night,opacity,phase;uniform int current;
float boxInk(vec2 q,vec2 halfSize){
 vec2 d=abs(q)-halfSize;
 return 1.-smoothstep(-.43,.52,max(d.x,d.y));
}
void main(){
 vec2 p=page-bounds.xy;float gray=0.,live=0.;
 float attack=1.-smoothstep(.0,.70,phase);
 for(int i=0;i<4;i++){
   vec2 q=p-vec2(10.+16.*float(i),10.);
   // Downbeat is locatable even between pulses: an open square around station one.
   if(i==0)gray=max(gray,.66*(boxInk(q,vec2(6.4))-boxInk(q,vec2(5.3))));
   gray=max(gray,boxInk(q,vec2(3.6,2.1))*.59);
   if(i==current){
      live=max(live,boxInk(q,vec2(3.95,2.8+1.55*attack))*(.76+.23*attack));
      live=max(live,boxInk(q-vec2(0.,7.8),vec2(3.8,.70))*(.64+.30*attack));
   }
 }
 vec3 neutral=mix(vec3(.20,.24,.23),vec3(.75,.80,.77),night);
 vec3 mint=mix(vec3(.095,.56,.48),vec3(.518,.922,.824),night);
 float a=live+gray*(1.-live);
 if(a*opacity<.004)discard;
 pixel=vec4((neutral*gray*(1.-live)+mint*live)/max(a,.001),a*opacity);
}
