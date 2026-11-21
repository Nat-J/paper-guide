# 组件目录

常用组件的最小写法在 `assets/template.html` 里；模板里没有的（分段按钮、分支面板、多行公式、滑块实验、iframe 视频）写法在本文件。

## 页面骨架（不要改结构）

| 区块 | class | 说明 |
|---|---|---|
| 顶栏 | `masthead` | 领域名 + 项目主页 / PDF 链接 + 打印按钮 |
| 题头 | `hero` `hero-note` `tag-row` | 短名（后半段包在 `<span>` 里变色）、中文副标题、英文全名、一句话洞见、3–4 个标签 |
| 首读路径 | `route-strip` | 5–6 个问题，各跳到回答它的章节 |
| 章节 | `<section class="section" id>` + `section-head` + `section-no` | 编号两位数，从 00 起。`id` 用英文短词 |
| 小节 | `<h3 class="block-title" id>` | 有 `id` 的才会进目录。文字以"2.1 · "开头 |
| 目录 | `reading-panel` + `reading-fab` | 由脚本按章节和小节自动生成，链接区留空 |
| 页脚 | `footer` | 依据的论文版本、整理日期、数据来源声明 |

`<html data-guide="slug">` 决定配色偏好的存储键，每份导读用自己的 slug。

## 正文组件

| 用途 | 写法 |
|---|---|
| 章首导语 | `<p class="lead">` |
| 三阶段总览 | `beginner-phases`（固定 3 格） |
| 关键数字 | `intro-stats` > `stat`（`<b>` 数字、`<span>` 名称、`<p>` 口径） |
| 强调 | `callout`（提醒）/ `callout green`（澄清、结论）/ `callout red`（不要误读） |
| 并列卡片 | `grid-2` / `grid-3` > `card`，卡片顶上可加 `note-label` |
| 白话引入 | `<p class="beginner-explanation"><strong>问题？</strong>解释` |
| 对比表 | `comparison` > `table`，本文方法那一行加 `class="highlight"` |
| 状态流 | `state-flow` > `state` / `arrow`，`state error` `state recovery` 变色 |
| 折叠细节 | `<details class="details"><summary>` + `details-body` |
| 依据行 | `<p class="source">依据：<a href="…#page=N">论文 vN · §X ↗</a></p>` |
| 原文引用 | `blockquote.paper-quote` > `span.original[lang=en]` + `span.gloss` + `cite` |
| 条形图 | `bar-chart` > `bar-row`，数值写在 `style="--value:89.3%"` 和 `<output>` |
| 路线对比 | `h3#approach-contrast` + `callout green`（最大差别）+ 若干 `details.details.rival`，`summary` 里用 `<small>` 写一句话差别，正文用 `dl.kv` |
| 再思考卡片 | `section#rethink` 下三个小节 `#rethink-blindspots` `#rethink-alternatives` `#rethink-transfer`，每条是 `card` + `note-label`（写明"导读推断 / 导读设想"）+ `dl.kv` |
| 键值列表 | `dl.kv`：左列小标题，右列说明；窄屏自动变单列 |
| 阅读索引 | `ul.reading-path`：左边原文位置链接，右边"读它能回答的问题" |
| 参考来源 | `ol.refs` |
| 代码 / BibTeX | `<pre class="step-code">` |

## 图示组件

这些组件是"图文比例"达标的主力。写法都在模板里，这里讲规则。

