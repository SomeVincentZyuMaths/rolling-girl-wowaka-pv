#version 330
in vec3 a_pos,a_normal;
in float a_mat,a_rig;
uniform mat4 matrix;
uniform float keyDepth[88],time,pulse;
uniform vec2 hands;
out vec3 world,normal;
flat out int material;
void main(){
    vec3 p=a_pos,n=a_normal;int rig=int(round(a_rig));
    if(rig>=0 && rig<88){
        float q=keyDepth[rig];float th=.072*q;
        vec2 arm=p.yz-vec2(.776,.192);
        p.yz=vec2(.776,.192)+mat2(cos(th),sin(th),-sin(th),cos(th))*arm;
        n.yz=mat2(cos(th),sin(th),-sin(th),cos(th))*n.yz;
    }else if(rig>=100 && rig<188){
        float th=.090*keyDepth[rig-100];vec2 arm=p.yz-vec2(.798,.065);
        p.yz=vec2(.798,.065)+mat2(cos(th),sin(th),-sin(th),cos(th))*arm;
        n.yz=mat2(cos(th),sin(th),-sin(th),cos(th))*n.yz;
    }else if(rig>=200){
        float motion=1.-smoothstep(186.65,187.15,time);
        float body=smoothstep(.54,1.29,p.y);float sway=(.006*sin(time*2.54)+.003*sin(time*4.94))*motion;
        p.z-=body*(sway+.003*pulse);p.y-=body*.003*pulse;
        if(rig==200 || rig==201){
            float nod=-.13+motion*(.029*sin(time*2.55)-.026*pulse);
            mat2 pitch=mat2(cos(nod),sin(nod),-sin(nod),cos(nod));vec2 pivot=vec2(1.035,.986);
            p.yz=pivot+pitch*(p.yz-pivot);n.yz=pitch*n.yz;
        }
        if(rig==201){float tip=1.-smoothstep(1.07,1.36,p.y);p.z+=tip*(.004*sin(time*4.1-.8)+.003*pulse);}
        if(rig==203 || rig==204){
            float w=1.-smoothstep(.54,.987,p.z);
            p.x+=w*(rig==203?hands.y-.142:hands.x+.159);
            p.y+=w*(.004-.017*pulse+.002*sin(time*15.+float(rig)));
        }
    }
    world=p;normal=n;material=int(round(a_mat));gl_Position=matrix*vec4(p,1.);
}
