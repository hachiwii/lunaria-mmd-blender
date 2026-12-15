uniform float fade;
uniform vec3 tint;
in vec2 uv;
in float section,body;
out vec4 outColor;
void main(){
    float u=uv.x,v=uv.y;
    float cell=abs(fract(10.*u+.15*sin(9.*v))-.5);
    float vein=hill(cell,.015,.072);
    float line=hill(v-.814,.012,.041);
    vec3 edge=vec3(.107,.098,.242);
    vec3 c=mix(tint,vec3(1.,.986,.824),smoothstep(.2,.76,v));
    c=mix(c,edge,sat(.55*vein+.36*line+smoothstep(.77,.86,v)));
    c+=vec3(.85,.933,.877)*hill(cell,.31,.054)*hill(v-.883,.026,.034);
    c=mix(c,tint,step(.96,v));
    c=mix(c,vec3(1.,.792,.371),body);
    outColor=vec4(c*fade,.983*fade);
}
