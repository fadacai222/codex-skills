# 商业网站设计依据

查阅于 2026-12-24。页面会随地区和活动变化。这里区分可观察的页面内容与设计取舍，品牌知名度无法证明某种布局会提高转化。

## 官网观察

| 来源与证据 | 可迁移的判断 | 改用其他做法的条件 |
| --- | --- | --- |
| [阿里巴巴集团](https://www.alibabagroup.com/en-US/)英文首页。横向集团导航、语言选择、大幅主题画面，新闻、投资者和招聘有独立入口 | 企业身份与公众事务长期稳定，当期主题占用完整画面 | 访客主要来查规格或售后时，让查询靠前。没有可公开材料时精简栏目 |
| [腾讯](https://www.tencent.com/zh-cn/)中文首页。白底导航可展开宽幅栏目，最新资讯采用一主两次，业务按消费者、企业和未来分段 | 导航展开时提供目录，正文用有辨识度的场景讲清产品与服务对象的联系 | 受众高度重叠时改按任务分。一个画面能讲清的内容可缩短滚动距离 |
| [微软中国](https://www.microsoft.com/zh-cn)首页。产品导航、具名主推产品与快捷入口并存，另有商用内容 | 主推内容可以换，访问既有产品和支持的路径保持稳定 | 单一产品减少并列入口。企业形象站不沿用零售促销密度 |
| [Apple 马来西亚](https://www.apple.com/my/)首页。紧凑品类导航、季节主题和分产品展示，部分产品同时提供了解与选购 | 每段用一个主体控制阅读节奏，区分研究产品与已经决定购买的人 | 参数驱动的采购优先对照和检索。未开放购买时只给真实入口 |

## 集团首页滚动参考

[阿里巴巴集团英文首页](https://www.alibabagroup.com/en-US/)在 1440 × 900 的 Chrome 视口下，滚轮下移 40px 后页面位置保持在 40px。新闻底板额外上移 220px，标题与卡片额外上移 100px，样式使用 0.9s 与 cubic-bezier(.25,.46,.45,.94)。方向改变时顶栏单独收放。可借鉴层间速度差与回顶复位，位移需根据自家首屏底部留白重算。两层都不能遮住关键入口。

[腾讯中文首页](https://www.tencent.com/zh-cn/)在 1440 × 900 的 Chrome 视口下，首页主标题为 85px，新闻区标题为 24px。悬停“关于我们”时展开全宽分栏。消费业务段在纵向位置约 2052px 时是居中小画幅，约 2700px 时画面接近铺满，继续下滑至约 3564px 时，居中章节名让位给左侧游戏场景说明与详情链接。适合借鉴由场景到具体行动的次序。短页面可在进入视口后用缓动完成，不要求同样的滚动距离。

同一视口的腾讯页脚左侧为品牌，其余分组分三列。第一组标题和链接均为 16px、行高 24px，字重分别为 600 和 500，相邻链接起点间距约 34px。可见层级主要来自字重、分组和留白。换中文字体时按笔画浓淡和可读性调整。

## 逐项采用的专业方法

采用设计判断和复测方法。各来源独立评估，公开可读与获准移植源码分开处理。

| 候选与许可依据 | 可靠的用途 | 使用边界和取舍 |
| --- | --- | --- |
| Anthropic [frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) · [Apache-2.0](https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt) | 从真实题材提炼图像、排版和布局，草图对照需求后再评审成品，适合判断一页是否换标就能套给同行 | 追求视觉区别时保留企业网站熟悉的导航、阅读和购买习惯。中文标题按实际字形重排 |
| Medusa [storefront-best-practices](https://github.com/medusajs/medusa-agent-skills/blob/main/plugins/ecommerce-storefront/skills/storefront-best-practices/SKILL.md) · 仓库未见明确许可文件 | [商品详情示例](https://github.com/medusajs/medusa-agent-skills/blob/main/plugins/ecommerce-storefront/skills/storefront-best-practices/reference/layouts/product-details.md)覆盖规格、图片、价格和库存联动，与 [Shopify 规格文档](https://shopify.dev/docs/storefronts/themes/product-merchandising/variants)交叉核对 | 独立归纳业务状态。默认规格、支付能力和技术栈取决于店铺。未选规格的起价只用当前市场有效口径 |
| Corey Haines [copywriting](https://github.com/coreyhaines31/marketingskills/blob/main/skills/copywriting/SKILL.md) · [MIT](https://github.com/coreyhaines31/marketingskills/blob/main/LICENSE) | 核对受众、来路、主张和证据，区分新文案与局部编辑 | 宣传语不能证明效果。品牌、版本和数字使用项目可核实资料，局部文案修订不扩大为整页改写 |
| Corey Haines [cro](https://github.com/coreyhaines31/marketingskills/blob/main/skills/cro/SKILL.md) · [MIT](https://github.com/coreyhaines31/marketingskills/blob/main/LICENSE) | 核对流量来源与落地内容，定位从点击到提交的具体阻力 | [文案脚本](https://github.com/coreyhaines31/marketingskills/blob/main/skills/cro/scripts/screen-counts.mjs)实测会标记英文 Learn more，等义中文“了解更多”未被标记。宜核对目的地和上下文，不用英文词表判中文质量 |
| Corey Haines [launch](https://github.com/coreyhaines31/marketingskills/blob/main/skills/launch/SKILL.md) · [MIT](https://github.com/coreyhaines31/marketingskills/blob/main/LICENSE) | 区分预热、公开发布与会后维护。适合安排同一链接在不同阶段的内容 | 营销案例只提供情境。是否可购买、观看或下载以当前地区和可用地址为准，传播计划另行授权 |
| Vercel [web-design-guidelines](https://github.com/vercel-labs/agent-skills/blob/main/skills/web-design-guidelines/SKILL.md) · [README 标示 MIT](https://github.com/vercel-labs/agent-skills#license) | [随附规则与输出示例](https://github.com/vercel-labs/agent-skills/blob/main/skills/web-design-guidelines/references/command.md)便于定位锚点、焦点遮挡与表单错误 | 只选命中页面的规则。代码走读与实际键盘路径相互核对，审美和业务结果依赖实际页面 |

## 实现时的依据

- 常规站点下拉导航参考 [WAI 展开导航示例](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/)，轮播参考 [WAI 轮播教程](https://www.w3.org/WAI/tutorials/carousels/)。按实际键盘和触屏操作验证。
- 固定页眉和底部购买栏参考 [WCAG 2.2 焦点不被完全遮挡](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html)。让整个操作目标可见是优先的设计选择。表单失败参考 [WAI 通知与修正](https://www.w3.org/WAI/tutorials/forms/notifications/)。
- 首屏图像加载参考 [web.dev 的 LCP 优化说明](https://web.dev/articles/optimize-lcp)。先确定实际主要内容，避免把所有图片都设为高优先级。
- 地区版本有独立网址且涉及搜索收录时，参考 [Google 多语言页面说明](https://developers.google.com/search/docs/specialty/international/localized-versions)建立互指与自指，检查切换后正文、可售范围和目的地是否匹配。
