uniform vec3 eye,sun,moonAt,skyHigh,skyMid,skyLow,fog,cloudLight,cloudShade,keyTint,skyFill,lampTint,rimGlow,water,shimmer;
uniform float clock,beat,dusk,night,pulse,swell;
uniform sampler2D fleck,atmo;
const float PI=3.141592654;
const float TAU=6.283185307;
float sat(float a){return clamp(a,0.,1.);}
float sq(float a){return a*a;}
float hill(float d,float w,float f){return 1.-smoothstep(w,w+f,abs(d));}
float rand21(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));
    q+=dot(q,q.yzx+19.19);
    return fract((q.x+q.y)*q.z);
}
mat2 rot(float a){
    float s=sin(a),c=cos(a);
    return mat2(c,s,-s,c);
}
vec3 atmosphere(vec3 c,vec3 pt,vec3 ray){
    float dist=length(pt-eye);
    float fall=exp(-.000033*max(0.,dist-3980.)-.000073*max(0.,-pt.y-520.));
    float v=smoothstep(-.12,.22,ray.y);
    vec3 h=mix(fog,skyLow,.55*v)+keyTint*.119*pow(sat(dot(ray,sun)),4.);
    return mix(h,c,fall);
}
vec2 polarUV(vec3 d){return vec2(.5+atan(d.x,-d.z)/TAU,.5-asin(clamp(d.y,-.999999,.999999))/PI);}
vec3 zenith(vec3 dir){
    float e=sat(dir.y);
    vec3 a=mix(skyLow,skyMid,smoothstep(-.056,.198,e));
    return mix(a,skyHigh,smoothstep(.051,.631,e));
}
