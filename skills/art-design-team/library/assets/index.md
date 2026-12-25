# 商用视觉资产库

本目录含两张照片、一套拉丁字体（`fraunces/latin.woff2`）、24 枚图标、一套木纹贴图、一个三维模型和一段实拍视频；模型和视频各带一张静态图。两套简体中文可变字体未随仓库打包（仅保留 `OFL.txt`，需按需从上游下载）。选好后按需复制到项目；图标带上 MIT 许可，字体带上各自的 OFL。文末另有四套拉丁字体与可继续查找的外部来源索引。

<img src="images/alps-field.webp" height="108" alt="阿尔卑斯山谷、草甸与远处雪峰"> <img src="images/lavender.webp" height="108" alt="浅景深中的一枝薰衣草"> <img src="textures/wood-table-001/diff.jpg" height="108" alt="红棕色纵向木纹"> <img src="models/avocado.webp" height="108" alt="带果核的半颗牛油果"> <img src="video/sea-sunset.webp" height="108" alt="橙红色夕阳下，海面上有一艘小船">

## 直接取用

文件大小按 KiB 计。焦点为从画面左上角起的横、纵百分比，适合试裁时定位。照片、木纹、模型和视频的原作均为 [CC0 1.0](CC0-1.0.txt)，具体出处见下表。核对日期：2026-12-24。

