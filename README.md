# 云阙蝶舞 · Lunaria

白龙少女 Yue 在天空城演绎《極楽浄土》。主工程包含角色、场景、材质、动画、镜头和灯光。Yue 的骨架含 290 根骨骼，表情、手足 IK 和服饰动态可以在 Blender 中继续编辑。

## 《极乐净土》4K 成片与预览

在下方独立渲染器的 Python 环境中安装好依赖并将 FFmpeg 加入 PATH，放入与第 1 帧对齐的 `music.wav`，然后从仓库根目录运行以下命令。

```sh
python render.py --verify --height 2160

# 4K 全片
python render.py --all --height 2160 --frame-ss 1 --ss 2 --music music.wav --out renders/Gokuraku-Jodo-4K60.mp4

# 540p 预览
python render.py --all --height 540 --frame-ss 2 --ss 2 --music music.wav --out renders/Gokuraku-Jodo-damped50-540p60.mp4
```

两版均为 60 fps，共 13,116 帧，时长 3 分 38.6 秒。4K 版按 3840 × 2160 绘制全画面。540p 版以 1920 × 1080 绘制，再降采样到 960 × 540。片头的「极乐净土」题字已去除小印章。片尾动作数据署名 yurie，模型和场景均署名 GPT-6.3 Astra。第 98 帧和第 12,916 帧可以分别查看片头和片尾。

天空城的 159 组网格共含 2,520,853 个顶点、2,872,840 个三角面。塔楼拱廊、桥栏、浮岛、灯座、花树和舞台边缘均已细化，沿用原有镜头、景深与运动模糊。主场景保留 50 组近景网格。编辑其余 109 组城市网格时，请打开 [Aeria.City.blend](environment/Aeria.City.blend)，保存后重新打开主场景以载入修改。

Blender 和独立渲染器默认使用重新解算的胸部动态。峰值位移约为 16.6 毫米，比初版增加 50%。提高阻尼以减少连续跳步后的快速振动，同时在双手、鬓发和袖边靠近时逐渐减小位移。[渲染说明](renderer/README.md)中提供了新版与旧版的对照命令。

## 选择渲染管线

| 目标 | 入口 | 画面与依赖 |
| --- | --- | --- |
| 编辑绑定、动作、场景，在 Blender 中渲染 | [Lunaria.blend](Lunaria.blend) | Cycles 路径追踪、分段着色与合成描边，默认 1080p。保留 Blender 原有无字输出 |
| 渲染《极乐净土》4K 全片或预览版 | [render.py](render.py) · [安装与参数](renderer/README.md) | 独立 OpenGL 三渲二，含天空城、动态水镜、角色专用着色、粒子、片头与片尾。默认 540p、60 fps |

两者使用相同的角色、时间线和镜头节奏。自研管线直接读取打包的动作与物理数据，修改 Blender 文件不会同步改变它。两条管线都不需要 Git LFS。仓库不含试映网站、视频成品、原始 VMD 和录音。

**Blender 入口是仓库根目录的 `Lunaria.blend`。** 用 Blender 4.3.2 打开，按 **F12** 渲染当前帧。无需安装 MMD 插件、Git LFS 或 Python 依赖，也无需重新解算物理。

## 从零渲染一帧

使用本版源码包时，完整解压，在 `Lunaria.blend` 所在目录执行下方的 Blender 命令即可。远端仓库里的版本取决于所选提交。

