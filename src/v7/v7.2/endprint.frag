#version 330
in vec2 st;uniform sampler2D picture,credit,lastSet;uniform float clockT,night;out vec4 pixel;
void main(){
 vec2 upright=vec2(st.x,1.-st.y),page=st*vec2(1280.,720.);
 vec3 c=texture(picture,upright).rgb;
 float drain=smoothstep(187.12,189.23,clockT);
 vec3 white=vec3(.943,.944,.938),ink=vec3(.026,.042,.041);
 float model=texture(lastSet,upright).r;
 c=mix(c,mix(white,ink,.82*model),drain);
 float front=smoothstep(5.10,5.55,clockT)*(1.-smoothstep(13.88,14.36,clockT));
 float back=smoothstep(186.49,187.10,clockT);
 vec2 ori=clockT<20.?vec2(60.,191.):vec2(73.,324.);
 float scale=clockT<20.?.82:1.18;
 vec2 uv=(page-ori)/vec2(448.,82.)/scale;
 if(all(greaterThanEqual(uv,vec2(0.)))&&all(lessThanEqual(uv,vec2(1.)))){
  float a=texture(credit,uv).r*max(front,back);
  c=mix(c,mix(ink,white,night),a);
 }
 pixel=vec4(c,1.);
}
