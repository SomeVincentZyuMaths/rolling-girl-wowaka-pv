#version 330
in vec3 pen;in vec4 event;
uniform float time;uniform vec4 edges,travel;uniform vec2 contacts[25];
out vec2 uv,page;flat out float lightOn,live,velocity,isBlack,kind,fade;
void main(){
 int k=int(event.z+.1),pitch=k%12;isBlack=(pitch==1||pitch==3||pitch==6||pitch==8||pitch==10)?1.:0.;
 kind=pen.z;velocity=event.w;float frame=time*60.,age=frame-event.x,left=event.y-frame;
 live=step(-.002,age);float touch=(.82+.18*velocity)*(.44+.56*(1.-smoothstep(2.,10.,min(frame,event.y)-event.x)));
 float release=1.-smoothstep(0.,5.4,-left);lightOn=live*touch*release;
 vec2 key=contacts[k],p;float a=-age/60.,b=left/60.;
 if(kind<.5){
   float dt=mix(max(0.,a),max(max(0.,b),live*.069*release),pen.x);
   float bend=1.-smoothstep(0.,travel.w,dt);
   p=vec2(edges.z+travel.z*dt+(key.x-edges.z)*bend,
          mix(mix(travel.x,travel.y,float(k)/24.),key.y,bend));
   p.y+=pen.y*(1.10+.56*velocity+lightOn*1.60);fade=live>.5?release:1.;
 }else{
   float extent=3.2+1.4*lightOn;
   p=key+vec2(2.*pen.x-1.,pen.y)*extent;fade=lightOn;
 }
 page=p;uv=pen.xy;gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);
}
