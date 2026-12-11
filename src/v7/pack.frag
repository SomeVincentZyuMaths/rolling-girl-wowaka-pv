#version 330
in vec2 st;
uniform sampler2D picture;
uniform ivec2 size;
out vec4 pixel;
void main(){
    // Four consecutive bytes per RGBA8 texel. Y, U and V are contiguous planes;
    // one linear centre sample averages the four RGB texels in each chroma cell.
    int w=size.x,h=size.y,area=w*h;
    int base=(int(gl_FragCoord.y)*(w/4)+int(gl_FragCoord.x))*4;
    for(int j=0;j<4;++j){
        int i=base+j;
        if(i<area){
            vec3 c=texelFetch(picture,ivec2(i%w,i/w),0).rgb;
            pixel[j]=(16.+219.*dot(c,vec3(.2126,.7152,.0722)))/255.;
        } else {
            bool v=i>=area+area/4;
            int k=i-area-(v?area/4:0);
            ivec2 p=ivec2(k%(w/2),k/(w/2))*2+1;
            vec3 c=texture(picture,vec2(p)/vec2(size)).rgb;
            pixel[j]=(128.+224.*dot(c,v?vec3(.5,-.45415,-.04585):vec3(-.11457,-.38543,.5)))/255.;
        }
    }
}
