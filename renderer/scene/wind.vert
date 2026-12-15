#version 430
in vec2 corner;
in vec4 seed,where;
out vec2 uv;
out float amp,phase,dist;
out vec3 stain;
uniform mat4 vp;
uniform vec3 rightV,upV,eye;
uniform float focus,span,night,dusk,clock,swell;
uniform int kind;
const float PI=3.141592654;
const float TAU=6.283185307;
mat2 spin(float a){float s=sin(a),c=cos(a);return mat2(c,s,-s,c);}
void main(){
    uv=corner;
    vec3 p=where.xyz;
    vec2 v=corner*2.-1.;
    float size=where.w;
    amp=1.;stain=vec3(1.);
    phase=seed.x;
    if(kind==0){
        // Each petal is a doubly-curved strip. Rotate its own local frame.
        float t=clock*(.594+.413*seed.y);
        float lift=fract(seed.w-t*(.046+.034*seed.z));
        float theta=t*(.033+.06*seed.z);
        p.y=-16.+lift*2327.;
        p.xz=spin(theta)*p.xz+vec2(198.*sin(1.8*t+97.*seed.z),143.*sin(1.61*t+57.*seed.y));
        float f=sin(PI*uv.y);
        vec3 local=vec3(.67*v.x*(.176+.795*sqrt(max(0.,f))),v.y,.41*v.y*v.y+.28*v.x*v.x);
        local.y-=.179*smoothstep(.836,1.,uv.y)*(1.-abs(v.x));
        local.xy=spin(TAU*seed.x+t*2.61)*local.xy;
        local.xz=spin(TAU*seed.y+t*2.12)*local.xz;
        local.yz=spin(TAU*seed.w+t*2.78)*local.yz;
        p+=local*size;
        stain=mix(vec3(1.,.633,.72),vec3(1.,.304,.477),seed.x);
        stain=mix(stain,vec3(.848,.465,1.),night*.57);
        amp=.96*smoothstep(0.,.074,lift)*(1.-smoothstep(.87,1.,lift));
    }else if(kind==1){
        float t=clock*(.6+.68*seed.w);
        float lift=fract(seed.z+t*.082);
        p.y=5.+lift*(749.+1270.*seed.y);
        p.xz=spin(-.095*t)*p.xz+vec2(112.*cos(1.8*t+seed.x*31.),134.*sin(t*1.37+seed.y*8.));
        amp=(.5+.43*sin(clock*(2.+seed.x*2.42)+193.*seed.z))*(.62+.29*night+.19*swell)
              *smoothstep(0.,.099,lift)*(1.-smoothstep(.67,1.,lift));
        stain=mix(vec3(1.,.742,.346),vec3(.495,.876,1.),seed.z*night*.89);
        p+=(rightV*v.x+upV*v.y)*size;
    }else if(kind==2||kind==3){
        float t=clock*(.614+.41*seed.x);
        float lift=fract(seed.z+t*.0292);
        float power=.79+.13*sin(t*7.42+seed.y*117.);
        p.y=-1800.+lift*6080.;
        p.xz=spin(-.021*t)*p.xz+vec2(492.*cos(.643*t+seed.x*19.),454.*sin(t*.871+seed.y*8.));
        amp=smoothstep(.0,.15,lift)*(1.-smoothstep(.75,1.,lift))*(night+.84*dusk)*power;
        if(kind==2){
            // A paper lamp with an octagonal cross section.
            float a=TAU*uv.x+.83*t;
            float ra=.689+.28*sin(uv.y*2.91)+.151*uv.y;
            vec3 dp=vec3(sin(a)*ra,1.55*v.y,cos(a)*ra);
            dp.xy=spin(.16*sin(clock+seed.z*22.))*dp.xy;
            p+=size*dp;
        }else{
            p+=(rightV*v.x+upV*v.y)*size*5.24;
            stain=vec3(1.,.447,.097);
        }
    }else if(kind==4){
        stain=seed.rgb;
        amp=seed.w*(.42+.176*dusk+.566*night+.073*sin(p.x*.015+clock*2.83)+.061*swell);
        p+=(rightV*v.x+upV*v.y)*size;
    }
    vec4 clip=vp*vec4(p,1.);
    dist=clip.w;
    if(kind<2){
        float distF=max(0.,(focus-dist)/focus);
        amp*=smoothstep(.27,.64,dist/focus);
        float central=smoothstep(.14,.487,length(clip.xy*vec2(1.516,1.)/max(.01,dist)));
        amp*=mix(1.,central,.78*smoothstep(.0,.27,distF));
        amp*=mix(.54,1.,smoothstep(208.,768.,span));
    }
    gl_Position=clip;
}
