# 网页光效与循环动效

先在浏览器打开[本地样片](index.html)。每个项目从业务主角选光源、材质、运动路径。只带走画面需要的效果。复制的脚本随附许可。

## 设计与交接

改版前先看原页停止操作后的画面，记录哪些高光、粒子、轮廓、呼吸和反馈是用户看重的。沿用或给出视觉作用相当的设计。总监先确认业务含义，动效师再把灯光落在具体表面上。用户停留时能看见主题在动，标题、金额、规则和操作位置保持稳定。

- 主体决定运动。实体可用真实几何、缓慢转面和灯带反射，流动过程可用沿线传播的光点，场景可用分层环境运动。不要把一张平面成图整体缩放当作三维旋转。
- 光有来处。画出光源位置、照亮的边、投影与遮挡。主光、中景和背景错峰运行，保留暗部。让高光离开文字、眼睛和输入区。表单、工具和后台把连续光效收在非操作区域，避免冒充加载、告警或真实业务信号。
- 先看入场后的稳定段。循环两端的位置、速度、亮度要接上。非周期粒子检查补生是否自然。滚动到下一段仍有与内容相称的持续视觉反馈。触屏不依赖鼠标。交接写明周期、相位、动作范围、手机取景和停止策略。
- 默认播放，提供可触达的暂停与恢复。尊重系统减少动态和用户主动暂停。后台、离屏停止消耗，回来按原选择继续。WebGL 不可用时保留可读主图，并用轻量光路维持普通模式的动态。

## 选择与实装

| 需求 | 可直接用 | 来源与边界 |
| --- | --- | --- |
| 环绕光束、反射、星芒 | [light.css](light.css) 的 fx-beam、fx-shine、fx-glint、fx-edge | 原生 SVG 和 CSS。边缘光参考 [Magic UI](https://github.com/magicuidesign/magicui) 的 [Border Beam](https://magicui.design/docs/components/border-beam)，不依赖 React |
| 局部发光微粒 | [particles.min.js](particles.min.js)、[light.js](light.js) | [tsParticles](https://github.com/tsparticles/tsparticles) 基础包 4.6.0，[MIT](tsParticles-LICENSE.txt)。仅在需要粒子时加载 |
| 金属立体主体、镜面反射 | [Three.js](https://github.com/mrdoob/three.js) | MIT。按需导入几何与材质，使用真实法线、视线和动态光源。少量发光对象优先局部光晕 |
| 三维场景的强光溢出 | [UnrealBloomPass](https://threejs.org/docs/pages/UnrealBloomPass.html) 或 [postprocessing](https://github.com/pmndrs/postprocessing) 的 BloomEffect | 前者随 Three.js，后者 Zlib。只选一个。用阈值约束高光，比较手机帧率和文字对比 |
| 编排与状态 | [GSAP 配方](../../../ui-ux-engineer/gsap/guide.md) | 保留项目既有时间轴；循环与一次入场分开控制 |

## 本地接入

以 [index.html](index.html) 为最短示例。给场景容器设置 data-fx，装饰层使用 aria-hidden 和 pointer-events: none。引入 light.css，在场景结构就绪后依次载入 particles.min.js 和 light.js。单独使用 CSS 时可省略粒子脚本，保留 light.js 管理播放。每条 SVG 光路设置 pathLength="100"，用 --period、--phase、--trail 和 --halo 控制周期、相位、轨迹比例和光色。fx-shine 使用 ::before，fx-edge 使用 ::after，接入时检查已有伪元素。

自定义渲染器监听场景的 fxplay 事件，用 event.detail 决定播放或暂停，晚加载时从 data-fx-playing 读取当前状态。页面内用带 data-motion-toggle 的原生按钮切换，保留稳定的无障碍名称和 aria-pressed。示例针对多页网站，单页应用由页面组件管理初始化和销毁，避免重复订阅。

## 验收

直接打开网页，关闭鼠标触发，分别录制桌面和手机常规模式。入场后至少看完整一轮并跨过接缝，确认主角、光路、层次、帧率、可读性和操作，滚至承接区再返回。另测暂停恢复、后台切回与系统减少动态。正在运行的计时器、相隔几秒的截图和自动轮播均不能单独证明画面持续运动。交付优先给动态页面及连续录像。