安装 [Blender 4.3.2](https://download.blender.org/release/Blender4.3/) 和 Git。将 Blender 可执行文件加入 PATH 后，在终端运行以下命令。

```sh
git clone https://github.com/hachiwii/lunaria-mmd-blender.git
cd lunaria-mmd-blender
blender -b Lunaria.blend -f 1009
```

渲染结果写入 `renders/Yue_01009.png`。如果用 GitHub 的 **Download ZIP**，完整解压后再进入包含 `Lunaria.blend` 的目录，执行最后一条命令即可。

通过界面渲染时，在时间线输入帧号。按 **F12** 查看静帧，再用「图像 → 另存为」保存。按 **Ctrl + F12** 可按输出设置批量渲染动画。笔记本电脑可先将「输出属性 → 分辨率」的百分比调至 50%，再将「渲染属性 → 采样 → 渲染」的最大采样数调至 4。

## 用独立渲染器出图

在已安装 EGL 和 OpenGL 4.3 驱动的 Linux 电脑上，从仓库根目录运行以下命令。Windows 可用默认 OpenGL 后端，详见[环境设置](renderer/README.md)。实测 Python 3.11。首次运行需要额外约 1.86 GB 存放自动解包的数据。

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r renderer/requirements.txt
python render.py --frame 225
```

打开 `renders/GLSL_00225.png`。查看完整片头和片尾分别用 `--frame 98` 和 `--frame 12916`。使用 `python render.py --verify` 可校验数据并编译着色器。更多示例见[独立渲染器文档](renderer/README.md)，包括制作短片、配乐、开关倒影、给 Cycles 静帧叠加字卡和无显卡运行。

## 在 Blender 中渲染一段或全曲

以下两条命令任选其一。在 Blender 中，开始帧和结束帧都计入输出。请把 `-a` 或 `-f` 放在所有渲染选项之后。

```sh
# 第 6352 至 6411 帧，共 60 帧，时长 1 秒
blender -b Lunaria.blend -o "//renders/waist/Yue_#####" -s 6352 -e 6411 -a

# 全曲
blender -b Lunaria.blend -a
```

| 参数 | 默认设置 |
| --- | --- |
| 画面 | 1920 × 1080，RGB PNG 序列 |
| 渲染器 | Cycles，CPU，42 采样，Standard 色彩变换 |
| 时间线 | 第 1 至 13,116 帧，60 fps，共 3 分 38.6 秒 |
| 相机 | 一台动画相机，67 个镜头标记 |
| 输出 | 相对主文件的 `renders/`，保留已有帧 |

重复批量渲染前可换一个输出目录，或在「输出属性」开启覆盖。全曲需要较长时间和足够的磁盘空间。若已配置兼容的 GPU，可在 Blender 的偏好设置中启用 Cycles 计算设备，再把渲染属性中的设备改为 GPU。

## 工作目录

| 路径 | 内容 |
| --- | --- |
| `Lunaria.blend` | 主场景。含可编辑的身体与手指动作、面部形态键、IK 控制器、天空城、灯光、镜头和几何节点 |
| `model/Yue.blend` | 独立角色，含绑定和内嵌纹理，便于重新摆姿和制作其他动作 |
| `model/Yue.glb` | 同一角色的通用 glTF 2.0 模型，含骨架及表情形态键 |
| `motion/Dragon.blend` | 头发、呆毛、翅膀与尾巴的动作库 |
| `motion/Silk.blend` | 长袖与裙摆的动作库 |
| `motion/Ornaments.blend` | 腰牌、流苏及其他挂饰的动作库 |
| `deformation/` | 13 张逐顶点位移数据纹理，供几何节点按帧读取。请保持非色彩数据和原始尺寸 |
| `renderer/` | 自研渲染器、着色器、片头片尾图形、场景和全曲动态数据 |
| `environment/Aeria.City.blend` | 链接到主工程的中远景网格，可独立打开编辑 |
| `environment/` | 昼、暮、夜三套天空、玻璃地面、窗饰和建筑材质所用的纹理 |

**移动工程时请保持目录结构。** 链接城市网格、动作和纹理均按相对路径读取。若模型缺少动态或材质变成品红色，先用「文件 → 外部数据 → 报告丢失的文件」检查目录是否齐全。独立角色文件只包含模型，完整舞蹈请打开主场景。

## 调整动作

- 选中骨架 `Yue`。身体、手指及扭转辅助骨的动作位于 `Yue · Performance`。在非线性动画编辑器里可以单独静音 Dragon、Silk 或 Ornaments 轨道。修改链接动作曲线前先创建本地副本。
- `Chest · 胸部动态` 轨道按舞步的加速度和朝向烘焙了弹性回弹。两侧的 `ChestSpring` 与 `ChestSupport` 分别继承 `Chest` 和 `Spine`。手臂靠近时减小位移，衣料和饰物共用平滑权重。在非线性动画编辑器中选择条带，按 **N** 调节 **Influence**，1 为新版完整幅度，0.5 为新版半幅。静音该轨道可比较原姿势，请保留配套的 `Chest · 零位` 轨道。推荐检查第 1015、1262、5192、6159 帧。
- 在「10 · IK 修正」集合中选择 `IK.HandL`、`IK.HandR`、`IK.FootL` 或 `IK.FootR`。自定义属性 `IK` 默认 0 表示使用烘焙轨迹，调至 1 后可以用 G 和 R 修正末端位置与朝向。用关键帧控制修正区间。
- 表情位于 `Yue.Face.Motion` 的形态键。服饰、发束和腰链在蒙皮之后还有几何节点位移，可调整修改器的 `Influence`。这些数据按当前舞步预先计算，大幅更改姿势或时序后需要重新检查接触关系。
- 推荐检查第 856 帧的翻腕、第 5692 帧的转身、第 6159 帧的收步和第 6352 帧的腰牌。使用原生 Cycles 材质与合成节点，其他渲染管线的描边和粒子效果可能不同。

## 合成视频与配乐

可选安装 [FFmpeg](https://ffmpeg.org/)。在全曲 PNG 序列生成后运行以下命令即可得到无声视频。

```sh
ffmpeg -framerate 60 -start_number 1 -i "renders/Yue_%05d.png" -frames:v 13116 -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "renders/Lunaria.mp4"
```

如有自行取得使用权的对应录音，将音乐起点与 Blender 第 1 帧对齐。以下示例假定本地音乐文件名为 `music.wav`。

```sh
ffmpeg -i "renders/Lunaria.mp4" -i "music.wav" -map 0:v:0 -map 1:a:0 -c:v copy -af "volume=-6.7dB,apad" -c:a aac -b:a 192k -shortest -movflags +faststart "renders/Lunaria-music.mp4"
```

## 许可与署名

本项目采用 [MIT 许可证](./LICENSE)。使用、修改或分发本项目的原创模型、工程文件、渲染代码及文档时，请保留版权声明与许可文本。

曲目为 GARNiDELiA《極楽浄土》，编舞为みうめ，动作数据署名 yurie。工程使用的动作取自 DST-LSJ 的 MMD-to-Spine 示例，已针对角色比例、高跟鞋、手部动作和附属部件做重定向。仓库提供 Blender 原生动画和已重定向的渲染数据，未收录原始 VMD 或歌曲录音。第三方参考设计、曲目、编舞、原始动作数据及标识的权利归各自权利人所有。MIT 许可证仅授予本项目作者有权授予的权利，不包含第三方商标授权。
