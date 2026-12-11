#version 330
in vec3 world,n,lightspace;
in vec2 uv,faceSize;
flat in int mat;
uniform sampler2DShadow castMap;
uniform sampler2D stock,rubbing;
uniform vec3 eye;
out vec4 pixel;
void main(){
    vec3 N=normalize(gl_FrontFacing?n:-n);float ndl=max(dot(N,normalize(vec3(-11.,22.,12.))),0.);
    vec3 s=lightspace;s.z-=.00026+.00041*(1.-ndl);
    vec2 px=1.6/vec2(textureSize(castMap,0));
    float lit=.25*(texture(castMap,s+vec3(px*vec2(-.83,-.37),0.))+
        texture(castMap,s+vec3(px*vec2(.38,-.91),0.))+texture(castMap,s+vec3(px*vec2(-.36,.92),0.))+
        texture(castMap,s+vec3(px*vec2(.84,.37),0.)));
    vec2 ax=abs(N.y)>.70?world.xz:abs(N.x)>.70?world.zy:world.xy;
    vec4 tooth=texture(stock,ax*.38+vec2(.21,.18)), strokes=texture(rubbing,ax*.255+vec2(.19,.38));
    float cloud=texture(stock,ax*.113+vec2(.56,.18)).b-.5;
    float value=mat==0?.982:mat==1?.75:mat==2?.72:mat==3?.93:
                mat==4?.22:mat==5?.987:mat==6?.052:mat==7?.81:mat==9?.56:.42;
    float diffuse=.64+.065*N.y+.285*ndl;
    float light=(.665+.335*lit)*diffuse;
    if(mat==5)light=.92+.08*lit;
    if(mat==6)light=1.;
    float ink=1.-value*light;
    if(mat!=5 && mat!=6){
        vec2 border=min(uv,1.-uv)*faceSize;
        float d=min(border.x,border.y),aa=max(fwidth(d),.002);
        float th=.014*(1.+(tooth.g-.5)*1.10);
        float rim=1.-smoothstep(th-aa*.43,th+aa*.66,d);
        float mid=smoothstep(.07,.49,ink)*(1.-.47*smoothstep(.76,1.,ink));
        ink+=.128*rim*(.8+.4*tooth.g)+(cloud*.126+(tooth.g-.5)*.071)*(.4+.6*mid);
        ink+=mid*((strokes.r-.14)*.164+(strokes.g-.064)*.10+(strokes.a-.5)*.31)+(strokes.b-.045)*(.068+.105*mid);
    }
    float depth=length(world-eye);
    ink*=1.-.23*smoothstep(14.,66.,depth);
    pixel=vec4(clamp(ink,.0,.98),1.,0.,1.);
}
