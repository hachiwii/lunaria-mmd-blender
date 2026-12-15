in vec2 q;
out vec4 outColor;
uniform sampler2D background,hero,depths;
uniform vec2 pix,area,inset,org;
uniform float door,focus,blur,ss,grade;
vec4 actor(vec2 coord){
    vec2 f=coord*area;
    if(any(lessThan(f,vec2(.0)))||any(greaterThan(f,vec2(1.))))return vec4(0.);
    vec2 h=f*inset;
    if(ss<=1.3)return texture(hero,h);
    vec2 off=.237*pix*area*inset;
    return .25*(texture(hero,h+off)+texture(hero,h-off)+texture(hero,h+vec2(off.x,-off.y))+texture(hero,h+vec2(-off.x,off.y)));
}
vec3 lens(vec2 uv,float rad){
    if(rad<.65)return textureLod(background,uv,0.).rgb;
    float scale=clamp(log2(rad)-.815,.0,6.);
    vec2 step=vec2(.0,rad*.708);
    vec3 c=.208*textureLod(background,uv,scale).rgb;
    for(int i=0;i<7;i++){
        c+=.11314286*textureLod(background,uv+pix*step,scale).rgb;
        step=mat2(.62349,.781831,-.781831,.62349)*step;
    }
    return c;
}
void main(){
    vec4 figure=actor(q-org);
    vec3 c=figure.rgb;
    if(figure.a<1.){
        float d=texture(depths,q).r;
        float z=32./max(.000256,1.-d*(1.-.000256));
        float blurRad=clamp(blur*abs((z-focus)/z),.26,blur*1.25);
        vec3 bg=lens(q,blurRad);
        float dist=smoothstep(4100.,18691.,z);
        float halo=exp(-dot((q-vec2(.45,.61))*vec2(2.,1.),(q-vec2(.45,.61))*vec2(2.,1.))*3.);
        bg*=1.-.053*halo*dist;
        bg=mix(bg,bg*vec3(.967,.978,1.),.34+night*.6);
        c+=bg*(1.-figure.a);
    }
    float v=sq(length((q-.5)*vec2(1.,.84)));
    c*=1.-grade*.138*smoothstep(.056,.463,v);
    c+=grade*vec3(.028,.018,.039)*sat(.4-c.g);
    outColor=vec4(c,figure.a);
}
