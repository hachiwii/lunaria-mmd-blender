in vec2 q;
uniform sampler2D imageColor,flare;
uniform vec2 sunSpot;
uniform float veil,brightness;
out vec4 outColor;
void main(){
    vec4 sample0=texture(imageColor,q);
    float silk=sample0.a;
    vec3 c=sample0.rgb;
    vec3 halo=texture(flare,q).rgb;
    halo*=(.536+.517*night+.086*dusk)*(1.-.63*silk);
    c+=halo*vec3(1.,.925,.917)*(1.-c*.88);
    ivec2 dim=textureSize(imageColor,0);
    vec2 d=(q-sunSpot)*vec2(dim.x<dim.y?.5625:1.7778,1.);
    float leakage=exp(-1.68*length(d));
    float shaft=exp(-7.1*length(d*vec2(.55,4.)));
    c=mix(c,vec3(1.,.841,.678),veil*(leakage*.204+shaft*.123)*(1.-silk*.792));
    vec3 satin=c*c*(3.-2.*c);
    c=mix(c,satin,.172+night*.054);
    float grey=dot(c,vec3(.27,.56,.17));
    c=mix(vec3(grey),c,1.025+.042*dusk);
    c*=vec3(1.009,.998,.997);
    c+=vec3(.008,.008,.019)*(1.-smoothstep(.02,.51,grey));
    float dither=rand21(gl_FragCoord.xy+mod(floor(clock*24.),137.))-.5;
    c+=dither*.00517;
    outColor=vec4(clamp(c*brightness,0.,1.),1.);
}
