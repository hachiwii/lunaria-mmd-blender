#version 430
    in vec3 wpos;
    flat in int panelID;
    uniform int woven;
    uniform vec4 stamp[27];
    in float eyeZ;
    out vec4 color;
    uniform vec3 keyL;
    uniform vec3 rimL;
    uniform vec3 silkTint;
    uniform vec3 ambient;
    uniform vec3 rimC;
    uniform float rimPower,lid;
    uniform sampler2D bodyShadow;
    uniform mat4 bodyVP;
    uniform vec3 castC,glowLower;
    float transmission(vec3 q,float nl) {
        vec3 proj=(bodyVP*vec4(q,1.)).xyz*.5+.5;
        if(max(abs(proj.x-.5),abs(proj.y-.5))>.497)return 0.;
        float bias=.00091+.00148*(1.-abs(nl));
        float z=proj.z-bias;
        float off=0.;
        vec2 direction=vec2(.86,.504);
        for(int i=0;i<12;i++){
            float radius=(.79+float(i)*.182)*.000856;
            float delta=z-textureLod(bodyShadow,proj.xy+radius*direction,0.).r;
            off+=smoothstep(-.0007,.00272,delta);
            direction=mat2(-.7374,.6755,-.6755,-.7374)*direction;
        }
        return clamp(off/12.,.0,1.);
    }

  in vec3 normalV,base,bindPos; in float materialId; in vec2 tex;
  uniform sampler2D scales,braid;
  vec3 paper(vec3 x){return pow(max(vec3(0),x),vec3(.454545));}

  uniform sampler2D iris;
  float spot(vec2 p,vec2 center,vec2 width){
    vec2 d=(p-center)/width;return exp(-dot(d,d));
  }
  float band(float x,float mid,float w){float a=(x-mid)/w;return exp(-a*a);}
  vec3 skinPaint(int id,vec3 c,vec3 p,float nl,float facing,vec2 paintUV){
    float x=abs(p.x),y=p.y,z=p.z;
    vec2 st=vec2(x,y);
    float lit=smoothstep(-.18,.11,nl);
    float rim=1.-smoothstep(.02,.86,facing);
    if(id==2) {
      // Face breaks softly at the temples. Retain the vertex-painted cheek hue.
      float front=smoothstep(7.,31.,z);

      float side=.75*rim+.25*(1.-lit);
      vec3 face=mix(c,vec3(1.,.967,.949),.432);
      vec3 sh=vec3(.841,.698,.781);
      face=mix(face,sh,.234*side+.10*(1.-smoothstep(-.52,.09,nl)));
      float brow=band(y,104.1,.87+2.18*band(x,17.,15.))*band(x,15.,13.);
      float cheek=spot(st,vec2(19.,118.54),vec2(10.9,4.1));
      float soft=band(y,110.,8.)*band(x,16.,12.);
      face=mix(face,vec3(.759,.499,.6),front*(.044*soft+.156*brow));
      face=mix(face,vec3(1.,.67,.727),cheek*.114*front);
      float stripe=abs(fract(x*.434+y*.28)-.5);
      face=mix(face,vec3(.92,.49,.559),front*.044*cheek*band(y,118.9,1.44)*(1.-smoothstep(.034,.127,stripe)));
      float nose=spot(st,vec2(.43,121.02),vec2(.89,.44));
      face=mix(face,vec3(.787,.432,.491),nose*front*.179);
      face+=vec3(.019,.032,.039)*front*spot(st,vec2(.12,118.97),vec2(1.57,.65));
      face=mix(face,vec3(.923,.611,.689),.112*front*spot(st,vec2(.2,131.15),vec2(2.91,.57)));
      face=mix(face,vec3(.93,.76,.858),(.37*band(y,95.,9.6)+.131*smoothstep(21.,28.,x))*front);
      return face;
    }
    if(id==3)return mix(vec3(.857,.571,.64),vec3(1.,.819,.822),.15+.42*lit+.35*facing);
    if(id==4){
      float glint=spot(paintUV,vec2(.333,.838),vec2(.115,.05));
      return mix(vec3(.994,.703,.738),vec3(1.,.923,.916),lit*.433+glint*.61);
    }
    if(id==5){
      float tip=smoothstep(.084,.941,paintUV.y);
      float lower=1.-smoothstep(.045,.69,paintUV.x), lateral=band(paintUV.x,.49,.15);
      float joint=band(paintUV.y,.41,.063)+band(paintUV.y,.63,.042);
      vec3 c=mix(vec3(1.,.949,.934),vec3(.962,.641,.709),.036+.477*tip+.122*joint+.112*rim);
      vec3 shade=vec3(.845,.617,.713)+vec3(.084,.073,.06)*(1.-tip);
      c=mix(c,shade,clamp(.21*lower+.082*lateral+.18*rim+.448*(1.-smoothstep(-.34,.168,nl)),0.,.96));
      float cuticle=band(paintUV.y,.76,.063);
      c=mix(c,vec3(.849,.584,.684),.12*cuticle*lower+.036*tip*joint);
      return c;
    }
    float joint=(.62*band(y,270.,17.)+.6*band(y,359.,9.))*smoothstep(52.,80.,x);
    float hand=smoothstep(346.,408.,y)*smoothstep(93.,124.,x);
    float knees=band(y,534.,21.)*(1.-smoothstep(45.,61.,x));
    float collar=(1.-smoothstep(25.,47.,x))*band(y,154.,24.);
    float detail=clamp(.31*joint+.51*hand+.175*knees+.09*band(y,724.,15.),0.,1.);
    vec3 sun=mix(c,vec3(1.,.972,.956),.43);
    vec3 shade=mix(vec3(.925,.758,.798),vec3(.805,.673,.77),.51*collar+.22*rim);
    vec3 skin=mix(shade,sun,.07+.68*lit+.25*smoothstep(-.43,.72,nl));
    skin=mix(skin,vec3(.984,.702,.728),.193*rim+detail);
    skin+=vec3(.018,.038,.04)*smoothstep(.86,.94,nl)*(1.-detail);
    skin=mix(skin,vec3(.79,.642,.742),.27*collar);
    return skin;
  }
  vec3 eyePaint(int id,vec3 c,vec2 uv,vec3 p) {
    if(id==50){
      float crease=1.-smoothstep(.021,.4,uv.y);
      vec3 sclera=mix(vec3(1.,.983,.99),vec3(1.,.925,.915),smoothstep(.59,1.,uv.y));
      return mix(sclera,vec3(.694,.58,.733),crease*.68+.29*pow(abs(uv.x-.5)*2.,4.));
    }
    if(id==51) {

      float lashQ=clamp((abs(p.x)-9.48)/18.86,0.,1.);
      float yclose=mix(108.36,106.22,lashQ)+4.74*pow(max(0.,sin(3.14159265*lashQ)),.803);
      uv.y=mix(uv.y,.5+(yclose-110.09)/13.06,.888*lid);
      vec3 crystal=paper(texture(iris,uv).rgb)*(1.-lid*.192);
      return mix(crystal,vec3(1.,.943,.954),smoothstep(.695,.935,uv.y)*.78);
    }
    if(id==52)return vec3(1.);
    if(id==53){
      float thin=smoothstep(105.8,111.89,p.y);
      vec3 kohl=mix(vec3(.193,.121,.247),vec3(.374,.224,.348),.78*band(abs(p.x),10.,7.6));
      return mix(kohl,vec3(.881,.708,.747),thin*.905+.04*band(abs(p.x),7.,3.4));
    }
    if(id==54)return mix(c,vec3(.91,.784,.857),.23);
    if(id==55)return vec3(.999,.908,.9);
    float lip=band(abs(p.x),1.68,1.18);
    return mix(vec3(.992,.906,.889),vec3(.638,.418,.536),lip*.663);
  }


  float brush(float u,float halfWidth) {
    float fw=max(fwidth(u),.001);
    float d=abs(fract(u+.5)-.5);
    return (1.-smoothstep(halfWidth-.5*fw,halfWidth+.5*fw,d))*
           smoothstep(0.,.66,max(0.,.816-fw));
  }
  // Width and coverage of a tapered brush expressed across a lock, including
  // subpixel coverage at full figure scale.
  float stroke(float t,float radius) {
    float aa=max(.0002,.54*fwidth(t));
    return (1.-smoothstep(max(.0,radius-aa),radius+aa,abs(t)))*min(1.,radius/aa);
  }
  vec3 locks(int id,vec3 pigment,vec3 p,vec2 uv,vec3 N,float nl,float hl){
    float v=uv.y,tag=floor(uv.x*.5),u=uv.x-tag*2.-.25;
    float seed=fract(tag*.381966),phase=6.283185*seed;
    float a=u*6.283185;
    float t=cos(a);
    float ndot=clamp(N.z,0.,1.);
    float across=sin(a);
    float radial=abs(t);
    float x=abs(p.x);
    float y=p.y;
    float nape=smoothstep(92.,214.,y);
    float behind=1.-smoothstep(-59.,-13.,p.z);
    float bang=smoothstep(18.,35.,p.z)*(1.-smoothstep(98.,144.,y));
    float cool=band(x,24.,24.)*band(y,136.,43.)*(1.-smoothstep(-33.,12.,p.z));
    float depth=clamp(.53*nape+.478*smoothstep(230.,392.,y)+.34*cool,0.,1.);
    float tip=smoothstep(.71,1.,v);
    float soft=.296*smoothstep(-.47,.26,nl)+.327*smoothstep(-.14,.48,nl)
             +.215*smoothstep(-.37,.86,nl)+.162*ndot;
    float sideWave=smoothstep(37.,83.,abs(p.x))*smoothstep(96.,187.,y);
    float silver=id==31?.933:0.;
    vec3 silk=mix(pigment,vec3(1.,.996,1.),.645+.076*silver);
    vec3 shadow=mix(vec3(.843,.816,.914),vec3(.617,.546,.751),depth);
    vec3 col=mix(shadow*mix(vec3(1.),pigment,.29),silk,.17+.83*soft);
    // Diffuse anisotropic gloss. Broad bands taper and curve across the
    // underpainting; narrow lines split from the same longitudinal stroke.
    float curve=.4*sin(v*6.28+phase)+.11*sin(v*12.56-phase);
    float line=t+.27*curve+.083*across*cos(phase*3.12);
    float light=band(line,.176-.42*seed,.389)*(.68+.28*sin(v*14.+phase));
    float spindle=sin(v*5.62+phase);
    float strand=band(line,-.53+.92*seed,.076+.099*spindle*spindle);
    float fold=band(line,.49-.97*seed,.164+.094*spindle);
    vec3 ink=mix(vec3(.658,.574,.753),vec3(.513,.436,.681),depth);
    float rim=pow(1.-ndot,2.8);
    float edge=.48*pow(radial,9.)+.52*rim;
    float recess=.13*fold+.083*strand+.176*edge+.119*(1.-soft);
    float fade=.54+.616*depth+.134*tip;
    col=mix(col,ink,fade*recess+.051*tip+.18*cool);
    float crest=band(y+.217*x,75.,16.7)*(.38+.43*bang);
    float glint=band(N.y+.1*N.x,.119,.195)*.147+.086*smoothstep(.85,.992,hl);
    col=mix(col,vec3(1.),min(.79,.33*light+.071*strand+glint+crest*.38+.078*bang));
    float taper=.52+.4*cos(v*7.31-phase);
    float pen=stroke(line+.373+.16*curve,.024+.017*taper)
             +stroke(t-.471-.42*curve,.036-.019*taper)*.8;
    float comb=brush(u*11.+.43*curve,.029)+.8*brush(u*16.+.53*curve,.023);
    float bristle=stroke(t-.097+.52*curve,.126*taper+.007)
             +.78*brush(7.*u+.185*curve,.082)+.746*brush(14.*u-.084+.2*curve,.03);
    float mask=min(1.,.175+depth*.61+tip*.622+bang*.39);
    col=mix(col,ink,(.317*pen*taper+.179*comb)*mask);
    col=mix(col,vec3(1.),min(.691,bristle*.508)*(.7+.29*tip));
    float backlight=behind*smoothstep(105.,294.,y);
    float pencil=stroke(line-.41+.39*curve,.072)*taper+.38*stroke(t+.67*curve,.038);
    float pool=band(v,.879,.176)*(.32+.725*seed);
    float depthstroke=band(line,.341,.214)*(.43+.52*spindle);
    col=mix(col,vec3(.564,.498,.731),backlight*(.15*pool+.149*depthstroke+.129*edge+.291*pencil));
    col=mix(col,vec3(1.),backlight*bristle*.38);
    // Slightly darker lining in the hollows between the outer waves.
    // Pull highlights into long, broken strokes along the moving ribbons.
    float wash=band(y,362.,71.)*behind;
    float hollow=(1.-silver)*smoothstep(57.,96.,-p.z)*smoothstep(196.,365.,y);
    col=mix(col,vec3(.601,.533,.762),.119*wash+.135*hollow+.066*edge*sideWave);
    float ribbon=band(line,.122,.884)*(.635+.24*sin(v*9.+phase));
    col=mix(col,vec3(1.,.992,1.),silver*sideWave*(.34*ribbon+.136));
    float poolLight=band(t+.47*curve,.045,.234)*behind;
    col=mix(col,vec3(1.),.205*wash*poolLight);
    // A cool, short pair of creases beside the whorl at the hairline.
    if(p.z>17. && y<67.){
      float shape=y-49.45+1.18*x-.164*x*x;
      float part=band(shape,0.,1.02+.164*x)*band(x,5.82,4.73);
      float line=band(shape,-.69,.38+.052*x)*band(x,5.54,6.6);
      float divide=band(p.x-.15,0.,.724)*band(y,44.,4.69);
      col=mix(col,vec3(.586,.495,.769),(.614*part+.197*line+.232*divide)*smoothstep(17.,24.,p.z));
    }
    return col;
  }

  float stitch(float x,float width) {
    float a=max(.005,.57*fwidth(x));
    return 1.-smoothstep(width-a,width+a,abs(x));
  }

  vec3 opalScale(int id,vec2 uv,vec3 p,float face,float nl,float hl){
    float level=smoothstep(391.,762.,p.y);
    vec3 dye=id==45?paper(texture(scales,uv).rgb):vec3(.965,.942,.991);
    float diffuse=.28*smoothstep(-.48,.11,nl)+.336*smoothstep(.012,.349,nl)
                 +.27*face+.114*smoothstep(.21,.88,nl);
    float ridge=(1.-face)*(1.-face);
    vec3 pearl=mix(vec3(.688,.64,.817),vec3(1.013,1.01,1.012),diffuse);
    pearl-=vec3(.048,.056,.018)*level;
    vec3 c=mix(dye,vec3(1.,.996,1.),.06+.089*smoothstep(.68,.95,hl))*pearl;
    c=mix(c,vec3(.627,.554,.747),ridge*.421);
    c+=.065*pow(max(.0,hl),17.);
    // Hair occludes the first rows. At the turn, the large opal scales
    // gradually become a finer glistening texture on the underside.
    float recess=1.-smoothstep(395.,466.,p.y+.47*abs(p.x));
    float notch=(1.-smoothstep(429.,511.,p.y))*smoothstep(.09,.34,1.-dye.g);
    c-=vec3(.195,.216,.123)*recess+vec3(.105,.12,.079)*notch;
    if(id==44) {
      c=mix(c,vec3(.965,.923,.976),.109);
      c-=vec3(.108,.132,.079)*ridge;
    }
    return c;
  }


  vec3 silverwork(int id,vec3 c,vec2 uv,vec3 n,float nl,float h,vec3 pos){
    float front=clamp(n.z,0.,1.);
    float spec=smoothstep(.856,.912,h)*.56+.17*smoothstep(.517,.597,h);
    float stripe=.23*band(n.x+.31*n.y,-.41,.135)+.26*band(n.x+.14*n.y,.75,.093);
    float tone=.38*smoothstep(-.29,.13,nl)+.24*front+.12+.18*spec+stripe;
    float edge=1.-smoothstep(.295,.647,front);
    vec3 pearl=mix(vec3(.348,.311,.467),vec3(.999,.988,1.),tone);
    vec3 bright=vec3(1.,.963,.943);
    vec3 graphite=vec3(.225,.172,.294);
    if(id==60){
      float twist=sin(6.28318*(uv.y+1.5*uv.x));
      vec3 cable=mix(graphite,vec3(.941,.917,1.),.46*front+.26*smoothstep(-.33,.4,twist)+.19*spec);
      return cable;
    }
    if(id==61){
      float v=uv.y;
      float glint=smoothstep(.6,.93,front+.44*n.x);
      float thread=brush(16.*uv.x+.1*v,.087);
      vec3 cords=mix(vec3(.513,.464,.628),vec3(.992,.964,1.),.74*front+.23*glint);
      cords-=.203*thread;
      float border=stitch(v-.917,.017)+stitch(v-.976,.014)+stitch(v-.238,.014);
      cords=mix(cords,graphite,.76*min(1.,border));
      if(v<.271){
        cords=mix(pearl,bright,.19);
        cords=mix(cords,graphite,.88*min(1.,stitch(v-.24,.024)+stitch(v-.09,.029)));
      }
      return mix(cords,graphite,.82*edge);
    }
    if(id==28){
      vec3 enamel=mix(vec3(.71,.652,.813),vec3(1.,.989,1.),smoothstep(.25,.82,front));
      vec2 q=(uv-.5)*27.59;
      vec3 rolled=paper(texture(braid,uv).rgb);
      float relief=1.-smoothstep(.042,.104,length(fwidth(uv)));
      vec3 ribbon=enamel*mix(vec3(1.),clamp(rolled,vec3(.57),vec3(1.)),.837*relief);
      float dome=length(q);
      float gleam=band(q.x,-.73,.566)*band(q.y,-.68,.48);
      vec3 crystal=mix(vec3(.999,.986,1.),vec3(.735,.661,.818),.85*smoothstep(.65,2.5,dome));
      crystal+=.148*gleam-.054*(q.x+q.y)*.5;
      return mix(mix(ribbon,bright,.095*spec),crystal,1.-smoothstep(2.13,2.49,dome));
    }
    if(id==29){
      float glint=.44*band(n.x+n.y*.31,-.3,.265)*smoothstep(.73,.9,h);
      vec2 q=uv-.5;
      float polish=band(q.x+.476*q.y,-.207,.088)+.71*band(q.x+.476*q.y,.154,.123);
      return mix(vec3(.221,.17,.26),vec3(.57,.499,.647),.79*glint+.182*front+.219*spec+.193*polish);
    }
    if(id==24||id==25||id==62){
      vec3 base=(id==24?vec3(.558,.474,.72):vec3(.722,.656,.826));
      float ref=.34*smoothstep(.1,.26,nl)+.21*smoothstep(.74,.81,front)+.35*spec+.12;
      vec3 gem=mix(base,vec3(1.,.999,1.),clamp(ref,0.,1.));
      gem+=.18*smoothstep(.86,.9,h);
      return mix(gem,graphite,.62*edge);
    }
    if(id==26)pearl=mix(pearl,vec3(1.,.986,.996),.52+spec*.41);
    if(id==23)pearl=mix(pearl,vec3(1.,.843,.643),.53);
    if(id==22)pearl=mix(graphite,pearl,.46);
    if(id==21)pearl=mix(vec3(1.,.987,1.),pearl,.603);
    if(id==20)pearl=mix(graphite,pearl,.82);
    return mix(pearl,graphite,edge*.62);
  }


 uniform sampler2D brocade;
 vec3 satin(vec3 dye,vec3 n,float nl,float hl,bool lining){
   float facing=clamp(n.z,0.,1.);
   float light=.31*smoothstep(-.48,.08,nl)+.375*smoothstep(.018,.263,nl)
              +.14*smoothstep(-.22,.56,nl)+.085*facing+.09;
   float glaze=.132*smoothstep(.821,.962,hl)+.064*band(n.x,.18,.225);
   vec3 low=vec3(.712,.665,.833),mid=vec3(.912,.901,.974);
   vec3 shade=mix(low,mid,smoothstep(.15,.643,light));
   vec3 factor=mix(shade,vec3(1.,1.,1.),smoothstep(.569,.92,light));
   factor+=glaze*.124;
   if(lining)factor*=vec3(.91,.896,.975);
   return dye*factor;
 }
 vec3 dress(vec2 uv,vec3 p,vec3 n,float nl,float hl,bool front){
   vec3 dye=paper(texture(brocade,uv).rgb);
   float h=p.y,x=abs(p.x);
   bool skirt=uv.y>896./1536.;
   if(skirt) dye=mix(vec3(.998,.991,1.),dye,front?.741:.163);
   vec3 color=satin(dye,n,nl,hl,!front&&skirt);
   if(uv.y<624./1536.){
     float chest=smoothstep(17.,47.,p.z)*band(h,224.,45.);
     // A slightly arched shadow, with two lighter tension folds beneath it.
     float line=h-229.8-.586*x+.0145*x*x+.48*sin(p.x*.229);
     float dart=band(line,0.,4.46)+.43*band(line,6.62,2.16);
     float bandLight=band(line,4.61,1.65)+.32*band(line,-6.62,1.8);
     float occ=smoothstep(28.,45.,x);
     vec3 pigment=mix(color,dye,.426*chest);
     color=mix(pigment,vec3(.66,.607,.806)*dye,.375*min(1.,dart)*chest);
     color+=.047*bandLight*chest;
     color=mix(color,dye*vec3(.79,.736,.878),.301*band(h,278.,28.)*(.86*occ+.6*(1.-n.z)));
   } else if(uv.y<784./1536.) {
     color=mix(color,vec3(.643,.566,.736)*dye,.51*band(h,143.,8.42));
   } else if(!skirt) {
     color*=.935+.094*n.z;
   } else {
     // Folds pulled in toward the two brooches at the hips.
     float v=smoothstep(374.,784.,h);
     float u=uv.x;
     float ph=6.2831853*u*12.6+v*3.+1.18*sin(23.87*u+v*3.)+.4*sin(50.25*u-v*2.);
     // Pale reflection along the fold, paired with a narrower lilac half tone.
     float satinFold=.57*band(cos(ph),-.87,.393)+.53*band(cos(ph+.525),-.986,.192);
     float backShade=front?.61:1.;
     float occupancy=.72+.28*smoothstep(393.,531.,h);
     color=mix(color,vec3(.798,.741,.906)*dye,.49*backShade*occupancy*satinFold*smoothstep(374.,464.,h));
     color+=.014*band(cos(ph),.83,.35);
     // Bias tension at the clasp drops into a fan of staggered chevrons.
     // Use rest coordinates so that the folds travel with the train.
     float facing=smoothstep(22.,51.,p.z);
     float waist=(1.-smoothstep(382.,423.,h))*facing;
     float g=h+.0135*x*x-.151*p.x;
     float key=h+.013*x*x;
     float fold=.82*band(g,344.,4.5)+.68*band(g,357.,4.43)
           +.66*band(key,328.,3.03)+.51*band(key+.31*p.x,335.,3.27);
     float shine=band(g,350.,3.15)+.55*band(g,364.,3.67)+.55*band(key,332.,2.3);
     color=mix(color,vec3(.758,.695,.838)*dye,fold*waist*.459);
     color+=vec3(.032,.045,.039)*shine*waist;
     float centre=p.x-2.27-.052*(h-377.);
     float arc=sqrt(centre*centre+33.)-4.79;
     float tension=(1.-smoothstep(27.,49.,x))*facing*smoothstep(334.,363.,h);
     float upper=h+.771*arc+.0084*x*x-.191*p.x;
     float lower=h+1.72*arc+.0091*x*x-.123*p.x;
     float vcut=.74*band(upper,378.,4.53)+.785*band(lower,408.,6.16)
           +.66*band(lower+.72*arc-.164*p.x,444.,8.96);
     float crease=band(upper,381.7,1.54)+band(lower,412.7,1.73)+.31*band(lower+.72*arc-.164*p.x,452.,2.7);
     float highlight=band(upper,385.6,3.4)+band(lower,417.7,4.1)+band(lower+.72*arc-.164*p.x,456.,6.9);
     color=mix(color,dye*vec3(.744,.68,.846),(.437*vcut+.129*crease)*tension);
     color+=highlight*tension*vec3(.055,.066,.054);
     // Folds narrowing towards the split. The light ridge is offset
     // from the shadow to preserve a bright, graphic edge when zoomed out.
     float span=smoothstep(361.,439.,h)*(1.-smoothstep(581.,757.,h))*facing;
     float bias=p.x-2.2-.156*(h-430.)+4.3*sin((h-427.)*.022);
     float lobe=bias+.035*(h-422.);
     float drape=.59*band(lobe,4.9,6.23)+.57*band(bias,23.,5.11)+.58*band(bias,-16.,3.94);
     float lustre=.84*band(lobe,11.,4.15)+.68*band(bias,30.5,4.93)+.77*band(bias,-11.2,2.63);
     color=mix(color,dye*vec3(.764,.715,.893),.404*span*drape);
     color+=vec3(.042,.048,.04)*span*lustre;
   }
   return color;
 }


 vec3 draping(int id,vec2 uv,vec3 p,vec3 n,float nl,float hl,bool outward){
   float u=uv.x,v=uv.y;
   vec3 pearl=vec3(1.,.991,1.);
   vec3 lilac=vec3(.752,.686,.848);
   vec3 lining=vec3(.917,.888,.978);
   vec3 dye=pearl;
   float sheen=0.,thread=0.;
   float end=min(v,1.-v);
   float width=min(u,1.-u);
   if(id==64){
     float ridge=24.94*u+sin(p.y*.017)+sin(u*11.+1.2);
     dye=mix(pearl,lilac,.39*band(cos(ridge),-.92,.51));
     sheen=.061*band(cos(ridge),.736,.265);
     thread=stitch(1.-v,.00175)+.61*stitch(1.-v-.008,.0013);
   }else if(id==65){
     float fold=sin(13.84*u+2.6*v);
     dye=mix(lining,pearl,.725*band(fold,.652,.536));
     thread=.68*stitch(1.-v,.002);
   }else if(id==66){
     // Double-sided spiral ruffles. The rolled edge has a pale satin rim
     // running just inside a fine cool shadow.
     dye=mix(lining,pearl,.49+.51*smoothstep(.013,.82,u));
     sheen=.052*band(u,.697,.241)+.089*band(u,.949,.017);
     thread=stitch(1.-u,.023)+.22*stitch(1.-u-.076,.013);
   }else if(id==67){
     dye=mix(lining,pearl,.29+.71*smoothstep(.01,.571,v));
     thread=stitch(1.-v,.021)+.30*stitch(v-.107,.022);
     sheen=.063*band(v,.905,.044);
   }else if(id==68){
     float wave=25.133*u+1.53-.737*v+.462*sin(12.566*u+.27);
     float fall=cos(wave+.18);
     dye=mix(lining,pearl,.665+.324*fall);
     sheen=.073*band(cos(wave),.72,.4);
     thread=.857*stitch(1.-v,.011)+.28*stitch(v-.967,.006);
   }else if(id==69){
     dye=mix(lining,pearl,.936);
     float bandEdge=stitch(width-.386,.006);
     float trim=stitch(width-.424,.007);
     thread=bandEdge+.67*trim;
     sheen=.071*band(v,.818,.135);
   }
   vec3 c=satin(dye,n,nl,hl,!outward);
   c+=sheen*(.29+.71*smoothstep(-.56,.45,nl));
   if(id==69)c=mix(c,vec3(.999,.986,1.),.60*(1.-smoothstep(.187,.42,width)));
   if(!outward&&id!=69)c*=vec3(.949,.925,.998);
   return mix(c,vec3(.489,.412,.589),.624*min(1.,thread));
 }

    uniform sampler2D nearestZ;
    void main(){
        float nearest=texelFetch(nearestZ,ivec2(gl_FragCoord.xy),0).r;
        if(clamp(.5+eyeZ/3400.,.0001,.999)>nearest+.000002){
            discard;
            return;
        }
    vec3 N=normalize(normalV); if(!gl_FrontFacing)N=-N;
    if(N.z<0.)N=-N;
    int id=int(floor(materialId+.5));
    vec3 c=paper(base);
    float ink=1.;
    vec3 L=normalize(keyL);
    float nl=dot(N,L);
    float face=clamp(N.z,0.,1.);
    float lit=smoothstep(.07,.22,nl);
    float halfLit=smoothstep(-.38,-.14,nl);
    float edge=pow(1.-face,3.);
    vec3 lavender=vec3(.712,.662,.829);
    float hl=dot(normalize(L+vec3(0.,0.,1.)),N);
    // Design ramps in display space. The offscreen target is untagged RGBA8.
    vec3 p=vec3(bindPos.x*400.,820.-bindPos.y*400.,bindPos.z*400.);
    if(id<=5){
      c=skinPaint(id,c,p,nl,face,tex);ink=id==2?.595:(id>=4?.725:.856);
    } else if(id==57){
      c=mix(vec3(.431,.124,.236),vec3(.985,.493,.582),smoothstep(.18,.814,tex.y));
      c=mix(c,vec3(.998,.924,.895),.87*(1.-smoothstep(.07,.16,tex.y)));
      ink=.04;
    } else if(id==70){
      c=mix(vec3(.439,.361,.617),vec3(.788,.719,.881),.16+.51*lit+.24*face);
      c+=.085*band(tex.y,.943,.023);ink=.79;
    } else if(id>=50&&id<=56){
      if(lid>.952&&(id==50||id==51))discard; c=eyePaint(id,c,tex,p);ink=.055;
    } else if(id==63) {
      c=dress(tex,p,N,nl,hl,gl_FrontFacing);ink=.79;
    } else if(id>=64&&id<=69) {
      c=draping(id,tex,p,N,nl,hl,gl_FrontFacing);ink=id==66?.904:.837;
    } else if(id==27) {
      vec4 jewel=texture(braid,tex);
      if(jewel.a<.46)discard;
      c=paper(jewel.rgb);ink=.53;
    } else if((id>=20&&id<30)||(id>=60&&id<=62)){
      c=silverwork(id,c,tex,N,nl,hl,p);
      ink=.94;
    } else if(id>=30&&id<40){
      c=locks(id,c,p,tex,N,nl,hl);
      ink=.671;
    } else if (id==43) {
      float u=tex.x, v=tex.y;
      float border=min(u,1.-u);
      float root=1.-smoothstep(102.,121.,abs(p.x));
      float fold=mix(.069,.128,1.-v);
      float tension=band(border,.004,fold)*(.66+.33*v);
      float vein=band(border,.119,.019)+.49*band(border,.158,.016);
      // A restrained shadow, deepest under the hook, diffuses towards the
      // scallop. Carry colour down the radial fibres of the membrane.
      float fan=(u-.12)*3.141593;
      float strain=(.62*sin(7.*fan+v*.36)+.41*cos(13.*fan-1.22*v))*sin(u*3.141593);
      float h=clamp((p.y-176.)/118.,.0,1.);
      float light=smoothstep(.025,.936,v-.033*sin(fan)-.019*strain);
      light=.72*light+.28*smoothstep(.11,.947,h);
      light=light*(1.-.174*root);
      vec3 mid=vec3(.772,.725,.874);
      vec3 violet=mix(vec3(.638,.587,.77),mid,smoothstep(.0,.53,light));
      violet=mix(violet,vec3(.962,.923,.971),smoothstep(.295,1.,light));
      c=mix(c,violet,.775);
      c+=vec3(.013,.01,.01)*strain+.021*vein;
      c=mix(c,vec3(.521,.47,.663),.251*tension);
      c-=.046*band(border,.033,.013);
      c+=.023*smoothstep(.38,.71,nl)+.027*band(v,.851,.052)*smoothstep(.26,.41,u);
      c=mix(c,vec3(.48,.398,.626),.47*stitch(v-1.,.009));
      ink=.992;
    } else if(id==46){
      float radius=pow(1.-face,1.5);
      vec2 xy=vec2(abs(p.x),p.y);
      float knuckle=spot(xy,vec2(146.,173.25),vec2(10.,12.))
                    +spot(xy,vec2(105.,230.83),vec2(10.,8.))
                    +spot(xy,vec2(191.,200.),vec2(7.,8.));
      c=mix(vec3(.817,.77,.907),vec3(1.,.992,1.),.24+.68*smoothstep(-.45,.68,nl));
      c=mix(c,vec3(.555,.497,.674),.597*radius);
      c+=vec3(.028)*smoothstep(.816,.934,hl);
      c=mix(c,vec3(.911,.89,.966),.47*knuckle);
      c-=.101*band(knuckle,.512,.131);
      c+=.058*band(knuckle,.74,.114);
      ink=.856;
    } else if (id==45||id==44) {
      c=opalScale(id,tex,p,face,nl,hl);
      ink=id==44?.991:.927;
    } else {
      vec3 light=mix(c,vec3(1.,.995,1.),.49);
      vec3 shadow=c*lavender;
      if(id==14)light=c;
      if(id==40)light=mix(c,vec3(1.),.21);
      if((id==10||id==11||id==13)&&!gl_FrontFacing) {
        light*=vec3(.88,.845,.96);
        shadow*=vec3(.87,.84,.93);
      }
      float tone=.12+.27*halfLit+.52*lit+.09*max(0.,nl);
      c=mix(shadow,light,tone);
      c+=vec3(.034,.034,.025)*smoothstep(.84,.90,hl);
      if(id==40){
        float ridge=(1.-tex.y)*10.6+tex.x;
        float edge=abs(fract(ridge+.5)-.5);
        c=mix(c,vec3(.999,.973,.993),.068+.131*face);
        c*=1.-.103*stitch(edge,.043);
        c+=.042*stitch(edge-.107,.069);
        c=mix(c,vec3(.518,.445,.624),.33*pow(1.-face,2.1));
      }
    }

    if(woven>0&&panelID>0&&bindPos.y<.68){
        vec3 dx=dFdx(wpos),dy=dFdy(wpos);
        int first=panelID==1?0:(panelID==2?5:7);
        int end=panelID==1?5:first+2;
        for(int j=first;j<end;j++){
            vec4 a=stamp[3*j],b=stamp[3*j+1],d=stamp[3*j+2];
            vec3 local=wpos-a.xyz;
            vec3 rest=(bindPos*400.)-vec3(a.w,b.w,d.w);
            if(dot(local,local)>731.||dot(rest,rest)>1860.)continue;
            vec2 tie=vec2(dot(local,b.xyz),dot(local,d.xyz));
            if(max(abs(tie.x),abs(tie.y))>=.506)continue;
            vec4 knot=textureGrad(braid,.5+tie,
                      vec2(dot(dx,b.xyz),dot(dx,d.xyz)),
                      vec2(dot(dy,b.xyz),dot(dy,d.xyz)));
            float a0=smoothstep(.16,.77,knot.a)*(1.-smoothstep(500.,731.,dot(local,local)));
            vec3 thread=paper(knot.rgb)*(.902+.074*lit+.037*face);
            c=mix(c,thread,a0);
            ink=mix(ink,.57,a0);
        }
    }
    float rearLit=smoothstep(-.09,.93,dot(rimL,N));
    float fresnel=pow(1.-face,1.87);
    float edging=(.82*rearLit+.14+.21*max(0.,N.y))*fresnel;
    float sh=1.-smoothstep(-.76,.41,nl);
    float warmth=(id<=5||id>=50&&id<58)?.50:1.;
    vec3 tint=mix(vec3(1.),silkTint,warmth);
    c=c*tint+ambient*warmth*(.4+.58*sh)*(.12+c);
    float occlusion=transmission(wpos,nl);
    float filterScale=id<=5?.64:(id>=50&&id<=57?.14:(id>=30&&id<40?.81:.943));
    if(id==1)filterScale*=mix(.66,1.,smoothstep(123.,211.,p.y));
    vec3 shadeColor=castC*filterScale;
    if(id<6)shadeColor*=vec3(.86,1.04,1.21);
    c*=1.-shadeColor*(.168*sh+.914*occlusion);
    c+=glowLower*(.085+.135*max(0.,-N.y))*(1.-smoothstep(10.,369.,wpos.y))*(.31+fresnel);
    c+=rimC*(edging+.199*rearLit*rearLit)*rimPower;
    c+=rimC*.174*pow(max(.0,dot(N,normalize(vec3(-.632,.537,.84)))),17.)*max(.0,.92-nl);
    if(id==27||id>=20&&id<30||id>=60&&id<=62){
        float glimmer=pow(max(0.,dot(N,normalize(keyL+vec3(0.,0.,1.)))),33.);
        c+=rimC*(.24*glimmer+.09*fresnel)*(1.-.5*occlusion);
    }
    c+=.07*vec3(.968,.741,.543)*pow(max(dot(N,keyL),0.),11.)*warmth;
    gl_FragDepth=clamp(.5+eyeZ/3400.,.0001,.999);
    color=vec4(clamp(c,0.,1.),ink);
    }
