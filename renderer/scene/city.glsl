in vec2 uv;
in vec3 P,N,paint;
in float ao;
flat in int id;
out vec4 outColor;
uniform mat4 solarVP;
uniform sampler2D sunDepth;
uniform float shadowTex;
float shadow(vec3 w,float ndl){
    vec3 s=(solarVP*vec4(w,1.)).xyz*.5+.5;
    if(max(abs(s.x-.5),abs(s.y-.5))>.498)return 1.;
    float threshold=s.z-shadowTex*(.38+.63*(1.-max(0.,ndl)));
    vec2 stepper=vec2(shadowTex*.62,0);
    return .25*(step(threshold,texture(sunDepth,s.xy+stepper).r)
          +step(threshold,texture(sunDepth,s.xy-stepper).r)
          +step(threshold,texture(sunDepth,s.xy+stepper.yx).r)
          +step(threshold,texture(sunDepth,s.xy-stepper.yx).r));
}
vec3 facade(vec3 color,vec2 st,float ndl){
    vec2 p=vec2(fract(st.x)-.5,st.y);
    float floorBand=hill(p.y-.047,.042,.01)+hill(p.y-.958,.045,.016);
    float vault=p.y-.726;
    float d=max(abs(p.x)-.367,max(.131-p.y,length(vec2(p.x*.651,max(0.,vault)))-.227));
    float edge=smoothstep(-.011,.004,d);
    float lattice=hill(p.x,.014,.024)+.86*hill(p.y-.683,.01,.014);
    vec3 stone=vec3(.99,.895,.788);
    vec3 glass=mix(vec3(.166,.295,.431),vec3(.036,.227,.266),st.y);
    float lamp=.774+.264*sin(floor(st.x)*63.751);
    glass=mix(glass,lampTint*lamp,smoothstep(.151,.961,night+dusk*.87));
    glass=mix(glass,vec3(.872,.71,.432),.71*sat(lattice));
    vec3 ret=mix(glass,stone,edge);
    ret=mix(ret,vec3(.924,.721,.45),max(hill(d-.033,.018,.01),sat(floorBand)));
    return mix(ret,vec3(.332,.46,.62),.132*(1.-ndl));
}
vec3 tiles(vec3 c,vec2 st){
    float y=st.y*12.;
    vec2 p=vec2(fract(st.x*2.+.5*floor(y)),fract(y));
    float tile=hill(p.y-.44*sq(p.x-.5),.043,.068);
    float shift=.09*(rand21(floor(vec2(st.x*2.+.5*floor(y),y)))-.58);
    float ridge=hill(fract(st.x+.5)-.5,.028,.014);
    c+=vec3(shift,.087+shift,.043+shift);
    c*=.848+.193*st.y-.24*tile;
    return mix(c,vec3(.91,.617,.316),ridge*.71);
}
void main(){
    vec3 n=normalize(N);
    vec3 ray=normalize(P-eye);
    float ndl=dot(n,sun);
    float open=shadow(P,ndl);
    float a=smoothstep(-.27,.56,ndl)*open;
    float shine=max(0.,dot(normalize(sun-ray),n));
    float edge=sq(sat(1.-abs(dot(ray,n))));
    vec3 fill=skyFill*(.766+.253*n.y)+vec3(.126,.068,.069)*(1.-night);
    vec3 light=mix(fill,keyTint*(1.02+.117*max(0.,ndl)),a);
    float wrap=max(0.,dot(n,vec3(-.809,.332,.449)));
    light+=vec3(1.,.83,.642)*wrap*mix(.404,.134,night);
    vec3 base=paint;
    vec3 emission=vec3(0.);
    float spec=0.;
    vec2 g=vec2(P.x-.38*P.z,P.y+.17*P.z);
    vec4 texture1=texture(fleck,g*.000247);
    float grain=texture1.r-.45;
    float alpha=1.;
    if(id==25){
        vec2 off=uv-.5;
        float a=atan(off.y,off.x);
        float k=length(off);
        float lobes=.368+.086*sin(5.*a+P.x*.013)+.016*sin(11.*a);
        if(k>lobes)discard;
        float s=smoothstep(-.29,.383,off.y);
        vec3 base=mix(vec3(.79,.16,.34),vec3(1.,.91,.84),s*.57+.42*abs(n.z));
        base=mix(base,vec3(1.,.93,.65),hill(k,.046,.055)*.74);
        base=mix(base,vec3(.671,.402,.754),night*.66);
        vec3 c=base*(.79+.24*(1.-night))*ao;
        outColor=vec4(atmosphere(c,P,ray),1.);
        return;
    }else if(id==26){
        float edge=max(hill(uv.x-.043,.018,.007),hill(uv.x-.957,.018,.007));
        float diamond=hill(abs(uv.x-.5)+abs(uv.y-.65)*2.72-.327,.034,.027);
        float bands=max(hill(uv.y-.953,.014,.007),hill(uv.y-.932,.007,.004));
        base=mix(base,vec3(1.,.856,.461),sat(edge+diamond+bands));
        light+=.142;
    }else if(id==29){
        float h=hill(uv.y-.52,.033,.039);
        float stripe=hill(uv.y-.08,.032,.016);
        float u=uv.x-.5;
        float k=pow(abs(u)*2.,2.4);
        float rib=hill(fract(u*18.+.5)-.5,.028,.028);
        float arc=.5*abs(sin(uv.x*91.106))+uv.y;
        base=mix(vec3(.972,.874,.798),vec3(.283,.344,.518),sat(h+stripe*.66+rib*.35));
        base=mix(base,vec3(1.,.738,.317),.72*hill(arc-.941,.049,.041)*smoothstep(.49,.61,uv.y));
        emission+=.26*night*lampTint*hill(arc-.941,.021,.037);
    }else if(id==8||id==9){
        base=facade(base,uv,ndl);
        float window=smoothstep(.27,.82,base.r)*(1.-smoothstep(.31,.622,base.b));
        emission+=base*base*(night*1.37+.91*dusk)*window;
    }else if(id==6||id==20){
        base=tiles(base,uv);
        spec=.403*pow(shine,36.);
    }else if(id==3||id==4||id==21||id==31){
        base*=1.136+.173*grain;
        spec=.27*edge+.81*pow(shine,23.);
        emission+=(vec3(.245,.097,.015)+.146*rimGlow*edge)*(.423+night);
    }else if(id==7||id==22){
        base=paint*(.62+.52*texture1.g);
        spec=pow(shine,5.)*.76;
        emission=mix(shimmer,vec3(.633,.73,1.),.28)*(.484+.57*edge+.1*pulse);
        base*=.34;
    }else if(id==17||id==23){
        emission=(id==17?lampTint:shimmer)*(1.059+.187*night+.082*sin(clock*2.98+.103*P.x)+.072*pulse);
        base*=.05;
    }else if(id==16){
        vec2 d=vec2(uv.x*.53,uv.y*.099-clock*.127);
        float striation=texture(fleck,d).r+.141*sin(138.*uv.x+3.*texture(fleck,d).b);
        float ripple=texture(fleck,vec2(d.x*2.7,d.y*.78)).g;
        float angle=uv.x-.5+.09*(ripple-.47)*uv.y;
        float soft=1.-smoothstep(.326,.515,abs(angle)-.097*(striation-.4));
        float foaming=1.-smoothstep(.01,.22,uv.y);
        float fade=smoothstep(.29,3.43,uv.y-.53*striation);
        alpha=soft*(1.-fade)*(.47+.52*striation+.36*foaming);
        if(alpha<.012)discard;
        float power=.34*striation+.105*soft+.24*foaming+.243*pow(sat(ripple),3.);
        base=mix(vec3(.38,.688,.85),water,night*.51);
        light=vec3(.981);
        emission=mix(vec3(.894,.945,1.),vec3(.374,.58,1.),night)*(power+.058);
        emission*=1.-fade*.53;
    }else if(id==10||id==11){
        float cracks=texture(fleck,g*vec2(.00052,.00014)).r-.48;
        base*=.841+cracks*.76+grain*.353;
        base+=vec3(.08,.024,.004)*sat(n.y+.31);
        a*=.8;
    }else if(id==12||id==13||id==14||id==15||id==24){
        float v=texture(fleck,g*.00131).g;
        float leaf=smoothstep(.12,.42,v*.694+grain*.49+.36*ndl);
        base*=.684+.428*leaf+.156*v;
        emission=base*.22*sat(.78+edge-ndl);
    }else{
        base*=.959+.155*grain;
        spec=.119*pow(shine,18.);
    }
    vec3 c=(base*light+spec*open*keyTint)*ao+emission;
    vec3 air=atmosphere(c,P,ray);
    if(id==16)air=mix(air,fog,smoothstep(.49,2.86,uv.y)*.84);
    if(P.y<0.){
        float mist=smoothstep(1200.,7700.,-P.y+2100.*grain);
        air=mix(air,mix(fog,cloudLight,.51),mist*.73);
    }
    outColor=vec4(air,alpha);
}
