#version 330
in vec3 world,n,lightspace;
in vec2 uv,faceSize;
flat in int mat;
uniform sampler2DShadow castMap;
uniform sampler2D stock,rubbing;
out vec4 pixel;
float shade(vec3 p,float bias){
    vec2 t=1.65/vec2(textureSize(castMap,0));
    return .25*(texture(castMap,vec3(p.xy+t*vec2(-.83,-.37),p.z-bias))
               +texture(castMap,vec3(p.xy+t*vec2(.38,-.91),p.z-bias))
               +texture(castMap,vec3(p.xy+t*vec2(-.36,.92),p.z-bias))
               +texture(castMap,vec3(p.xy+t*vec2(.84,.37),p.z-bias)));
}
void main(){
    vec3 N=normalize(gl_FrontFacing?n:-n),L=normalize(vec3(-13,26,11));
    float ndl=max(dot(N,L),0.);
    float lit=shade(lightspace,.00022+.00065*(1.-ndl));
    vec2 ax=abs(N.y)>.70?world.xz:abs(N.x)>.70?vec2(world.z,world.y):world.xy;
    vec4 tooth=texture(stock,ax*.39+vec2(.27,.16));
    float cloud=texture(stock,ax*.127+vec2(.56,.18)).b-.5;
    float field=(tooth.g-.5)*.08+cloud*.19;
    if(mat==8){
        vec2 outside=max(abs(world.xz)-vec2(4.23),vec2(0));
        float contact=(outside.x+outside.y<.0001?1.:exp(-1.85*length(outside)));
        vec2 t=5.8/vec2(textureSize(castMap,0));vec3 s=lightspace;
        float broad=.25*(texture(castMap,vec3(s.xy+t*vec2(-.84,-1.2),s.z-.001))+
          texture(castMap,vec3(s.xy+t*vec2(1.2,-.76),s.z-.001))+
          texture(castMap,vec3(s.xy+t*vec2(-1.,1.),s.z-.001))+
          texture(castMap,vec3(s.xy+t*vec2(.68,1.3),s.z-.001)));
        float ink=(.14*(1.-broad)+.055*(1.-lit))*(.35+.65*exp(-.23*length(outside)))+.17*contact;
        pixel=vec4(clamp(ink,0.,.67),0.,0.,1.);return;
    }
    float value;
    if(mat==0)value=.963;else if(mat==1)value=.70;else if(mat==2)value=.64;
    else if(mat==3)value=.92;else if(mat==4)value=.175;else if(mat==5)value=.964;
    else if(mat==6)value=.060;else if(mat==7)value=.81;else if(mat==9)value=.56;else value=.385;
    float diffuse=.605+.097*N.y+.32*ndl;
    float light=(.655+.345*lit)*diffuse;
    if(mat==5)light=.90+.10*lit;
    if(mat==6)light=1.;
    float ink=1.-value*light;
    if(mat!=6 && mat!=5 && mat!=9){
        ink+=field*(.32+.68*smoothstep(.12,.80,ink));
        vec2 border=min(uv,1.-uv)*faceSize;
        float d=min(border.x,border.y),aa=max(.0035,fwidth(d));
        float th=(mat==0?.014:.021)*(1.+(tooth.g-.5)*1.3);
        float edge=1.-smoothstep(th-aa*.45,th+aa*.7,d);
        // Graphite catches a chipped arris; it never outlines the triangles of a face.
        ink+=edge*(mat==0?.16:.12)*(.74+.5*tooth.g);
        vec4 strokes=texture(rubbing,ax*.252+vec2(.23,.41));
        float mid=smoothstep(.10,.48,ink)*(1.-.47*smoothstep(.76,1.,ink));
        ink+=mid*((strokes.r-.14)*.185+(strokes.g-.064)*.105+(strokes.a-.5)*.345);
        ink+=(.075+.13*mid)*(strokes.b-.045);
    }
    pixel=vec4(clamp(ink,0.,.985),1.,0.,1.);
}
