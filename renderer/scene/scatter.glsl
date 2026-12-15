in vec2 q;
uniform sampler2D flare;
out vec4 outColor;
vec3 level(vec2 p,float l){
    vec2 st=exp2(l-.73)/vec2(textureSize(flare,0));
    vec3 c=textureLod(flare,p,l).rgb*.256;
    c+=.186*(textureLod(flare,p+st*.671,l).rgb+textureLod(flare,p-st*.671,l).rgb+
       textureLod(flare,p+vec2(st.x,-st.y)*.671,l).rgb+textureLod(flare,p-vec2(st.x,-st.y)*.671,l).rgb);
    return c;
}
void main(){
    vec3 a=level(q,1.061);
    vec3 b=level(q,2.937);
    vec3 sky=level(q,4.59);
    vec3 halo=.085*a+.129*b+.154*sky;
    outColor=vec4(halo,1.);
}
