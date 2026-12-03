# paper-guide

一个 [Claude Code](https://claude.com/claude-code) skill：给它一篇论文的 PDF（或 arXiv 链接）和 project 主页，它生成一份**单文件、可离线分享的中文交互式论文导读网页**。

导读以图和交互为主，文字只做旁白：

- **公式逐符号可点**：每个符号弹出"定义 / 来源 / 下游用途 / 易混淆点"，同一变量全文同色，公式后紧跟代入数字的例子。
- **重绘的系统流程图**：节点和连线都可点，点连线高亮起止节点并说明传递的数据。
- **可播放的流程动画**：一步步演示方法的核心循环，可暂停、步进、拖动进度。
- **概念图解、结构板、滑块实验**：把"对象长什么样""模型内部怎么连""一个量怎样随另一个量变"画出来。
- **逐字引用原文**：英文原句加中文释义，链接到论文页码；构建时逐条与论文文本比对，不是逐字的直接报错。
- **论文原图与官方视频**：原图内嵌、可点击放大；视频点击后才加载，不自动播放。
- **路线对比**：本文与其他方向最大的一个差别，每条被比较的路线是一个可点开的小栏。
- **方法再思考**：这条路线可能没考虑到什么、只看背景和目标还能怎么做、能迁移到哪里。全章标明是导读的推断。
- 日间 / 夜间配色、可拖动的悬浮目录、阅读进度、打印为 PDF。

![可播放的训练回合流程](docs/flow-player.jpg)

![方法再思考：每个盲点配一张"何时不成立"的示意图](docs/rethink.jpg)

## 安装

需要 Claude Code、Python 3.9 及以上、PyMuPDF。

```bash
git clone https://github.com/Nat-J/paper-guide.git ~/.claude/skills/paper-guide
```

```bash
pip install pymupdf
```

装在 `~/.claude/skills/` 下对所有项目生效；只想在某个项目里用，就克隆到该项目的 `.claude/skills/paper-guide`。

## 使用

在 Claude Code 里给出论文和主页：

```text
/paper-guide @/path/to/paper.pdf https://project.page/
```

或者直接说：

```text
用 paper-guide 给这篇论文做导读：@/path/to/paper.pdf，项目主页 https://project.page/
```

- 只有 arXiv 链接也可以，不必先下载 PDF。
- 有官方代码仓库就一起给，导读引用代码时会固定到当时的 commit。
- 想改默认做法在同一句话里说明，例如"重点讲实验部分"。

产出是当前目录下的 `<论文短名>_paper_guide.html`。正文、公式、数据、原图和交互都在这一个文件里；官方视频和外部链接需要联网。

## 它怎样工作

1. **取素材**：提取论文全文、按图注自动裁出图表、列出项目页的视频和链接。
2. **定提纲和图示清单**：先列出每章要画的图和要做的交互，再动笔。
3. **写草稿**：从 `assets/template.html` 出发，按 `reference/components.md` 的组件写。
4. **构建并检查**：内联样式、脚本和图片成单文件，同时跑下面的检查。
5. **浏览器实测**：解释卡、流程图、动画、视频、暗色、窄屏逐项确认。
6. **归档到文献库**（可选，见下）：有文献库就自动归档并同步 GitHub。

### 自动归档到文献库

如果本机有 [paper-library](https://github.com/Nat-J/paper-library)（默认在 `~/Documents/paper-library`，可用环境变量 `PAPER_LIBRARY` 指到别处），导读做完后会自动调用它的归档命令：复制导读、更新文献目录、提交并推送到文献库的 `origin`。没有文献库时这一步自动跳过，只在当前目录留下 HTML。

文献库里配置了 Obsidian 库时，归档命令还会把导读链接进 Obsidian 并建一张笔记，配置方法见 paper-library 的 README。

归档只包含导读这一个 HTML，不含论文 PDF。导读里嵌有论文原图，文献库是公开仓库时这些图也随之公开。

### 构建时的检查

`scripts/build.py` 把这些当作错误，不清零不算完成：

| 检查 | 要求 |
|---|---|
| 引文 | 每条原文引用逐字出现在论文文本里 |
| 图文比例 | 不点开可见的正文字数 ÷（图示 + 交互）≤ 380 |
| 重绘图 | 至少 10 张 SVG |
| 每章 | 至少一处不点开就能看到的图示或交互（阅读索引除外） |
| 可见性 | 至少一半图示不点开可见 |
| 必备组件 | 可播放流程、概念图解、滑块实验、结构板各至少一个 |
| 路线对比 | 至少 2 条可点开的对比路线 |
| 方法再思考 | 盲点、替代方案、迁移三节齐全 |
| 链接与词条 | 页内链接、标签页、术语词条、流程图连线都能对上 |
| 媒体 | 视频必须按需加载，图片必须有替代文字 |

比例的阈值来自范本导读的实测值（每处图示约对应 291 字正文）。

## 目录

| 文件 | 用途 |
|---|---|
| `SKILL.md` | skill 入口：流程与内容规则 |
| `reference/components.md` | 组件目录、SVG 画法 |
| `assets/template.html` | 草稿骨架，含每种组件的最小写法 |
| `assets/guide.css`、`assets/guide.js` | 设计系统与运行时，构建时自动内联 |
| `scripts/extract.py` | 取论文文本、裁图表、列项目页媒体 |
| `scripts/build.py` | 构建单文件并检查 |
| `scripts/serve.py` | 预览用静态服务器 |

## 脚本也可以单独用

```bash
python3 scripts/extract.py text paper.pdf -o work/
```

```bash
python3 scripts/extract.py figures paper.pdf -o work/figs --jpg
```

```bash
python3 scripts/extract.py site https://project.page/
```

```bash
python3 scripts/build.py work/guide.src.html -o paper_guide.html --paper work/paper.txt
```

查看任意一份已生成导读的图文比例：

```bash
python3 scripts/build.py paper_guide.html --measure
```

## 已知限制

- 只在一篇论文（SimToolReal，arXiv 2602.16863）上完整跑过。
- 生成一份导读耗时较长，那次用了一小时以上。
- 自动裁图按图注位置猜测，需要逐张检查；纯文字表格要手工转写。
- 导读默认是中文，面向懂机器学习但不熟该子方向的读者。
- 手机宽度下部分图内标注偏小。
- "方法再思考"一章是模型的推断，没有实验支撑，读的时候请当作讨论提纲。

## 许可证

[MIT](LICENSE)。许可证只覆盖本仓库的代码和文档；用它生成的导读里嵌入的论文原图与视频不在其内。

## 来源

页面样式和一部分交互脚本提取自一份 SimToolReal 论文导读网页，并在此基础上扩展。导读中嵌入的论文原图与视频版权归各论文作者所有。
