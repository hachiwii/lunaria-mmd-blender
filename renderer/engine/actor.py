"""The exhibit's cel ramps recompiled for a perspective film camera.
The isolated high-resolution character buffer uses a linear depth attachment.
"""

import os

os.environ.setdefault("LP_NUM_THREADS", "4")
import moderngl as gl
import numpy as np
import cv2
from meshdata import MeshData, ROOT
from camera import look

cv2.setNumThreads(2)
quad_v = """#version 430
out vec2 q;
void main(){
    q=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(q*2.-1.,0.,1.);
}"""
skin_v = """#version 430
uniform mat4 vp;
uniform mat3 view;
uniform vec3 center;
in vec3 pos,nor,ref;
in vec2 uv;
in vec4 pigment;
in float sheet;
flat out int panelID;
out vec3 normalV,base,bindPos,wpos;
out float materialId,eyeZ;
out vec2 tex;
void main(){
    normalV=view*nor;
    eyeZ=-(view*(pos-center)).z;
    base=pigment.rgb;tex=uv;
    panelID=int(sheet+.5);
    bindPos=ref/400.;
    wpos=pos;
    materialId=pigment.w;
    gl_Position=vp*vec4(pos,1.);
}"""


def skin_shader():
    return (ROOT / "scene/actor.glsl").read_text(encoding="utf-8")


# Gradient-compensated edges and contact darkening from the local film Z.
post_f = """#version 430
in vec2 q;
out vec4 col;
uniform sampler2D ink,dmap;
uniform vec2 dx,inset;
uniform float pixel,strength,shutterWeight;
uniform vec3 lineTone;
float depth(vec2 uv){return texture(dmap,uv).r*3400.;}
float hi(vec4 a){return max(max(a.x,a.y),max(a.z,a.w));}
vec4 tap(vec2 st,float z,vec2 a,vec2 b){
    return vec4(depth(st-a),depth(st+a),depth(st-b),depth(st+b))-z;
}
void main(){
    vec2 st=q*inset;
    float z=depth(st);
    vec2 a=vec2(dx.x,0),b=vec2(0,dx.y);
    vec4 dh=tap(st,z,a,b);
    if(z>3399.8){
        float w=min(1.,dot(smoothstep(vec4(420.),vec4(862.),-dh),vec4(.34)));
        col=vec4(lineTone*w,w)*(.78*strength*shutterWeight);
        return;
    }
    vec4 c=texture(ink,st);
    vec4 corner=tap(st,z,a+b,a-b);
    float r=clamp(pixel/.67,.5,1.73);
    float d=hi(max(vec4(0.),min(dh,abs(dh+dh.yxwz))));
    float e=hi(max(vec4(0.),min(corner,abs(corner+corner.yxwz))));
    float border=smoothstep(235.,802.,d);
    float edge=.8*smoothstep(2.92*r,11.43*r,d)+.2*smoothstep(4.4*r,17.*r,e);
    float weight=(.79*edge*c.a+.215*border)*strength;
    float seam=smoothstep(3.25*r,11.8*r,hi(-dh));
    vec2 slope=.5*vec2(dh.y-dh.x,dh.w-dh.z);
    slope*=1.-smoothstep(2.,5.32,abs(slope));
    vec4 s=vec4(-slope.x,slope.x,-slope.y,slope.y);
    float radius=clamp(7./pixel,2.,28.);
    float occ=0.;
    for(int i=0;i<3;i++){
        float ii=float(i);
        float rr=radius*(.51+.46*ii);
        float spin=ii*.62-.44;
        vec2 ex=rr*(a+b*spin),ey=rr*(b-a*spin);
        vec4 dz=-tap(st,z,ex,ey);
        vec4 horizon=rr*(s+spin*vec4(s.z,s.w,s.y,s.x));
        vec4 k=smoothstep(1.31,8.4,dz+horizon)*(1.-smoothstep(41.,132.,dz));
        occ+=dot(k,vec4(.28,.17,.18,.37))*(.466-.133*ii);
    }
    float ao=smoothstep(.001,.86,occ)*(.42+.58*c.a);
    c.rgb*=1.-ao*vec3(.235,.31,.19);
    c.rgb=mix(c.rgb,vec3(.34,.273,.446),.146*seam*c.a);
    col=vec4(mix(c.rgb,lineTone,min(.956,weight)),1.)*shutterWeight;
}"""


def output_name(v):
    return v.tobytes()


def mat(v):
    return np.ascontiguousarray(v.T, dtype="f").tobytes()


