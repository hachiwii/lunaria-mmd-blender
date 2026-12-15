in vec2 q;
out vec4 outColor;
uniform mat3 rays;
uniform mat4 vp;
uniform sampler2D inlay,darkMat,mapRefl;
uniform vec4 impacts[4];
uniform vec3 soles[2];
uniform vec2 pivot;
uniform float radius;
#ifdef CLEAR_MIRROR
uniform sampler2D mirrorInk,mirrorZ;
uniform vec4 mirrorRect;
uniform vec2 mirrorScale;
uniform float mirrorFocus;
uniform bool mirrorVisible;

// mirrorZ stores linear eye depth relative to the focus plane. Recover
// vertical distance to the water using the unnormalised reflected ray.
vec4 mirrorFigure(vec2 uv,float fresnel) {
    if(!mirrorVisible) return vec4(0.);
    vec2 local=(uv-mirrorRect.xy)/mirrorRect.zw;
    if(any(lessThan(local,vec2(0.))) || any(greaterThan(local,vec2(1.)))) return vec4(0.);
    vec2 st=local*mirrorScale;
    float z=textureLod(mirrorZ,st,0.).r;
    float distanceZ=mirrorFocus+(z-.5)*3400.;
    vec3 direction=rays*vec3(uv*2.-1.,1.);
    float height=max(0.,-eye.y-direction.y*distanceZ);
    // A rough surface spreads distant detail more than the point of contact.
    float softness=.74+1.26*smoothstep(12.,440.,height);
    vec4 ink=textureLod(mirrorInk,st,softness);
    float fade=exp(-.00184*height)*(.61+.23*fresnel);
    ink.rgb*=vec3(.88,.92,.99);
    return ink*fade;
}
#endif

void main(){
    vec3 ray=normalize(rays*vec3(q*2.-1.,1.));
    if(ray.y>=-.0001||eye.y<=0.)discard;
    vec3 P=eye-ray*eye.y/ray.y;
    vec2 pt=P.xz-pivot;
    float r=length(pt);
    if(r>radius)discard;
    vec4 clip=vp*vec4(P,1.);
    gl_FragDepth=.5+.5*clip.z/clip.w;
    float glint=0.,band=0.,contact=0.;
    vec2 perturb=vec2(0.);
    for(int i=0;i<4;i++){
        vec4 z=impacts[i];
        float a=z.z;
        if(z.w<.001||a>1.75)continue;
        float f=z.w*exp(-1.76*a)*smoothstep(0.,.05,a);
        vec2 disp=P.xz-z.xy;
        float rr=length(disp);
        float phase=rr-(36.+a*431.);
        float k=exp(-.021*abs(phase))*f;
        float ridge=sin(.127*phase);
        band+=k*(ridge*.3+.32);
        glint+=k*sq(sat(ridge))*1.04;
        perturb+=disp/max(.01,rr)*(ridge+.43)*k*.005;
    }
    for(int j=0;j<2;j++){
        vec2 offset=P.xz-soles[j].xy;
        contact+=exp(-.000693*dot(offset,offset)-.023*soles[j].z);
    }
    float theta=atan(pt.x,pt.y);
    vec2 cur=pt;
    if(r>1622.&&r<1720.)cur=rot(.042*clock)*pt;
    if(r>1750.&&r<1890.)cur=rot(-.025*clock)*pt;
    vec4 deco=texture(inlay,cur/4096.+.5);
    vec4 surf=texture(fleck,pt*vec2(.00023,.00031)+vec2(-.0011,.0017)*clock);
    float matte=.53+(surf.r-.45)*.201;
    float sa=.36+.42*abs(sin(theta*6.));
    vec3 reflected=textureLod(mapRefl,q+perturb+(surf.gb-.47)*vec2(.0013,.0033),.16+1.54*smoothstep(.12,.86,abs(ray.y))).rgb;
    vec3 glass=water*(.82+.23*sa)+.09*shimmer*sat(1.-r*.00063);
    float fresnel=pow(sat(1.+ray.y),3.);
    vec3 tint=mix(water,vec3(.045,.203,.431),.49);
    vec3 c=mix(glass,reflected*mix(vec3(1.),shimmer,.076),(.36+.23*fresnel)*matte*1.37);
    float enamel=deco.a;
    c=mix(c,tint*1.38+shimmer*.123,enamel);
#ifdef CLEAR_MIRROR
    vec4 figure=mirrorFigure(q+perturb+(surf.gb-.47)*vec2(.00082,.0023),fresnel);
    c=c*(1.-figure.a)+figure.rgb;
#endif
    c+=shimmer*.081*(.5+.5*sin(theta*12.+.011*r-clock*.84))*sat(1.-r/2297.);
    vec3 g=mix(vec3(1.,.902,.638),vec3(.814,.509,.279),.5+.47*sin(6.*theta+.77*clock+.0041*r));
    float wave=.18+.82*pow(sat(.5+.5*sin(3.*theta+.045*r-.78*beat)),3.);
    c=mix(c,g*(.89+.168*wave),deco.x*.92);
    c=mix(c,mix(cloudLight,shimmer,.364),deco.y*.684);
    c+=shimmer*deco.z*(.593+.622*wave+.26*swell);
    vec2 shadowUV=pt/2660.+.5;
    float shade=0.;
    if(max(abs(pt.x),abs(pt.y))<1324.){
        float hard=textureLod(darkMat,shadowUV,1.).r;
        float mid=textureLod(darkMat,shadowUV,2.65).r;
        float soft=textureLod(darkMat,shadowUV,4.23).r;
        shade=.28*hard*hard+.47*mid+.25*soft;
    }
    c+=shimmer*(.216*band+glint)*(.719+night*.42);
#ifdef CLEAR_MIRROR
    // Contact darkens the diffuse floor more than the specular layer.
    c*=1.-vec3(.66,.59,.45)*sat(shade*.83+contact*.74)*(1.-.80*figure.a);
#else
    c*=1.-vec3(.66,.59,.45)*sat(shade*.83+contact*.74);
#endif
    outColor=vec4(c,1.);
}
