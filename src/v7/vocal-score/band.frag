#version 330
in vec2 page;out vec4 pixel;
uniform sampler2D band,beats,stock;uniform float clockT,night;uniform vec2 gateRight;uniform vec3 strikes;uniform int n;
vec4 readAt(sampler2D tex,int i){if(i<0||i>=n)return vec4(0.);return texelFetch(tex,ivec2(i%1024,i/1024),0);}
float stroke(float d,float r){return 1.-smoothstep(r-.24,r+.55,d);}
void main(){
    float gate=gateRight.x,right=gateRight.y,x=page.x,y=page.y,speed=177.;
    float pad=smoothstep(gate-52.,gate-28.,x)*(1.-smoothstep(right-8.,right+18.,x));
    pad*=smoothstep(516.,539.,y)*(1.-smoothstep(576.,588.,y));
    float grain=(texture(stock,page/245.).g-.5)*.060;
    vec3 base=mix(vec3(.943,.944,.938),vec3(.032,.040,.040),night)+grain;
    vec3 ink=mix(vec3(.030,.047,.046),vec3(.925,.945,.929),night);
    float print=0.;
    if(x>=gate-2. && x<right && y>530. && y<582.){
        float t=clockT+(x-gate)/speed;int i=int(floor(t*100.));float f=fract(t*100.);
        vec4 a=mix(readAt(band,i),readAt(band,i+1),f);
        // Bass pitch sets vertical position; bass amplitude sets pen thickness.
        if(a.y>.02){
            float bassY=540.5-(a.x>1.?1.3+4.7*clamp((a.x-31.)/29.,0.,1.):0.);
            print=max(print,stroke(abs(y-bassY),.36+.75*a.y)*(.33+.56*a.y));
        }
        float height=a.z*4.55;
        float e=clamp(.5+min(y-(550.-height),550.-y),0.,1.);
        print=max(print,e*(.22+.46*a.z));
        for(int k=0;k<3;++k){
            float row=557.+10.*float(k);float dy=y-row;
            if(abs(dy)>4.55)continue;
            print=max(print,stroke(abs(dy),.28)*.13);
            // Each timbre makes its own brief impression on reaching the playhead.
            float stamp=strikes[k];
            float flash=stroke(max(abs(x-gate-1.1)-(1.0+2.9*stamp),abs(dy)-(.55+2.6*stamp)),.12);
            print=max(print,flash*stamp);
            for(int j=i-4;j<=i+4;++j){
                float power=readAt(beats,j)[k];if(power<=.001)continue;
                float dx=x-(gate+(float(j)/100.-clockT)*speed);
                float s=0.;
                if(k==0){
                    vec2 box=abs(vec2(dx,dy))-vec2(1.35+1.8*power,.90+2.1*power);
                    s=stroke(max(box.x,box.y),0.);
                }else if(k==1){
                    float v=abs(abs(dx+.50*dy)-1.55);
                    s=stroke(v,.52)*clamp(1.+(1.40+1.9*power)-abs(dy),0.,1.);
                }else{
                    float v=min(abs(dx+.78*dy),abs(dx-.78*dy));
                    s=stroke(v,.40)*clamp(1.+(1.05+1.65*power)-abs(dy),0.,1.);
                }
                print=max(print,s*(.4+.58*power));
            }
        }
        print=max(print,stroke(abs(x-gate),.30)*.30);
        print*=1.-smoothstep(right-3.,right,x);
    }
    float field=.79*pad,alpha=print+field*(1.-print);
    if(alpha<.002)discard;
    pixel=vec4((ink*print+base*field*(1.-print))/alpha,alpha);
}
