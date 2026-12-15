# 云阙蝶舞 · 独立三渲二渲染器

这是《云阙蝶舞》动作精修版使用的 Python、ModernGL 和 GLSL 渲染管线。它直接读取 [Yue.glb](../model/Yue.glb)、骨骼与表情轨迹、逐顶点动态、天空城和镜头数据，在本机离屏绘制。无需浏览器、Three.js、Blender、MMD 插件或额外下载模型。

## 第一次运行

以下命令均从仓库根目录执行。实测环境为 Linux x86-64、64 位 Python 3.11、EGL 和 OpenGL 4.3 以上。显卡驱动需提供对应的 OpenGL 支持。没有独立显卡的 Linux 主机也可使用 Mesa 的 llvmpipe，速度会慢一些。Windows 的 OpenGL 驱动可通过默认后端创建上下文，未做实机验证。macOS 系统 OpenGL 最高为 4.1，建议用 Linux 运行此管线，或使用原生 Blender 工程。

```sh
# Ubuntu / Debian 无头环境缺少 OpenGL 或 FFmpeg 时先安装系统依赖
sudo apt install libegl1 libgl1 libgl1-mesa-dri ffmpeg

python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r renderer/requirements.txt
python render.py --frame 225
```

打开 `renders/GLSL_00225.png` 查看结果。首次运行把 21 份资源从 [data](data/) 无损还原到仓库的 `cache/`，约占 1.78 GB。每个分块和解包后的文件都会核对 SHA-256。再次运行复用已展开的数据。空间不足时可以指定 `--cache /path/to/cache` 或设置 `LUNARIA_CACHE`。可以安全地移除生成的缓存，下一次会重新解包。

```sh
# 完整复检缓存并编译场景与着色器，无需跑整曲
python render.py --verify

# 在 Linux 的 Mesa 环境中用 CPU 绘制
LIBGL_ALWAYS_SOFTWARE=1 python render.py --frame 3079 --out renders/face.png

# 同一镜头单独渲染清晰倒影，再输出关闭人物倒影的画面
python render.py --frame 225 --reflection clear --out renders/clear.png
python render.py --frame 225 --reflection off --out renders/no-reflection.png

# 片尾署名及同帧无字版
python render.py --frame 12916 --height 1080 --out renders/credits.png
python render.py --frame 12916 --height 1080 --no-titles --out renders/clean.png
```

若出现 `eglInitialize` 或上下文创建失败，检查本机 EGL 驱动是否支持 OpenGL 4.3，Linux 可尝试上述 Mesa 命令。若报告分块缺失或损坏，从同一提交恢复报错的文件，再执行 `--verify`。输出文件已存在时默认停止，可指定新路径或加 `--force`。静帧用 PNG，视频用 MP4。

## 查看水面倒影

建议对照第 225 帧和第 11,871 帧的鞋尖和裙摆。人物在画面中的位置越低，镜头内能容纳的倒影越少。第 6,397 帧是腰部特写，看不到舞台地面。

| 参数 | 人物倒影 |
| --- | --- |
| `--reflection original` | 默认设置。镜像绘制人物几何，颜色来自主视角。与背景反射共用低分辨率纹理，经过高度衰减、水色和脚底阴影混合。用于复现试映版 |
| `--reflection clear` | 从镜面下方重新着色，重新判断裙摆、鞋跟与里衬的遮挡。独立计算深度、描边和离地模糊，人物反射采用 1.5 倍线性采样。占用额外显存，使用中心时刻姿态 |
| `--reflection off` | 单独移除人物倒影，保留天空城反射、脚底阴影、金线和水波 |

## 片段、全曲与音轨

帧号和 Blender 一致，1 到 13,116，起止帧都包含在内。第 1 帧的时间为 0，第 n 帧为 (n − 1) / 60 秒。原试映设置为 960 × 540、60 fps，角色横纵各 2 倍超采样，场景阴影图为 4096 × 4096。用 `--height 1080` 输出 1920 × 1080，用 `--ss 1` 降低角色采样开销。不同显卡的浮点计算和纹理采样可能造成轻微像素差异。

