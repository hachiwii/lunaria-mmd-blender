#version 430
uniform mat4 vp;
uniform float scale;
in vec4 pos,tone;
out vec4 t;
void main(){
    vec4 p=vp*vec4(pos.xyz,1.);
    gl_Position=p;gl_PointSize=clamp(scale*pos.w/max(1.,p.w),1.,381.);
    t=tone;
}
