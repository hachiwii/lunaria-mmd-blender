#version 430
uniform mat4 vp;
uniform vec3 ink[32];
uniform float clock;
in vec3 p,n;
in vec2 st;
in float kind,ambient;
out vec2 uv;
out vec3 P,N,paint;
flat out int id;
out float ao;
void main(){
    id=int(kind+.5);
    ao=ambient;
    uv=st;
    vec3 point=p;
    if(id==14||id==15||id==13){
        point.x+=sin(clock*2.4+.013*p.z+.004*p.x)*min(4.,abs(.001*p.y));
    }
    if(id==16){
        point.x+=sin(9.*uv.y-2.31*clock+p.z*.00068)*uv.y*17.;
    }
    if(id==26)point.x+=uv.y*22.*sin(clock*3.18+uv.y*5.-p.z*.003);
    paint=ink[id];P=point;N=n;
    gl_Position=vp*vec4(point,1.);
}