| 用途 | 组件 | 要点 |
|---|---|---|
| 讲清几个容易混的概念 | `concept-gallery`（`data-tabs`）| 3–6 个标签，每个一张 SVG + 右侧"表示什么 / 从哪里来 / 传到哪里"。全用同一个示意对象，读者才能比较 |
| 模型或算法内部结构 | `arch-board` | 自上而下的方框：`arch-observation` 输入 → `arch-memory-row`（状态 → 核心模块 → 状态）→ `arch-norm` → `arch-mlp` + `arch-layer-chain` → `arch-head` → `arch-actions`。按论文实际结构增删行，方框里写真实维数 |
| 一个过程怎样一步步发生 | `flow-player` | 见下 |
| 一个量怎样随另一个量变 | `goal-lab` 滑块实验 | 见"滑块实验" |
| 场景、硬件、对比、失败情形 | `figure.illus` > `svg` | 自由绘制，用下面的绘图类 |
| 数据接口 | `tokens` > `token`（`t-blue` `t-gold` `t-orange` `t-purple` `t-teal` `t-pink` `t-red`）| 一种数据一种颜色，全文一致；`<b>` 名称 + `<small>` 形状或频率 |
| 每次测试的离散程度 | `dot-chart` > `dot-row` > `dot-track` | 每个 `<i style="--x:77.5%">` 一次测试，`<i class="mean">` 是均值线。行名列宽 120px，名字写短 |
| 再思考的每个盲点 / 替代方案 / 迁移场景 | `concept-gallery`，一个标签一条 | 左边一张示意图（盲点画"何时不成立"，替代方案画与本文的结构对比），右边 `dl.kv` |
| 平均值比较 | `bar-chart` | |
| 多张原图并排 | `figure-strip` | 每张仍是可放大的 `plain-figure` |

### SVG 画法

- `viewBox` 统一：概念图 `0 0 480 260`，横幅示意宽 850（高按内容，220–300），流程场景 `0 0 440 300`。放在标签页或对比小栏里的半宽示意用 `figure.illus.narrow`，`viewBox` 宽 480。
- 窄屏上 `illus` 横向滚动而不缩小，所以图内文字按 11–14px 画即可，不用为手机放大。
- 只用这些类上色，日间 / 夜间自动适配，不写死颜色：
  - 填充形状：`i-blue` `i-green` `i-teal` `i-gold` `i-purple` `i-orange` `i-red`；虚线轮廓 `i-ghost`（目标、参考位置）
  - 线：`i-line` 实线、`i-dash` 虚线；加 `s-blue` … `s-red` 改线色；加 `i-arrow` 带箭头（箭头定义在模板 `<body>` 开头那个零尺寸 SVG 里，全页共用，不要删）
  - 实心点：`f-blue` … `f-red`
  - 文字：`i-strong` 标题、`i-text` 标注、`i-small` 说明；加 `c-blue` … `c-red` 让标注与它指的对象同色
- 对比图里"与本文不同的部分"统一用红色（`i-red`），不占用公式配色里已有含义的颜色。
- 颜色含义与公式配色一致（例如当前状态蓝、目标金、动作橙），全篇不变。
- 图里用 ①② 编号，说明写在 `figcaption`，不要把长句塞进图里（单个标注超过 30 字 `build.py` 会警告）。
- 每张图给 `role="img"` 和一句 `aria-label`，说清图在表达什么。
- 物体用简单几何形状示意即可（长方形手柄 + 方块头部、折线手臂、圆点关键点），不追求写实，但比例和相对位置要对。
- 画完在浏览器里看一眼：文字不出框、不压线、不重叠。

### 可播放流程 `flow-player`

演示方法的核心循环（训练一步、推理一步、数据处理一遍）。`data-steps="N"` 是总步数，`data-interval` 是自动播放间隔（毫秒）。

- 容器内任何元素加 `data-show="1 3 5-7"`，只在这些步显示。SVG 里的 `<g>`、右侧的 `.flow-step` 说明卡、`.flow-status` 里的数值都用它。
- `data-lit="4"`：该步发光强调。`data-dim="2-3"`：该步变淡。
- `.flow-stages button[data-go="k"]`：阶段按钮，点击跳到第 k 步；一个阶段可以跨多步。
- 步数 6–16 为宜。每步右侧一张 `.flow-step`：小标题 + 两三句 + 可选的数字。
- 需要连续运动（物体移动、数值滚动）时，在草稿末尾的 `<script>` 里监听 `flow:step` 事件（`e.detail.step`），自己改 SVG 属性。页面加载完会再发一次当前步的事件，所以监听器一定能收到第 1 步。
- 每一步必须恰好有一张 `.flow-step`，`build.py` 会逐步检查。
- 顶上的 `flow-scope` 写明数值是教学示例，以及这个动画没有演示什么。

