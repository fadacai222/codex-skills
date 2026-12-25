# 网页持续动效性能与选型

配合[光效库与运行样片](../web-motion/index.md)使用。设计阶段定场景手法与预算，完成后用自动化录屏验证完整循环与接缝。

## 分场景持续光效选型

| 场景 | 推荐持续动态 | 避坑 |
|---|---|---|
| 品牌官网 / 发布页首屏 | 主光沿着产品轮廓慢扫（`fx-beam` / `fx-shine`）+ 低密度环境景深微粒或实拍微循环视频 | 不要用大面积随机粒子盖过产品主体或标题 |
| 工业仪器 / 硬件检测 | 扫描光带、刻度微脉冲、与工作路径一致的沿线光点（SVG `stroke-dashoffset`） | 不要伪造告警灯、假报错或虚假实时数据跳动 |
| 金融 / 数据服务 | 低对比背景网格光移、克制的连接线脉冲（收在非数字区域） | 数字、表格和交易按钮周围保持绝对静止 |
| 后台工具 / 表单页面 | 仅在侧边空区、品牌徽标或空态插画留轻量呼吸光 | 严禁影响输入焦点、表格阅读或冒充 loading 状态 |

## 性能雷区与降级阈值

- **高频重绘属性**：动画只改 `transform` 和 `opacity`（以及 SVG `stroke-dashoffset`），避免动画化 `width`、`height`、`top`、`left`、`filter: blur()`。
- **移动端重开销特性**：大面积 `backdrop-filter: blur(...)`、多层大半径 `box-shadow` 叠加动画、全屏 WebGL `UnrealBloomPass` 在中端安卓机和低电量模式下容易掉帧。优先用预渲染渐变/贴图替代实时大模糊，Bloom 限制在独立发光层或降低分辨率。
- **不可见时停耗**：用 `IntersectionObserver` 在离屏时暂停动画，配合 `document.visibilitychange` 切后台停播；同时响应 `prefers-reduced-motion: reduce` 给出清楚静态帧。
- **帧率观察基线**：桌面端以 60 fps 顺滑为准，移动端至少保持视觉连续、无明显跳帧或卡死滚动。仅在目标设备实测后报告性能结论。

## 自动录屏与接缝验收

确保 `ffmpeg` 已在 `PATH` 中（或位于 `~/.codex/skill-tools/oil-motion/bin`），配合 Playwright + 系统 Chrome 运行：

```powershell
python -B -X utf8 "$HOME/.codex/skills/art-design-team/scripts/record_motion.py" path/to/index.html out/motion --settle 2.5 --duration 6.0
```

产出：
- `desktop.mp4`、`phone.mp4`：入场结束后无人操作的连续 H.264 录像（可直接用 `read_file` 看视频核对循环与接缝）。
- `desktop.png`、`phone.png`：静置后首帧参考图。
- `desktop-reduced.png`、`phone-reduced.png`：`prefers-reduced-motion: reduce` 下的静态替代图。
- `motion-report.json`：console 错误、失败请求以及 `[data-motion-toggle]` 暂停/恢复状态变化记录。

如果完整周期长于 6 秒，按实际周期加大 `--duration`（至少覆盖 1 整轮 + 1 秒跨越接缝）。