| 用途 | 本地文件与规格 | 取景与用法 | 原作与许可依据 |
|---|---|---|---|
| 户外专题、旅行横幅 | [山谷草甸](images/alps-field.webp) · WebP，1440 × 720，116.0 | 雪峰约在 64%、52%；上方天空可排深色短标题。手机竖裁保留两山之间的开口。 | Andreas Mischok · [Alps Field](https://polyhaven.com/a/alps_field) · [许可](https://polyhaven.com/license)。从 [4K HDR](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/alps_field_4k.hdr) 透视取景、色调映射至 sRGB；环境照明用原 HDR。 |
| 香氛、植物竖版 | [薰衣草](images/lavender.webp) · WebP，960 × 1440，48.0 | 花穗中心约在 50%、38%；适合 2:3 或 4:5。横幅可把图与文案并排。 | Tyler C. · [Lavender Flower Closeup 2，作者自摄及 CC0 声明](https://commons.wikimedia.org/w/index.php?title=File:Lavender_Flower_Closeup_2.jpg&oldid=789818099)。采用 2022-08-02 版，等比缩小至 sRGB WebP。 |
| 拉丁标题、封面数字 | [Fraunces 字体](fonts/fraunces/latin.woff2) · WOFF2，35.6 · [CSS](fonts/fraunces/font.css) | 正体，字重 100–900；从 600 试排大标题。整目录复制，引入 `font.css`，使用 `font-family: "Fraunces", serif`。 | [The Fraunces Project Authors](https://github.com/undercasetype/Fraunces) · [Fontsource Variable 5.3.2](https://registry.npmjs.org/@fontsource-variable/fraunces/-/fraunces-5.3.2.tgz) 中的 `fraunces-latin-wght-normal.woff2`，仅改文件名。随包 [OFL 1.1 和版权声明](fonts/fraunces/OFL.txt)。 |
| 导航、素材管理、播放控件 | [Heroicons 线框图标](icons/heroicons/) · SVG，24 枚共 8.5 | 24 × 24，线宽 1.5。内联时用 `color` 控制 `currentColor`；图标按钮的可访问名称写在按钮上。 | Copyright (c) Tailwind Labs, Inc. · [v2.2.0 的 optimized/24/outline](https://github.com/tailwindlabs/heroicons/tree/v2.2.0/optimized/24/outline) 原文件 · [上游 MIT](https://github.com/tailwindlabs/heroicons/blob/v2.2.0/LICENSE) / [随附全文](icons/heroicons/LICENSE.txt)。 |
| 产品台面、材质测试 | [木纹底色](textures/wood-table-001/diff.jpg) 76.4 · [法线](textures/wood-table-001/nor_gl.jpg) 18.0 · [ARM](textures/wood-table-001/arm.jpg) 86.2 | 三张 JPG 均为 512 × 512。平面只取底色；三维共用一套 UV，原材质纵向覆盖约 1.5 m。 | Dimitrios Savva 摄影、Rico Cilliers 处理 · [Wood Table 001](https://polyhaven.com/a/wood_table_001) · [许可](https://polyhaven.com/license)。从 1K 的 Diffuse、Normal (GL)、AO/Rough/Metal 缩小。 |
| 食品插图、可旋转商品样例 | [牛油果 GLB](models/avocado.glb) 164.7 · [透明预览](models/avocado.webp) 384 × 384，12.4 | glTF 2.0，406 顶点、682 三角形，高约 6.3 cm。用包围盒对准镜头；静态页可直接取预览。 | Microsoft · [Avocado，2017](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Avocado) · [分项许可](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/Avocado/LICENSE.md)。保留网格，三张内嵌贴图缩至 512²，补充缓冲区用途；预览由此模型渲染。 |
| 片头、转场、氛围短片 | [海上日落](video/sea-sunset.mp4) 365.7 · [首帧海报](video/sea-sunset.webp) 45.3 | 均为 832 × 468。H.264，25 fps，4 秒，无音轨。太阳在画面上沿附近，末段逐渐失焦，首尾不连续。减少动态时用海报。 | Mostafameraji · [Ocean surface waves 06，作者自摄及 CC0 声明](https://commons.wikimedia.org/w/index.php?title=File:Ocean_surface_waves_06.ogv&oldid=1288935329)。截取原 OGV 的 1.60–5.60 秒，缩小、转码并提取首帧。 |

**木纹接线。** `diff.jpg` 按 sRGB 读取。`nor_gl.jpg` 是 OpenGL 切线空间法线，目标使用 DirectX 法线时翻转绿色通道。`arm.jpg` 的 R、G、B 分别为环境光遮蔽、粗糙度、金属度。法线与 ARM 都按线性数据读取。近景重光照建议回原作取高分辨率无损贴图。

**图标速查。** 在 `icons/heroicons/` 内按下列名称加 `.svg` 取用。外链 `<img>` 时明确指定宽高，页面文字颜色不会自动传入文件。

| 操作 | 文件名 |
|---|---|
| 导航与搜索 | `arrow-left` `arrow-right` `chevron-down` `bars-3` `magnifying-glass` `x-mark` |
| 文件与编辑 | `arrow-up-tray` `arrow-down-tray` `plus` `minus` `check` `trash` |
| 浏览与收藏 | `eye` `heart` `bookmark` `share` |
| 素材类型 | `photo` `video-camera` `cube` `swatch` |
| 播放控制 | `play` `pause` `speaker-wave` `speaker-x-mark` |

## 中文排版

| 字体 | 适合先试的内容 | 授权和原文件 |
|---|---|---|
| Noto Sans SC（按需下载） · 100–900 | 工业产品型号、参数与长标题；对照 400 正文和 650 标题的笔画密度 | [Adobe · OFL 1.1](fonts/notosanssc/OFL.txt) · [Google Fonts 上游](https://github.com/google/fonts/tree/main/ofl/notosanssc)，保留字体名 `Source` |
| Noto Serif SC（按需下载） · 200–900 | 人文专题、品牌引语和编辑页面；试印、缩小后检查细横与标点 | [Google · OFL 1.1](fonts/notoserifsc/OFL.txt) · [Google Fonts 上游](https://github.com/google/fonts/tree/main/ofl/notoserifsc) |

两份上游 `wght` 全字体约 17 MiB 和 24 MiB，**未随本仓库打包**（仅保留各自 `OFL.txt` 许可文本）。需要本地试排时从上述 Google Fonts 上游下载并放到 `fonts/notosanssc/NotoSansSC-VF.ttf` 和 `fonts/notoserifsc/NotoSerifSC-VF.ttf`；网页上线前请按实际字符子集化，不要整包放进首屏。参见[中文字体与版式](../foundations/chinese-type.md)。

## 另可搭配的拉丁字体（未随仓库打包）

以下四套开源无衬线体（OFL 1.1）未包含在本仓库内，如需使用可从 `@fontsource-variable/<包名>` 或上游 GitHub 仓库自行获取：

| 字体与建议用途 | 建议字重 | 版权和许可 |
|---|---|---|
| [Familjen Grotesk](https://github.com/Familjen-Sthlm/Familjen-Grotesk) · 短标题 | 400–700 | OFL 1.1 |
| [Figtree](https://github.com/erikdkennedy/figtree) · 正文、按钮 | 300–900 | OFL 1.1 |
| [Instrument Sans](https://github.com/Instrument/instrument-sans) · 产品页、图注 | 400–700 | OFL 1.1 |
| [Public Sans](https://github.com/uswds/public-sans) · 信息表、数字 | 100–900 | OFL 1.1 |

以上四套与 Fraunces 均为拉丁子集，未包含汉字。中文搭配见[中文排版](#中文排版)。

## 继续查找（仅外部索引）

| 需要 | 查找方法 |
|---|---|
| 摄影、馆藏图像 | 在 [Wikimedia Commons](https://commons.wikimedia.org/wiki/Special:MediaSearch) 选择图片，用主题词加 `CC0` 查找，进入文件页核对作者、原始出处、授权和文件历史。版画、山水、器物可用克利夫兰艺术博物馆的 [开放馆藏筛选](https://www.clevelandart.org/art/collection/search?i=1&cc0=1)，确认所选**图像**有 [CC0 标识](https://www.clevelandart.org/open-access)。 |
| 同风格图标 | 在 [Heroicons](https://heroicons.com/) 按动词或对象搜 `share`、`camera` 等；到对应发布版本取同尺寸、同描边系列及 LICENSE。 |
| 贴图与环境光 | 在 [Poly Haven 纹理](https://polyhaven.com/textures) 搜 `plaster`、`fabric` 等，按物理尺度、贴图通道和分辨率取件；到 [HDRI](https://polyhaven.com/hdris) 按时段、光线查找。取资产下载项，网站示范渲染与标志另有权利。 |
| 模型 | [Poly Haven 模型](https://polyhaven.com/models) 按物件找实景道具；[Khronos 样本库](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models) 按材质或格式找示例。逐个核对模型目录的许可及关联图片。Avocado 的模型文件适用 CC0，说明文件适用 CC BY 4.0。 |
| 实拍视频 | [Commons 视频搜索](https://commons.wikimedia.org/wiki/Special:MediaSearch?type=video) 用主题加 `CC0`，如 [Mostafameraji 的海浪近景 03](https://commons.wikimedia.org/wiki/File:Ocean_surface_waves_03.ogv)。核对原视频、声音、现场音乐与可辨认人物；转码前看全片，按项目选清晰片段。 |

## 交付与新增素材

- **CC0 1.0**：在权利人可处分的范围内允许商用、修改和再分发，无强制署名。保留作者与链接便于复核。[原文](https://creativecommons.org/publicdomain/zero/1.0/legalcode)。
- **MIT**：分发图标或将其内联、打包进产品时，将 [版权声明和完整许可](icons/heroicons/LICENSE.txt) 随产品提供，可并入第三方声明。
- **SIL OFL 1.1**：可嵌入、随软件分发。字体文件连同原版权和许可交付，不能单独售卖；修改版仍须采用 OFL，遵守保留字体名和作者背书限制。排版形成的图片、文档不因此受 OFL 约束。
- **其他权利**：核查肖像、隐私、商标、场地和画面内作品。不得把库存素材当作客户实景、产品实测或品牌背书。可用于商业成片、可向客户交付源文件、可收入共享库是三种不同权限；只确认成片使用或权属存疑时，仅留原始来源链接。

新增时按上表记录 `本地路径｜作者与作品名｜具体作品页及版本｜核对日期｜许可原文与署名要求｜可交付范围｜改动、格式和用途`。对包含多个部件的素材逐项核权。入库前打开实际文件：图片看目标裁切，字体验字形，图标看小尺寸，贴图试接线，模型离线加载，视频检查首尾与音轨。只收复用所需的尺寸，保留回取母版的路径。
