in vec2 q;
out vec4 outColor;
uniform mat3 rays;
float stars(vec2 p,float t,float size){
    vec2 cell=floor(p);
    float seed=rand21(cell);
    vec2 shift=vec2(fract(seed*31.974),fract(seed*18.314))-.5;
    vec2 v=(fract(p)-.5+shift*.752);
    float r=length(v);
    float v0=sin(14.6*seed+t*(.6+seed*3.4));
    float power=step(.75,seed)*(.69+.29*v0);
    float radius=size*(.077+seed*.07);
    return (.782*hill(r,radius*.16,radius*.78)+.3*exp(-r*9.))*power;
}
float crosses(vec2 uv){
    vec2 cell=floor(uv);
    float k=rand21(cell+37.);
    vec2 p=abs(fract(uv)-.5+(vec2(fract(k*215.),fract(k*67.1))-.5)*.69);
    float size=.11+.06*sin(228.*k+clock*2.45);
    float r=length(p);
    float cross1=min(p.x*3.4+p.y,p.x+4.6*p.y);
    return step(.78,k)*(.61*hill(cross1,0.,size)+.40*hill(r,.0,size*.68));
}
vec3 celestial(vec3 c,vec3 dir){
    vec3 east=normalize(cross(moonAt,vec3(0,1,0)));
    vec3 up=cross(east,moonAt);
    float handle=dot(dir,moonAt);
    vec2 uv=vec2(dot(east,dir),dot(up,dir))/.084;
    float l=length(uv);
    if(handle>.836){
        float f=atan(uv.y,uv.x);
        float grain=texture(fleck,uv*.116+vec2(.18,.9)).r;
        vec3 pearly=vec3(1.,.988,.87)-vec3(.116,.16,.19)*smoothstep(.382,.764,grain);
        pearly+=vec3(.03,.073,.14)*sat(.64-uv.x);
        float lo=.58+.39*night;
        vec3 moon=mix(c+vec3(.061,.031,.033),pearly,lo);
        float a=smoothstep(-.14,.42,uv.x+.4*uv.y+1.11-sqrt(max(0.,1.-l*l)));
        moon=mix(mix(skyMid,moon,.652),moon,a);
        float blend=hill(l,1.,.009);
        c=mix(c,moon,blend);
        float halo=.245*exp(-1.04*l)+.193*exp(-abs(l-1.)*13.);
        vec3 dust=mix(vec3(1.,.784,.41),vec3(.49,.90,1.),night);
        float fine=hill(l-1.116,.002,.010)*.47+hill(l-1.15,.005,.009)*.26;
        fine+=hill(l-1.221,.001,.011)*.46*smoothstep(.24,.62,cos(f*72.+clock*.44));
        vec2 rp=rot(-.305)*uv;float ring=length(rp*vec2(1.,3.89));
        fine+=hill(ring-1.951,.002,.043)*.39*(1.-blend*step(.0,rp.y));
        fine+=hill(ring-2.03,.020,.049)*.30*(1.-blend*step(.0,rp.y));
        float chip=abs(fract((f+.032*clock)*8./TAU+.5)-.5)*2.;
        fine+=hill(abs(l-1.143)+.46*chip,.042,.014);
        c+=dust*(fine+halo);
    }
    return c;
}
vec3 sky(vec3 dir){
    vec2 uv=polarUV(dir);
    vec3 base=zenith(dir);
    vec3 sunPoint=normalize(vec3(-.337,.114-.072*dusk,-1.));
    float d=length(dir-sunPoint);
    float gleam=(.39*exp(-3.65*d)+.56*exp(-12.3*d)+.868*exp(-41.*d))*(1.-night);
    vec2 top=uv*vec2(2.,1.);
    vec2 hazy=top*vec2(1.21,2.67)+vec2(-clock*.00097,0);
    // Crossfade a single noise period at the rear meridian. Preserve
    // identical weather over the broad forward arc of the terrace.
    float wrapEdge=1.-smoothstep(.00001,.049,min(uv.x,1.-uv.x));
    vec4 st=textureLod(fleck,hazy,0.);
    if(wrapEdge>0.){
        vec2 du=vec2(uv.x<.5?2.42:-2.42,0.);
        st=mix(st,textureLod(fleck,hazy+du,0.),.5*wrapEdge);
    }
    base=mix(base,cloudLight,.39*smoothstep(.5,.94,st.r+st.b*.11)*smoothstep(.04,.45,dir.y));
    float twilight=.038+.34*dusk+.952*night;
    if(twilight>.05){
        float sparks=stars(top*301.,clock,.82)*.54+stars(top*122.,clock,.62)*.86;
        sparks+=crosses(top*34.);
        base+=twilight*vec3(.862,.92,1.)*sparks*smoothstep(-.17,.178,dir.y);
        if(night>.002){
            vec2 aur=vec2(top.x*5.+clock*.0022,top.y);
            float windWrap=smoothstep(.914,1.,uv.x);
            float a=.282+.090*sin(aur.x*12.+clock*.17+windWrap*(19.*TAU-120.))
                         +.06*sin(aur.x*21.-clock*.068+windWrap*(33.*TAU-210.));
            float streak=textureLod(fleck,aur*vec2(2.6,.095),0.).g;
            float band=dir.y-a-.35*(st.r-.46);
            float glow=smoothstep(-.072,.0,band)*exp(-max(0.,band)*8.5);
            base+=night*vec3(.083,.34,.28)*glow*(.35+streak*.72);
            base+=night*vec3(.14,.076,.234)*exp(-5.*abs(band-.124));
        }
    }
    base=celestial(base,dir);
    base+=gleam*vec3(1.,.71,.43);
    // Integrated volume samples. Countermotion in the high and low decks.
    vec2 coords=uv+vec2(-.0486+.000342*clock,.0);
    coords+=.00131*(textureLod(fleck,top*vec2(4.,2.)-vec2(.00217*clock,.0),0.).gb-.5);
    vec4 air=textureLod(atmo,coords,0.);
    float cover=air.r;
    float direct=air.g/max(.008,cover);
    float scatter=air.b/max(.008,cover);
    float far=air.a/max(.008,cover);
    float lit=smoothstep(.074,.986,.92*direct+.23*scatter);
    vec3 clouds=mix(cloudShade,cloudLight,.033+.933*lit);
    clouds+=.163*(scatter-.395)+keyTint*(.138*direct+.056)*gleam;
    clouds=mix(clouds,fog,.321*smoothstep(.12,.85,far));
    clouds-=vec3(.092,.054,.025)*sat(-dir.y*2.);
    base=mix(base,clouds,cover);
    return base+.18*gleam*rimGlow;
}
void main(){
    vec3 dir=normalize(rays*vec3(q*2.-1.,1.));
    outColor=vec4(sky(dir),1.);
}
