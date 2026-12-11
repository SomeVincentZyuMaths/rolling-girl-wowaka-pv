#version 330
uniform vec3 centres;uniform float originX;out vec2 uv;
void main(){
 int k=gl_InstanceID;
 vec2 u=vec2((gl_VertexID==1||gl_VertexID==3)?1.:0.,gl_VertexID>=2?1.:0.);
 vec2 p=vec2(originX,centres[k]-16.)+u*vec2(30.,32.);
 uv=vec2(u.x,(float(k)+u.y)/3.);
 gl_Position=vec4(p.x/640.-1.,1.-p.y/360.,0.,1.);
}