## 变量解释卡

正文里只写：

```html
<span class="variable-term" data-variable-key="reward_goal">r<sub>goal</sub></span>
```

无障碍属性由脚本补齐。SVG 里用 `<tspan class="variable-term" …>`。术语表在页尾的 JSON 里，一个 key 一条：

```json
"reward_goal": {
  "symbol": "r_goal", "name": "目标到达奖励项",
  "definition": "它是什么：类型、维数、单位。",
  "origin": "谁产生它。", "destination": "谁使用它。",
  "note": "最容易混淆的一点。",
  "tone": "green",
  "url": "https://arxiv.org/pdf/…#page=5", "urlLabel": "论文 §III-B"
}
```

- `tone` 取 `green` `blue` `purple` `amber`。前三种按变量所属阶段选，与流程图泳道颜色一致；`amber` 留给不属于任何阶段的词条（评测指标、数据集、统计口径）。
- `symbol` `name` `definition` 必填。`note` 写"它不是什么"最有用。
- 关键术语（不只是数学符号）也做成 `variable-term`，例如"位姿""非对称 Critic"。
- 同一个 key 可以在全文反复使用；`build.py` 会报出没有词条的 key 和从未使用的词条。

## 公式

```html
<div class="equation formula-display" id="guide-equation-3">
  <div class="eq-label">目标奖励 · 论文式 (2)</div>
  <div class="formula-row"><span class="formula-balance" aria-hidden="true"></span>
    <div class="math">…</div>
    <span class="formula-number" title="导读公式编号，非论文原编号">(3)</span></div>
  <div class="small">逐项读法。</div>
</div>
```

- 颜色：给符号加 `c-blue` `c-green` `c-teal` `c-gold` `c-orange` `c-purple` `c-pink` `c-red`。约定一套并全文保持，例如当前状态蓝、目标金、输出绿、动作橙。
- 分式：`<span class="frac"><span>分子</span><span>分母</span></span>`。求和、范数等用 Unicode（∑ ‖ ∈ ≤ 𝟙）。
- 多行公式：在同一个 `equation` 里连续放多个 `formula-row`，每行都保留 `formula-balance` 和 `formula-number` 两个 span（没有编号的行把编号 span 留空），否则列会错位。
- 文字版指标公式也用同一组件（范本："进度 = 已到达目标数 / 总目标数 × 100%"）。

## 流程切换（stepper / 分段按钮 / 标签页）

容器加 `data-tabs`，按钮写 `data-tab="面板id"`，面板是带该 `id` 的元素，非默认面板加 `hidden`。三种外观共用这一套：

- 步骤器：`<div class="stepper" data-tabs>` > `step-buttons` + `step-content`（见模板）
- 分段按钮：
  ```html
  <div class="scenario" data-tabs>
    <div class="scenario-head"><h3>标题</h3><div class="segmented" role="group" aria-label="选择情形">
      <button data-tab="case-a" aria-pressed="true">情形 A</button><button data-tab="case-b">情形 B</button></div></div>
    <div id="case-a"><div class="state-flow">…</div><p class="scenario-note">这种情形说明什么</p></div>
    <div id="case-b" hidden>…</div>
  </div>
  ```
- 分支按钮：
  ```html
  <div data-tabs>
    <div class="branch-buttons" role="group" aria-label="选择分支"><button data-tab="br-a" aria-pressed="true">分支 A</button><button data-tab="br-b">分支 B</button></div>
    <div class="branch-detail" id="br-a"><strong>小标题</strong><p>说明</p></div>
    <div class="branch-detail" id="br-b" hidden>…</div>
  </div>
  ```

页内链接指向隐藏面板里的元素时，脚本会自动切过去。

## 系统流程图