class Target:
    def __init__(self, ctx, w, h, depth=False, dtype="f1"):
        self.ctx = ctx
        self.w = w
        self.h = h
        self.color = ctx.texture((w, h), 4, dtype=dtype)
        self.color.repeat_x = self.color.repeat_y = False
        self.depth = ctx.depth_texture((w, h)) if depth else None
        if depth:
            self.depth.compare_func = ""
            self.depth.filter = gl.NEAREST, gl.NEAREST
            self.depth.repeat_x = self.depth.repeat_y = False
        self.fbo = ctx.framebuffer([self.color], depth_attachment=self.depth)

    def release(self):
        for x in (self.fbo, self.color, self.depth):
            if x:
                x.release()


def envlight(i=0):
    return dict(
        keyL=(-0.44, 0.70, 0.57),
        rimL=(0.58, 0.62, -0.45),
        silkTint=(1.0, 1.0, 1.0),
        ambient=(0.0, 0.0, 0.0),
        castC=(0.148, 0.181, 0.093),
        glowLower=(0.22, 0.61, 0.85),
        rimC=(0.99, 0.85, 0.52),
        rimPower=0.12,
        lineTone=(0.161, 0.107, 0.249),
    )


class Actor:
    def __init__(self, ctx, ss=1.62):
        self.ctx = ctx
        self.ss = ss
        self.mesh = MeshData()
        # Shade only fragments close to the resolved depth. Keep a small
        # tolerance for depth quantization, so the ordinary LESS depth test
        # still resolves tiny differences on seams and eye surfaces.
        self.prog = ctx.program(vertex_shader=skin_v, fragment_shader=skin_shader())
        # These two alpha tests must match the color shader. The fourth
        # pigment channel carries material IDs (including cutout jewelry).
        self.cover = ctx.program(
            vertex_shader=skin_v,
            fragment_shader="""#version 430
        uniform sampler2D braid;
        in vec2 tex;
        in float materialId,eyeZ;
        uniform float lid;
        void main(){
            int id=int(floor(materialId+.5));
            if(lid>.952&&(id==50||id==51))discard;
            if(id==27&&texture(braid,tex).a<.46)discard;
            gl_FragDepth=clamp(.5+eyeZ/3400.,.0001,.999);
        }""",
        )
        self.buffer = ctx.buffer(reserve=len(self.mesh.co) * 24, dynamic=True)
        self.vao = ctx.vertex_array(
            self.prog,
            [
                (self.buffer, "3f 3f", "pos", "nor"),
                (ctx.buffer(self.mesh.att), "3f 2f 4f", "ref", "uv", "pigment"),
                (ctx.buffer(self.mesh.sheet), "1f", "sheet"),
            ],
            ctx.buffer(self.mesh.indices),
        )
        self.depth_p = ctx.program(
            vertex_shader="""#version 430
            in vec3 pos;
            uniform mat4 vp;
            void main(){gl_Position=vp*vec4(pos,1.);}""",
            fragment_shader="#version 430\nvoid main(){}",
        )
        self.depth_vao = ctx.vertex_array(
            self.depth_p, [(self.buffer, "3f 12x", "pos")], ctx.buffer(self.mesh.indices)
        )
        self.zpass = ctx.vertex_array(
            self.cover,
            [(self.buffer, "3f 12x", "pos"), (ctx.buffer(self.mesh.att), "12x 2f 4f", "uv", "pigment")],
            ctx.buffer(self.mesh.indices),
        )
        self.cover["braid"].value = 1
        self.prog["nearestZ"].value = 5
        self.bodyshadow = ctx.depth_texture((1280, 1280))
        self.bodyshadow.compare_func = ""
        self.bodyshadow.repeat_x = self.bodyshadow.repeat_y = False
        self.bodyshadow.filter = gl.LINEAR, gl.LINEAR
        self.bodyFB = ctx.framebuffer(depth_attachment=self.bodyshadow)
        self.post = ctx.program(vertex_shader=quad_v, fragment_shader=post_f)
        self.final = ctx.vertex_array(self.post, [])
        self.tex = []
        for i, (num, name) in enumerate([(51, "iris"), (27, "braid"), (45, "scales"), (63, "brocade")]):
            im = self.mesh.textures[num]
            tex = ctx.texture(im.size, 4, im.tobytes(), internal_format=0x8C43)
            tex.repeat_x = tex.repeat_y = num == 45
            tex.build_mipmaps()
            tex.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
            self.tex.append(tex)
            self.prog[name].value = i
        self.stage = None

    def ensure(self, w, h):
        if self.stage and self.stage.w >= w and self.stage.h >= h:
            return
        if self.stage:
            w = max(w, self.stage.w)
            h = max(h, self.stage.h)
            self.stage.release()
            self.painted.release()
            self.zframe.release()
            self.zmap.release()
        self.stage = Target(self.ctx, ((w + 255) // 256) * 256, ((h + 255) // 256) * 256, True)
        self.painted = Target(self.ctx, self.stage.w, self.stage.h, dtype="f2")
        self.zmap = self.ctx.depth_texture((self.stage.w, self.stage.h))
        self.zmap.filter = gl.NEAREST, gl.NEAREST
        self.zmap.compare_func = ""
        self.zframe = self.ctx.framebuffer(depth_attachment=self.zmap)

    def draw(self, skinned, cam, light=None, *, window=None, weight=1.0, additive=False):
        ctx = self.ctx
        g = self.prog
        p = self.post
        if light is None:
            light = envlight()
        # Restrict the costly ink passes to actual bounds including flying silk.
        if window is None:
            pix = cam.project(skinned[:, :3])
            x0, y0 = np.maximum(0, pix.min(axis=0).astype("i") - 7)
            x1, y1 = np.minimum([cam.w, cam.h], pix.max(axis=0).astype("i") + 8)
        else:
            x0, y0, x1, y1 = window
        ww = int(x1 - x0)
        hh = int(y1 - y0)
        if ww < 1 or hh < 1:
            raise ValueError("Actor outside lens")
        w, h = round(ww * self.ss), round(hh * self.ss)
        self.ensure(w, h)
        self.rect = [int(x0), int(y0), ww, hh]
        self.region = (0, 0, w, h)
        drop = (int(x0), int(cam.h - y1), ww, hh)
        self.pose = skinned  # Central exposure is last, reuse it for the optional mirror.
        self.buffer.write(np.ascontiguousarray(skinned, dtype="f"))
        key = cam.view[:3, :3].T @ np.array(light["keyL"])
        lo = skinned[:, :3].min(0)
        hi = skinned[:, :3].max(0)
        focus = 0.5 * (lo + hi)
        vp = np.diag([1 / 571.0, 1 / 571.0, -1 / 675.0, 1.0]) @ look(focus + key * 675.0, focus)
        vp[2, 3] -= 1.0
        self.bodyFB.use()
        ctx.enable_only(gl.DEPTH_TEST)
        self.bodyFB.clear(depth=1.0)
        self.depth_p["vp"].write(mat(vp))
        self.depth_vao.render()
        self.bodyshadow.use(4)
        g["bodyShadow"].value = 4
        g["bodyVP"].write(mat(vp))
        for i, tx in enumerate(self.tex):
            tx.use(i)
        self.stage.fbo.use()
        ctx.viewport = self.region
        ctx.enable_only(gl.DEPTH_TEST)
        self.stage.fbo.clear(0, 0, 0, 0, depth=1.0)
        g["vp"].write(mat(cam.crop(drop)))
        g["view"].write(mat(cam.view[:3, :3]))
        g["center"].value = tuple(cam.target)
        g["lid"].value = getattr(self.mesh, "blink", 0.0)
        g["woven"].value = int(self.mesh.stamp is not None)
        if self.mesh.stamp is not None:
            g["stamp"].write(self.mesh.stamp)
        for key, value in light.items():
            if key in g:
                g[key].value = value
        self.zframe.use()
        ctx.viewport = self.region
        self.zframe.clear(depth=1.0)
        self.cover["vp"].write(mat(cam.crop(drop)))
        self.cover["view"].write(mat(cam.view[:3, :3]))
        self.cover["center"].value = tuple(cam.target)
        self.cover["lid"].value = getattr(self.mesh, "blink", 0.0)
        self.zpass.render()
        self.zmap.use(5)
        self.stage.fbo.use()
        ctx.viewport = self.region
        self.vao.render()
        ctx.disable(gl.DEPTH_TEST)
        self.painted.fbo.use()
        ctx.viewport = self.region
        self.stage.color.use(0)
        self.stage.depth.use(1)
        p["ink"].value = 0
        p["dmap"].value = 1
        p["dx"].value = (1.0 / self.stage.w, 1.0 / self.stage.h)
        p["inset"].value = (w / self.stage.w, h / self.stage.h)
        p["pixel"].value = cam.span / cam.h / self.ss
        p["strength"].value = min(1.12, 0.65 + 0.26 * self.ss)
        p["lineTone"].value = light["lineTone"]
        p["shutterWeight"].value = float(weight)
        if additive:
            ctx.enable_only(gl.BLEND)
            ctx.blend_func = gl.ONE, gl.ONE
        self.final.render(mode=gl.TRIANGLES, vertices=3)
        if additive:
            ctx.disable(gl.BLEND)
        return self.rect
