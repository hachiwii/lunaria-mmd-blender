in vec2 q;
out vec4 outColor;
uniform sampler2D screen,lettering;
uniform float opacity,reveal,scale,outro,ending;
vec4 letter(vec2 uv){
    return texture(lettering,clamp(uv,0.,1.));
}
void main(){
    vec3 c=textureLod(screen,q,0.).rgb;
    vec2 origin=mix(vec2(.239,.489),vec2(.256,.523),outro);
    // The five-row coda is taller than the opening. Use each plate's own aspect.
    vec2 plateSize=vec2(textureSize(lettering,0));
    vec2 uv=.5+(q-origin)*vec2(1.,-plateSize.x/plateSize.y/1.7777778)*scale;
    float a=opacity*(1.-smoothstep(reveal,reveal+.143,uv.x+uv.y*.14));
    vec4 plate=letter(uv);
    vec2 d=q-origin;
    d.x*=1.86;
    float fall=exp(-dot(d,d*vec2(4.42,mix(6.13,4.06,outro))));
    float wash=(.672+.067*outro)*fall+.152*(1.-smoothstep(0.,.496,q.x));
    vec3 filtered=textureLod(screen,q,3.951).rgb;
    vec3 dye=mix(vec3(.084,.104,.273),vec3(.197,.118,.353),1.-q.y);
    c=mix(c,mix(filtered,dye,.866),sat(wash*1.21)*opacity);
    float l=length(uv-.5);
    float phi=atan(uv.y-.5,uv.x-.5);
    float cut=smoothstep(.16,.35,abs(cos(phi*2.1)));
    float trim=hill(l-.454,.0,.0018)*.123*cut+hill(l-.469,.0,.0013)*.151*smoothstep(.1,.9,sin(phi*59.));
    c+=trim*(1.-outro)*vec3(1.,.85,.36)*opacity;
    float h=hill(uv.x+uv.y*.31-clock*.623+.57,.0,.094);
    vec3 letterColor=mix(plate.rgb,vec3(1.),h*.41*(1.-outro));
    float shadowAlpha=letter(uv-vec2(.0017,.00521)).a;
    c*=1.-shadowAlpha*.486*a;
    c=mix(c,letterColor,a*plate.a);
    c=mix(c,vec3(.028,.034,.086),ending);
    outColor=vec4(c,1.);
}
