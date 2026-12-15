// Polygon-free cloud dome.  Compile with -fopenmp -O3 -ffast-math.
// Output transmittance integral, direct and scattered light, and distance.
// These are radiometric samples. Time-of-day colours are applied in sky.glsl.
#include <cstdio>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <omp.h>

struct v3{
    float x,y,z;
    v3 operator+(const v3 b)const{return {x+b.x,y+b.y,z+b.z};}
    v3 operator-(const v3 b)const{return {x-b.x,y-b.y,z-b.z};}
    v3 operator*(float b)const{return {x*b,y*b,z*b};}
};
inline float clamp01(float a){return std::max(0.f,std::min(1.f,a));}
inline float smooth(float x){x=clamp01(x);return x*x*(3.f-2.f*x);}
inline float mix(float a,float b,float x){return a+x*(b-a);}
inline float sq(float a){return a*a;}
inline v3 twist(v3 p){
    return {p.x*.8f+p.z*.6f,(p.z*.8f-p.x*.6f)*.59f+p.y*.8074f,
        (p.z*.8f-p.x*.6f)*.8074f-p.y*.59f};
}
inline float rnd(uint32_t &s){
    s^=s<<13;s^=s>>17;s^=s<<5;
    return float(s&0xffffff)/float(1<<24);
}
constexpr int N=64;
float table[N+1][N+1][N+1];
void init(){
    uint32_t seed=117015;
    for(int i=0;i<=N;++i)for(int j=0;j<=N;++j)for(int k=0;k<=N;++k){
        if(i==N||j==N||k==N)table[i][j][k]=table[i%N][j%N][k%N];
        else table[i][j][k]=rnd(seed)*2.f-1.f;
    }
}
inline float noise(v3 p){
    int i=(int)floorf(p.x),j=(int)floorf(p.y),k=(int)floorf(p.z);
    float x=smooth(p.x-i),y=smooth(p.y-j),z=smooth(p.z-k);
    const float *l=&table[i&(N-1)][j&(N-1)][k&(N-1)];
    constexpr int a=(N+1)*(N+1),b=N+1;
    return mix(mix(mix(l[0],l[1],z),mix(l[b],l[b+1],z),y),
               mix(mix(l[a],l[a+1],z),mix(l[a+b],l[a+b+1],z),y),x);
}
inline float base(v3 p){
    const float d=sqrtf(p.x*p.x+p.z*p.z);
    float h=-(p.y+3.85f)*.83f+noise({p.x*.21f-18.27f,p.y*.36f+10.3f,p.z*.21f-2.11f})*1.74f;
    h-=1.2f*(1.f-smooth(d/7.f));
    if(d>8.f&&p.y>-4.15f&&p.y<13.4f){
        v3 a={p.x*.118f+31.76f,p.y*.148f+38.4f,p.z*.118f+27.23f};
        float peaks=-.94f+2.53f*noise(a)+1.68f*noise(twist(a)*2.14f);
        float lev=mix(-3.28f,-1.30f,smooth((d-11.f)/16.f));
        peaks-=std::abs(p.y-lev)*(.535f-.245f*smooth((p.y-lev)*.9f));
        peaks+=.91f*noise({p.x/d*3.61f+1.12f,-2.62f,p.z/d*3.61f+38.22f});
        peaks-=std::max(0.f,22.f-d)*.38f+std::max(0.f,d-43.f)*.3f;
        h=std::max(h,peaks+.29f);
    }
    return h;
}
inline float detail(v3 p,float h,int oct){
    v3 q=twist(p)*.649f+v3{6.18f,3.3f,-9.41f};
    // Turbulent erosion leaves rounded, light-catching scales on the billows.
    float k=noise(q);
    q=twist(q)*2.19f;
    h+=1.0f*(.28f-std::abs(k-.31f))+.29f*k;
    h+=.65f*(.32f-std::abs(noise(q)+.03f));
    q=twist(q)*2.18f;
    h+=.35f*(.292f-std::abs(noise(q)));
    if(oct>3){
        q=twist(q)*2.23f;
        h+=.174f*(.313f-std::abs(noise(q)));
        q=twist(q)*2.13f;
        h+=.098f*(.303f-std::abs(noise(q)));
        if(oct>5){
            q=twist(q)*2.03f;
            h+=.048f*noise(q)+.026f*noise(twist(q)*1.97f);
        }
    }
    return h;
}
inline float rho(v3 p,int oct=3){
    float h=base(p);if(h<-.96f)return 0.f;
    return smooth((detail(p,h,oct)+.035f)*2.8f);
}
inline void sample(v3 dir,uint32_t s,uint8_t *dst,float quality){
    const v3 sun={-.53f,.51f,-.69f};
    float trans=1.f,light=0.f,sky=0.f,depth=0.f;
    float end=std::min(55.f,dir.y<0?-9.2f/dir.y:13.2f/dir.y);
    float dt=dir.y<-.14f?1.33f/(-dir.y):9.f;
    dt+=rnd(s)*.13f;
    for(float t=dt;t<end&&trans>.002f;){
        v3 p=dir*t;
        float h=base(p);
        if(h<-.75f){
            t+=std::min(1.11f,std::max(.14f,-h*.224f));
            continue;
        }
        float d=detail(p,h,7);
        if(d<-.14f){
            t+=std::min(.23f,.025f-d*.20f);
            continue;
        }
        float step=(.035f+.00165f*t)*quality;
        float m=clamp01((d+.085f)*2.47f);
        if(m>.0001f){
            float cov=trans*(1.f-expf(-step*6.47f*m));
            float sd=rho(p+sun*.16f,5)*.19f+rho(p+sun*.46f)*.43f+rho(p+sun*.98f)*.87f
                      +rho(p+sun*1.94f)*1.32f+rho(p+sun*3.45f)*1.73f+rho(p+sun*5.41f)*1.5f;
            float ambient=clamp01((p.y+6.25f)*.115f+.21f-.32f*rho(p+v3{0,.91f,0}));
            light+=cov*(.62f*expf(-sd*1.76f)+.38f*expf(-sd*.37f));
            sky+=cov*(ambient*.62f+.38f*(1.f-m));
            depth+=cov*t;
            trans-=cov;
        }
        t+=step*(.92f+.14f*rnd(s));
    }
    float a=1.f-trans;
    dst[0]=uint8_t(.5f+255.f*clamp01(a));
    dst[1]=uint8_t(.5f+255.f*clamp01(light));
    dst[2]=uint8_t(.5f+255.f*clamp01(sky));
    dst[3]=uint8_t(.5f+255.f*clamp01(depth/55.f));
}
int main(int argc,char **argv){
    if(argc<3)return 1;
    init();
    int w=atoi(argv[2]),h=w/2;
    float quality=argc>=4?atof(argv[3]):1.f;
    std::vector<uint8_t> out(4*w*h);
    double t0=omp_get_wtime();
    #pragma omp parallel for schedule(dynamic,1)
    for(int y=0;y<h;y++){
        float pitch=(.5f-(y+.5f)/h)*float(M_PI);
        float cost=cosf(pitch),sint=sinf(pitch);
        for(int x=0;x<w;x++){
            float a=((x+.5f)/w-.5f)*float(2.*M_PI);
            sample({sinf(a)*cost,sint,-cosf(a)*cost},uint32_t(1+y*w+x)*1610612741u,
                out.data()+(x+y*w)*4,quality);
        }
        if((y%256)==0)fprintf(stderr,"%d/%d at %.1f s\n",y,h,omp_get_wtime()-t0);
    }
    FILE *f=fopen(argv[1],"wb");
    fwrite(out.data(),1,out.size(),f);fclose(f);
    fprintf(stderr,"cloud pass %.2f seconds\n",omp_get_wtime()-t0);
}
