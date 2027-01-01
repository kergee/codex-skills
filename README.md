# 我在教学和工作中用的 16 个 Codex 技能

从一张可以改字的 PNG 开始。下载后打开 `examples`，用 draw.io Desktop 分别打开 `A.png` 和 `B.png`。找找哪一张能把“按设备类别派单”单独拖走。[实验说明](examples/README.md)

[下载 v1.2.0 压缩包](https://github.com/kergee/codex-skills/releases/download/v1.2.0/codex-skills-v1.2.0.zip) · [发布记录和校验值](https://github.com/kergee/codex-skills/releases/tag/v1.2.0) · [论文流程图](#中文期刊论文写作与投稿流程) · [科研技能速查](#科研技能速查) · [本地测试](TESTS.md) · [来源与改动](SOURCES.md)

这套中文技能里，8 项是自己整理的写作和科研流程，另 8 项在公开项目基础上做了中文适配或增加了脚本。只收自用和改过的版本。需要配套的程序或参考资料时，随技能一起保留。可以挑几项安装。

## 先选你要做的事

| 想做什么 | 选哪个 | 可以这样问 Codex |
| --- | --- | --- |
| 画可编辑的图 | [drawio](skills/drawio/SKILL.md) | 帮我画个学校设备报修流程图，导出 PNG。 |
| 做交互讲解 | [archify](skills/archify/SKILL.md) | 做成离线网页，点一个节点就能看这一步由谁处理。 |
| 放动画 | [manim](skills/manim/SKILL.md) | 用四位二进制演示 7 加 1，进位前停三秒。 |
| 让学生动手 | [auto-geogebra](skills/auto-geogebra/SKILL.md) | 做个能拖动夹角的向量点积实验，给网页和 GGB。 |
| 改中文 | [de-ai-writing](skills/de-ai-writing/SKILL.md) | 把这段简讯写得自然点，保留试运行范围。 |
| 整理研究材料 | [research-knowledge](skills/research-knowledge/SKILL.md) | 把这两段课堂记录整理成卡片，保留出处，先别入库。 |
| 定选题 | [research-topic](skills/research-topic/SKILL.md) | 从这次作业复核中能提炼出什么问题？还有哪种解释？ |
| 查引文 | [research-citations](skills/research-citations/SKILL.md) | 哪篇原文直接支持第二段的判断？给我页码和缺口。 |
| 核对结论 | [research-evidence](skills/research-evidence/SKILL.md) | 统计这份表的已判覆盖率。能不能据此说评分准确？ |
| 选期刊 | [research-journal](skills/research-journal/SKILL.md) | 对比这三篇同栏论文，判断我的稿子多解决了哪个问题。 |
| 投稿和返修 | [research-revision](skills/research-revision/SKILL.md) | 对照两版稿件，找出在回复信中答复了却漏改的地方。 |
| 申报课题 | [research-grant](skills/research-grant/SKILL.md) | 按指南核对匿名活页和预算，列出需要我确认的条目。 |
| 看懂代码 | [teach-code](skills/teach-code/SKILL.md) | 用 0 分这个例子，带我走一遍成绩显示代码。 |
| 评估改动 | [impact-review](skills/impact-review/SKILL.md) | 如果用空值表示缺考，统计和导出会受哪些影响？ |
| 排查异常 | [root-cause](skills/root-cause/SKILL.md) | 已录入 0 分，为什么页面显示缺考？只查原因，先别改。 |
| 防止再犯 | [prevent-repeat](skills/prevent-repeat/SKILL.md) | 已经找到原因了，请加回归测试，区分 0 分、空值和未提交。 |

## 科研技能速查

v1.2.0 更新课题申报、研究证据和文献核查三个技能。下面前五项按需读取。只查预算、复算一个百分比或比对 DOI 时，可直接做单项核对。

| 拿到什么材料 | 可以这样问 | 核对方法 |
| --- | --- | --- |
| 立项依据 | 先只看这一段，用跨学科评审的口吻复述研究问题。哪一句最先让你困惑？ | [陌生评审初读](skills/research-grant/references/first-reader.md) |
| 课题任务和周期 | 只有半年，哪些任务能合并或延后？不能牺牲哪些验收条件？ | [方案取舍](skills/research-grant/references/scope.md) |
| 申报技术路线图 | 查每条箭头的原文依据，标出并行任务、无依据的连线和反馈结束条件。先别画。 | [路线逻辑](skills/research-grant/references/route.md) |
| 试点记录 | 哪些结果支持扩大，哪些应停止，哪些只能暂缓？查一查有没有漏计的样本和成本。 | [预试与停止条件](skills/research-evidence/references/pilot.md) |
| 一组文献 | 帮我排阅读顺序，找出需要回到原始研究核对的综述结论。 | [分层阅读](skills/research-citations/references/reading.md) |
| 论文、Zotero 导出或 BibTeX | 先离线找重复 DOI，核对题名、作者顺序和页码。哪些引述还得回原文确认？ | [题录核对](skills/research-citations/references/cn-checks.md) |
| 摘要和数据表 | 核对各处的分母和百分比。能否把这个变化归因于新方法？黑白打印能分清各组吗？ | [数字与灰度](skills/research-evidence/references/cn-checks.md) |
| 论文图表及图注 | 先只看表 1 和表注，写一句能看出的事实，再看正文有没有夸大。 | [独立阅读](skills/research-evidence/references/figure-reading.md) |
| 外审意见、两版稿件、回复信 | 逐条指出漏答、已答未改和仍缺依据的地方，保留意见编号。 | [主张与返修](skills/research-revision/references/cn-checks.md) |
| 匿名稿或录用稿 | 按刊规制作匿名副本，恢复清单放在送审包外。录用后在最新稿恢复署名，保留返修正文。 | [匿名与恢复](skills/research-revision/references/blind-review.md) |

题录脚本默认离线。只在获准时用公开 DOI 联网查题录。匿名核对脚本只读，不能替代对图片、修订、元数据和附件的检查。未公开稿件和个人信息请留在获准环境内。

## 中文期刊论文写作与投稿流程

[可编辑源图](examples/journal-workflow.drawio) · [查看完整 PNG](examples/journal-workflow.drawio.png) · [编辑和回读方法](examples/README.md#编辑论文流程图)

从实践问题出发，沿中间的主线走到录用定稿。遇到证据不足、退稿或返修，沿橙色箭头查看下一步。左侧列出每个阶段可选的技能。课题申报是独立任务，按需选用。

<details>
<summary>展开查看流程图</summary>

![中文期刊论文写作与投稿流程](examples/journal-workflow.drawio.png)

</details>

## 安装

完整解压 ZIP。仅体验 PNG 实验无需安装技能。使用技能前先看对应的 `SKILL.md` 和脚本。

**手动安装**　将选中的技能文件夹从 `skills` 复制到自己的用户技能目录。以 Windows 为例，安装后的文件应为 `%USERPROFILE%\.codex\skills\drawio\SKILL.md`。先检查 `~/.agents/skills` 和 `~/.codex/skills` 中是否已有同名技能，保留个人改动。不要把整棵仓库当作一个技能。

**脚本安装**　有 Python 3.10 或以上版本时，可在包含 `install.py` 的目录运行。默认只预览，加上 `--apply` 才会复制。可用 `--dest` 指定另一目录。

```powershell
python install.py
python install.py drawio archify --apply
```

第二行只装两个绘图技能。要装全部 16 项，用 `python install.py --apply`。同名目录会跳过。脚本不安装软件、不联网、不写配置文件。卸载时只移走自己刚安装的技能文件夹，手工加过的规则也一并移除。

**从旧版升级**　先把要升级的同名目录完整备份到技能搜索路径以外，确认备份可读。把旧目录移出搜索路径，再在新解压目录中按需运行下面的命令。已有的个性化改动逐项合并，避免用旧文件覆盖新规则。

```powershell
python install.py research-grant research-evidence research-citations --apply
```

以上命令只安装 v1.2.0 改动的三项。从 v1.0.0 直接升级，若还要用 v1.1.0 的匿名与署名恢复功能，按同样方式一并更新 `research-revision`。

新开会话，输入 `$` 查看技能。可先试 `$drawio 帮我画一张设备报修流程图`。要按自然语言选择，参考 [AGENTS.example.md](AGENTS.example.md)，把所需的段落合并进自己的 `AGENTS.md`。保留已有内容，按实际安装的技能调整规则。装了绘图组合后，普通图默认给可编辑的 `.drawio`，交互讲解和仓库导览用 Archify。三种导出格式默认保留图表副本。只想分享画面时说“导出静态 PNG，不带源图”。

## 需要另装什么

| 任务 | 环境 |
| --- | --- |
| 中文写作、工程分析和科研审读 | 直接使用文字指引。科研辅助脚本用 Python 3.10+ 标准库。查文库、操作办公软件等另需相应工具和授权。 |
| draw.io | 生成原生 XML 可直接进行。嵌入和回读需 Python 及 [draw.io Desktop](https://github.com/jgraph/drawio-desktop/releases)。Mermaid 转换可能联网，敏感图优先用原生 XML。 |
| Archify | Node.js 18+，浏览器检查需要 Chrome 等兼容浏览器。用本地源码做导览前核对允许读取和分享的范围。 |
| Manim | Manim Community、FFmpeg、ffprobe 和可用中文字体。公式另需 TeX、dvisvgm。可用 `MANIM_PYTHON` 指定虚拟环境的解释器。只运行信任的场景。 |
| GeoGebra | Python 3.10+、Node.js 22.12+。完整验证还需 Playwright、Chrome 或 Edge，网页启动时联网载入 GeoGebra 引擎。可用 `CHROME_PATH` 指定浏览器。 |

## 换成自己的材料

- [写作参考页](skills/de-ai-writing/references/wechat-voice.md) 提供个人偏好模板。可以只在本地填写，也可以在会话里临时给一篇自己的文章。
- [科研卡片](skills/research-knowledge/references/library.md) 默认正式库为 `~/.research-knowledge/library.json`。预览不落盘。演练时另指定 `--library`，别把真实材料放进仓库。
- 图片和 PDF 里可能有其他页面、隐藏图层和备注。公开前核对源文件，必要时只交付静态副本。各技能的协议、上游项目、改动和软件依赖见 [SOURCES.md](SOURCES.md)。
