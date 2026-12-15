in vec2 q;
uniform sampler2D imageColor;
uniform vec2 dx;
out vec4 outColor;
vec3 bright(vec2 p){
    vec3 c=texture(imageColor,p).rgb;
    float y=dot(c,vec3(.253,.542,.205));
    float peak=max(c.r,max(c.g,c.b));
    float comp=.743*y+.257*peak;
    float bright=smoothstep(.53,.987,comp);
    float fire=smoothstep(.831,1.,peak)*(1.-smoothstep(.69,.94,y));
    return c*c*(bright*.721+fire*.903);
}
void main(){
    vec2 s=.71*dx;
    vec3 pass=bright(q)*.22;
    pass+=.195*(bright(q+s)+bright(q-s)+bright(q+vec2(s.x,-s.y))+bright(q+vec2(-s.x,s.y)));
    outColor=vec4(pass,1.);
}
