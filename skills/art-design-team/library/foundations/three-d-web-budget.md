# Web 3D 性能预算与资产规范

三维资产进网页前按目标设备核对。实测前不宣称帧率或加载时间。

## 预算参考（首屏交互模型）

| 指标 | 手机中端机目标 | 桌面端目标 | 超标处理 |
|---|---|---|---|
| 单场景总三角面 | ≤ 50k–100k | ≤ 200k–500k | 减面、去不可见内壁、拆 LOD |
| Draw Calls | ≤ 30–50 | ≤ 100–150 | 合并同材质网格、用实例化 |
| 贴图分辨率 | 主体 ≤ 1024²，小件 ≤ 512² | 主体 ≤ 2048²，次要 ≤ 1024² | 压缩为 KTX2/Basis 或 WebP |
| GLB 包体（压缩后） | ≤ 1.5–3 MB（首屏） | ≤ 5–8 MB | Draco/Meshopt 几何压缩 + 贴图降维 |
| 透明与阴影 | 减少大面积叠加透明；优先烘焙 AO 或单个阴影光源 | 按实测开启软阴影 | 玻璃/雾层避免多层全屏重叠 |

## 常见 PBR 材质参数起点

采用金属度-粗糙度工作流（Metallic-Roughness），数据贴图（法线、粗糙度、金属度、AO）必须按**线性空间**读取，底色贴图（Base Color）按 **sRGB** 读取。

| 材质 | Metallic | Roughness | 说明 |
|---|---|---|---|
| 抛光金属（铬/不锈钢） | 1.0 | 0.05–0.18 | 高度依赖 HDRI 环境反射，无环境图会显黑 |
| 拉丝铝 | 1.0 | 0.25–0.42 | 配合各向异性或细条纹法线/粗糙度贴图 |
| 阳极氧化铝 | 0.85–1.0 | 0.30–0.50 | 保留轻微金属高光，避免调成纯塑料感 |
| 哑光塑料 | 0.0 | 0.55–0.78 | 底色避免纯黑（#000）或纯白（#FFF），留明暗余量 |
| 光滑烤漆 / 陶瓷 | 0.0 | 0.12–0.28 | 可叠加 Clearcoat 层表现清漆反射 |
| 磨砂玻璃 | 0.0 | 0.25–0.45 | 配合 `transmission` 时在手机端实测帧率，必要时改半透明预渲染 |
| 木材 / 纸张 / 织物 | 0.0 | 0.70–0.92 | 用法线贴图表现肌理，不靠强高光 |

## GLB 质检与压缩命令

本机已装 `gltf-transform`（全局 npm）与 Python 3.11 的 `trimesh` / `pygltflib`：

```powershell
# 查看模型面数、贴图体积、节点与材质结构
gltf-transform inspect model.glb

# 常用优化：去重、裁剪、贴图转 WebP 并限制最大边长、Meshopt 压缩（按渲染器支持选用）
gltf-transform optimize model.glb model.opt.glb --texture-compress webp --texture-size 1024
```

如渲染器未加载 `meshopt` 或 `draco` 解码器，压缩参数改用无解码器依赖的优化项，并在浏览器实际打开验证一次。

## Blender 离线渲染（按需）

当前默认**未安装** Blender（体积较大）。确需建模、灰模打光或生成预渲染转台序列帧交给 `oil-motion`（可选独立技能）处理时，可按用户授权安装：

```powershell
scoop install blender
```

安装后可用 headless 模式渲染多视角或转台序列帧：

```powershell
blender -b scene.blend -P render_turntable.py -- --out frames/
```

## 无 WebGL 与低性能降级

- 提供静态透明预览图（PNG/WebP），尺寸和视角与实时模型首帧对齐。
- 监听 WebGL 上下文丢失（`webglcontextlost`）与系统 `prefers-reduced-motion`，及时退回静帧或轻量 CSS 光路。
- 未经过目标设备实测前，交付说明只写“桌面/模拟环境验证”，不宣称手机真机流畅。
