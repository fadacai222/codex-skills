# 失败案例｜画面排齐了，关系还在吗？

[返回案例索引](index.md) · 2026-12-24 · 第一例取自实际官网。后两例来自 [W3C WAI 的 Before and After Demonstration](https://www.w3.org/WAI/demos/bad/)，取桌面 1440 × 900 的局部，上为故意设置障碍的教学页，下为官方修复页。只比较指定任务。

## 手机目录：浮动筛选挡住系列名

[百达翡丽官网 · Watch Finder](https://www.patek.com/en/collection/watch-finder?collectionType=current) · [目录全貌](luxury.md)

![同一款表的局部对照。左图筛选按钮压住系列名后半段，右图下滚后完整可读](thumbs/patek-filter.webp)

**复现。** 在 390 × 844 的手机模拟视口打开目录，观察第一枚表下方的系列名。`FILTERS` 按钮覆盖 `GRAND COMPLICATIONS` 后半段。下移 315 像素后，同一行完整可见，按钮仍在 `(226, 760)`，宽 128、高 48 像素。两图对齐同一件商品；右图是滚动后的原页。

**影响和修法。** 停在首屏时，读者需要再滚一次才能确认系列。筛选需要常用时，在列表上方给它独立一行，或预留固定工具栏的阅读区域；少量项目可只在目录顶端保留筛选。

**复测。** 用中文长系列名与英文参考编号分别测试。停在首屏、翻过一件、滚到最后一件，再放大文字，检查型号、材质和键盘焦点能否完整露出。类似情况也见[故宫博物院公告区](china.md)的右侧悬浮入口与日期。

## 单选项：点字与点圆圈得到不同结果

[问卷原版](https://www.w3.org/WAI/demos/bad/before/survey.html) · [修复版](https://www.w3.org/WAI/demos/bad/after/survey.html) · [WAI 评估，见 1.3.1、3.3.2](https://www.w3.org/WAI/demos/bad/before/reports/survey.html)

![同样点击 Central Park 的文字：原版单选框空白，修复版圆圈选中，文字也有底色](thumbs/wai-survey.webp)

**复现。** 在公园问题里，只点第二行左侧的 `Central Park` 文字。原版圆圈仍空，直接点左侧 13 × 13 像素的圆圈才选中。修复版点字即选中。浏览器中该控件关联的 `label` 数从 0 变为 1；两页都未提交问卷。

**设计决定。** 尺寸、配送方式、预约时段都要让用户能点自己读到的文字。将单选框和文案排在一个标签里，或用 `for` 关联；用 `fieldset` 和 `legend` 保留问题。选中时保留圆点等形状提示。若旁边另有“查看条款”，让链接拥有独立的点击范围。

**复测。** 换成两行中文选项与长英文地名，在手机上点第二行末字，再点相邻项，确认只有目标项被选中。键盘进入后用方向键切换，焦点应跟随可见选项。无需等过渡动画结束才能辨认状态。

## 价格表：每列都对齐，仍然看不懂末列价格

[票价原版](https://www.w3.org/WAI/demos/bad/before/tickets.html) · [修复版](https://www.w3.org/WAI/demos/bad/after/tickets.html) · [WAI 评估，见 1.3.1、3.1.4](https://www.w3.org/WAI/demos/bad/before/reports/tickets.html)

![票价表局部：上图用 FS、RS、DC、ST，下图展开座位名称和分组，各行的价格保持横向可比](thumbs/wai-tickets.webp)

**复现。** 只看上图，尝试说清末行 `$23.90` 买的是什么。`ST` 没有释义，团体条件也只出现在上方一行。下图可追到 `Group (5 or more)`、`Les Garçons de la Plage` 和 `Special Tables`。核对页面标记：原版组名是加粗的普通单元格，修复版价格格的 `headers="c11 c5 c13"` 分别指向组、座区、演出。

**设计决定。** 多维报价和型号对比要保留可读的行列名及程序关联。紧凑版可缩小单元格内边距，先保住票种、单位和资格条件。只有一维价格时，直接写全“项目＋价格”即可。

**复测。** 把英文全称换成中文座区名，保留“5 人及以上”和币种。手机横移至最右列、纵移至最后一组，确认仍能说出三个条件；若改成卡片，逐项重复必要的行列名。表头淡出或收起时也要能找回对应关系。
