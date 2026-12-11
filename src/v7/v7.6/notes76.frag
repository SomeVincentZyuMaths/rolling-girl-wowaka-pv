#version 330
in vec2 uv,pg;flat in float track,vel,flash,hollow;uniform float night,gain;
uniform vec3 rowDay[7],rowNight[7];uniform vec4 lanes[7];out vec4 pixel;
void main(){
 int k=int(track+.2);vec4 row=lanes[k];
 if(pg.x<118.||pg.x>=1243.||abs(pg.y-row.x)>row.y-.5)discard;
 vec3 ink=mix(vec3(.065,.075,.072),vec3(.81,.83,.815),night),accent=mix(rowDay[k],rowNight[k],night);
 float edge=abs(uv.y),dx=2.*uv.x-1.,a=1.;
 if(k<4){a=1.-smoothstep(.61,1.,edge);if(k==2)a*=.90;if(hollow>.5)a*=.42+.58*smoothstep(.20,.59,edge);}
 else if(k==4)a=1.-smoothstep(.74,1.,max(abs(dx),edge));
 else if(k==5)a=1.-smoothstep(.16,.39,abs(abs(dx+.42*uv.y)-.44));
 else a=1.-smoothstep(.17,.47,min(abs(dx-.80*uv.y),abs(dx+.80*uv.y)));
 float strike=min(1.,flash*1.36);
 vec3 pigment=mix(ink,accent,mix(.55,1.,strike));
 // Future notes are still readable; a fresh onset gains chroma, density, and the playhead.
 a*=gain*row.w*mix(.27,1.,smoothstep(118.,150.,pg.x))*(.66+.26*vel)*(1.-smoothstep(1237.,1243.,pg.x));
 pixel=vec4(pigment,min(1.,a*(1.+.44*strike)));
}