`figure.system-pipeline` > `svg.sys-svg`。画法：

- `viewBox` 宽 1140；每个阶段一条泳道 `rect.sys-lane-blue|green|purple` + `text.sys-lane-title`。
- 节点：`<g class="sys-node"><rect data-pipeline-node="id" …/>` + `sys-kicker`（12px 类别）`sys-title`（17px 名称）`sys-copy`（14px 说明）。核心模块用 `sys-policy`，产物用 `rect.sys-artifact`。
- 连线：`<g class="sys-route" data-pipeline-edge="id" data-tone="blue">`，里面两条**相同路径**：`path.sys-edge-blue`（可见，带箭头）和 `path.sys-route-hit`（透明粗线，负责点击）。虚线加 `sys-dashed`。
- 线上文字：`text.sys-label.sys-route-label[data-edge-label="id"]`。文字压在别的线上或贴着线时，在它前面加一个 `rect.sys-label-bg` 垫底；周围空白时不用加。
- 每条 `data-pipeline-edge` 在页尾 `#pipeline-edge-data` 里有一条：`tone source target sourceName targetName symbol name definition origin destination note`。`source` / `target` 必须是某个 `data-pipeline-node`。
- 路径只用水平、垂直线段（`M x y H x V y`），文字不压线、不出框；画完在浏览器里放大核对。
- 节点多于 10 个时拆成两张图（总览一张、核心模块内部一张）。一页可以有多张 `sys-svg`，各自可点；所有连线的词条都放在同一个 `#pipeline-edge-data` 里，key 全页唯一。

## 论文原图

模板里的 `plain-figure` + `figure-button[data-zoom]`。`alt` 写"论文图 N：读图结论"，它同时是放大窗口的标题。照片类图用 `--jpg` 裁，曲线图和表格用 PNG。单文件总大小控制在 5 MB 以内，超了就降低 `--dpi` 或减少原图。

## 视频

MP4 用模板里的 `video-shell`。YouTube / Bilibili 把 `<video>` 换成：

```html
<iframe data-src="https://www.youtube.com/embed/VIDEO_ID" title="官方讲解视频"
        allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen></iframe>
```

- `data-src` 而不是 `src`：点"加载"之前不发任何请求。
- iframe 版其余结构与 MP4 版完全相同：`video-placeholder`、`video-info`、`.video-start` 按钮都保留。
- 多段视频共用一个播放器：按钮组加 `data-video-for="播放器id"`，每个按钮带 `data-src` `data-title` `data-note`。
- 只值得一提的素材用 `card` 加外链即可，不必都做成播放器。

## 滑块实验（自写的小交互）

每份导读至少一个。逻辑写在草稿末尾那个单独的 `<script>` 里，保持在 30 行以内：读滑块 → 按论文公式计算 → 更新 SVG 和读数。图下注明"教学示意，非真实数据"，并写清用的是论文哪个参数。

```html
<div class="goal-lab">
  <div><span class="note-label">可交互示意 · 说明这张图画的是什么</span>
    <svg id="lab-svg" viewBox="0 0 440 300" role="group" aria-label="图示内容">…</svg>
    <p class="data-note">按论文的哪个参数计算；教学示意，非真实数据。</p></div>
  <div class="goal-controls">
    <label for="lab-x">参数名 <output id="lab-x-out"></output></label>
    <input id="lab-x" type="range" min="0" max="10" step="0.1" value="3">
    <div class="goal-readout" aria-live="polite"><span>读数名称</span><strong id="lab-value"></strong><span id="lab-status"></span></div>
    <p class="small muted">提示读者试一个能看出结论的取值。</p></div>
</div>
```

## 设计变量

自写样式只用这些，日间 / 夜间会自动切换：

`--paper` `--white` `--ink` `--muted` `--line` `--green` `--pale` `--amber` `--sand` `--red` `--rose` `--chapter` `--chapter-soft` `--chapter-line` `--formula-blue|green|teal|gold|orange|purple|pink|red` `--serif` `--sans`
