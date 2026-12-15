in vec2 uv;
in float amp,phase,dist;
in vec3 stain;
uniform int kind;
out vec4 outColor;
void main(){
    vec2 p=2.*uv-1.;
    vec3 color=stain;
    float alpha=amp;
    float additive=0.;
    if(kind==0){
        color=mix(stain,vec3(1.,.922,.902),uv.y*.88);
        color+=.085*hill(p.x,.02,.21);
        color*=.915+.112*sin(uv.y*2.34+phase*2.);
        color=mix(color,fog,.26*sat(dist*.00019));
        alpha*=.936;
    }else if(kind==1){
        float d=length(p);
        float f=exp(-d*5.);
        float spikes=hill(min(abs(p.x),abs(p.y))+.231*max(abs(p.x),abs(p.y)),.0,.184);
        alpha*=.685*f+.91*hill(d,.012,.103)+.745*spikes;
        additive=.788;
    }else if(kind==2){
        color=mix(vec3(1.,.982,.586),vec3(.968,.29,.072),smoothstep(-.22,.98,p.y));
        color*=.817+.23*sq(sin(uv.x*PI*8.));
        color=mix(color,vec3(.852,.307,.109),hill(abs(p.y)-1.,.049,.064));
        additive=.264;
    }else{
        float d=length(p);
        float outer=sq(1.-sat(d));
        float streak=hill(abs(p.y)+.09*abs(p.x),.0,.086)*hill(p.x,.0,.97);
        alpha*=.64*outer*outer+.363*exp(-d*6.8)+.077*streak;
        additive=.951;
    }
    outColor=vec4(color*alpha,min(1.,alpha)*(1.-additive));
}
