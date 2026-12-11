#version 330
in vec3 pen;
in vec4 event;
uniform float time;
uniform vec2 contacts[25];
out vec2 uv,page;
flat out float playing,strength,black,spot,fade;
void main(){
    int k=int(event.z+.25);int pitch=k%12;spot=pen.z;strength=event.w;
    black=(pitch==1||pitch==3||pitch==6||pitch==8||pitch==10)?1.:0.;
    float a=event.x-time,b=event.y-time;
    playing=(a<=.0003&&b>=0.)?1.:0.;vec2 key=contacts[k];vec2 p;
    float lane=mix(682.,585.,float(k)/24.);
    if(spot<.5){
        float dt=mix(max(0.,a),max(0.,b),pen.x);
        float approach=1.-smoothstep(0.,.51,dt);
        p.x=570.+177.*dt+(key.x-570.)*approach;
        p.y=mix(lane,key.y,approach)+pen.y*(1.10+.78*strength);
        fade=b>0.?1.:0.;
    }else{
        float life=-a,flash=(life>=-.0003&&life<=.12)?1.-smoothstep(.043,.12,life):0.;
        float size=2.2+1.10*flash;
        p=key+vec2(2.*pen.x-1.,pen.y)*size;fade=max(playing*.74,flash);
    }
    uv=pen.xy;page=p;gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);
}
