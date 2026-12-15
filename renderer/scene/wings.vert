#version 430
uniform mat4 vp;
uniform mat3 rotor;
uniform vec3 center;
uniform float swing,size;
in vec3 pos,typeData;
in vec2 st;
out vec2 uv;
out float section,body;
void main(){
    section=typeData.y;
    body=typeData.z;
    float a=swing*typeData.x;
    float c=cos(a),s=sin(a);
    vec3 p=pos;
    p.xz=mat2(c,s,-s,c)*p.xz;
    uv=st;
    gl_Position=vp*vec4(center+size*(rotor*p),1.);
}
