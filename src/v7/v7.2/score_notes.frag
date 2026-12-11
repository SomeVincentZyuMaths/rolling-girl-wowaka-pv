#version 330
in vec2 uv,pg;flat in float track,vel,flash,hollow;uniform float night,gain;out vec4 pixel;
uniform vec3 spotDay=vec3(.005,.464,.381),spotNight=vec3(.47,1.,.839);
void main(){
 if(pg.x<118.||pg.x>=1243.)discard;
 vec3 ink=mix(vec3(.045,.060,.058),vec3(.895,.916,.900),night);
 vec3 accent=mix(spotDay,spotNight,night);
 float edge=abs(uv.y),dx=2.*uv.x-1.,a=1.;
 if(track<3.5){a=1.-smoothstep(.61,1.,edge);if(track>1.5&&track<2.5)a*=.85;if(hollow>.5)a*=.42+.58*smoothstep(.20,.59,edge);}
 else if(track<4.5)a=1.-smoothstep(.74,1.,max(abs(dx),edge));
 else if(track<5.5){float d=abs(abs(dx+.42*uv.y)-.44);a=1.-smoothstep(.16,.39,d);}
 else {float d=min(abs(dx-.80*uv.y),abs(dx+.80*uv.y));a=1.-smoothstep(.17,.47,d);}
 float hist=mix(.27,1.,smoothstep(118.,150.,pg.x));
 a*=gain*hist*(.68+.26*vel)*(1.-smoothstep(1237.,1243.,pg.x));
 pixel=vec4(mix(ink,accent,min(1.,flash*1.35)),min(1.,a*(1.+.33*flash)));
}