```sh
# 3 帧短测试，仅视频输出需要带 libx264 的 FFmpeg
python render.py --start 225 --end 227 --out renders/check.mp4

# 60 帧带声音的片段。自行提供匹配版本的合法录音
python render.py --start 6352 --end 6411 --music music.wav --out renders/silk.mp4

# 仅在需要渲染全曲时使用
python render.py --all --height 1080 --out renders/Lunaria-GLSL.mp4
```

MP4 使用 Rec.709、H.264 和 yuv420p。默认无声。指定 `--music` 会从第 1 帧对应的音频起点按片段时间自动截取，增益 −6.7 dB，转为 48 kHz AAC。音乐请自行放在本地。录音版本若带额外前奏或静音，需要先自行对齐。

## 字幕与 Blender 画面的组合

自研版默认在开场与结尾合成原版字卡。开场逐笔显露、金色扫光、片尾署名和淡出由 [plates.py](engine/plates.py) 与 [paper.glsl](scene/paper.glsl) 控制。[art](art/) 中有可编辑矢量路径和运行时使用的透明 PNG。第 1 帧从透明开始，末帧已淡出，检查完整文字建议看第 98 帧和第 12,916 帧。

原生 `Lunaria.blend` 保留原来的 F12 输出。若要给 Cycles 静帧加上同一套字卡，可以在出图后指定 `--overlay`，按原图尺寸合成一份新的 16:9 PNG。这个选项不重绘角色和场景。

```sh
blender -b Lunaria.blend -f 98
python render.py --frame 98 --overlay renders/Yue_00098.png --out renders/Cycles-title.png
```

## 管线与修改入口

| 部分 | 实现 |
| --- | --- |
| 骨骼、表情和动态 | [track.py](engine/track.py)、[meshdata.py](engine/meshdata.py) 和 [physics/detail.py](engine/physics/detail.py) 读取预解算数据，处理头发、衣袖、裙摆、刺绣及挂饰，恢复变形表面的法线。尾巴和翅膀的运动包含在骨骼轨迹中 |
| 镜头与曝光 | [edit.py](engine/edit.py) 定义 67 个镜头。[shutter.py](engine/shutter.py) 根据屏幕速度自适应地在相邻采样间插值，切镜处禁止跨镜头混合 |
| 角色 | [actor.glsl](scene/actor.glsl) 是完整的角色片元着色器，包含脸部、眼睛、头发、鳞片、丝绸、银饰和投影处理。[actor.py](engine/actor.py) 负责深度预处理、自阴影和描边 |
| 天空城 | [world.py](engine/world.py)、[metropolis.py](engine/metropolis.py)、[sky.glsl](scene/sky.glsl)、[city.glsl](scene/city.glsl) 处理建筑、云海及昼夜变化。[wind.py](engine/wind.py) 与 [spirits.py](engine/spirits.py) 驱动花瓣、光尘和蝴蝶 |
| 水镜舞台 | [lake.py](engine/lake.py) 用镜像相机绘制反射并计算脚底接触阴影。[lake.glsl](scene/lake.glsl) 混合反射、金饰、波纹和水色。原版镜面纹理的宽高为输出的约 43.3%，人物颜色来自主视角，透明度随离地高度衰减 |
| 镜头后期与输出 | [film.py](engine/film.py)、[lens.glsl](scene/lens.glsl)、[optics.py](engine/optics.py) 组合景深、辉光和调色，随后叠字。[video.py](video.py) 将画面直接传给 FFmpeg |

这套管线读取发布时的动画快照，修改 `.blend` 中的曲线、灯光或材质不会自动改写独立渲染器。需要编辑绑定或修改舞步时请用[原生工程](../README.md)。这里包含播放全曲所需的解算结果，不需要从 VMD 重新烘焙。

[pack.py](pack.py) 可从包含同名生产资源的目录重新打包到空目录。分块使用无符号差分、字节重排和 zlib，保留浮点数据原始位模式。云层采样器 [air.cpp](scene/air.cpp) 和地面纹样生成器 [marquetry.py](engine/marquetry.py) 是可选制作工具，分别需要支持 OpenMP 的 C++ 编译器和 Python 的 cairocffi。正常出图使用已打包资源。

代码和原创资源按仓库 [MIT 许可](../LICENSE) 提供。曲目、编舞、动作来源和标识的权利说明见[主文档](../README.md)。
