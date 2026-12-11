#version 330
uniform vec4 bounds;out vec2 page;
void main(){vec2 u=vec2((gl_VertexID==1||gl_VertexID==3)?1.:0.,gl_VertexID>=2?1.:0.);
page=bounds.xy+u*bounds.zw;gl_Position=vec4(page.x/640.-1.,1.-page.y/360.,0.,1.);}
