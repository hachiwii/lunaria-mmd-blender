in vec4 t;
out vec4 outColor;
void main(){
    float k=1.-sat(2.*length(gl_PointCoord-.5));
    outColor=vec4(k*k*t.rgb*t.a,0.);
}
