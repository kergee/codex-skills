---
name: manim
description: 用 Manim Community 制作或修改中文教学动画、数学推导和计算机原理演示，输出可播放的视频和可编辑场景源码。适合把向量、矩阵、注意力、算法、进位等过程分步动画化，或处理已有的 ManimCE 场景。纯概念问答、静态流程图、可点击的网页实验、已有视频剪辑和 ManimGL 项目另选相应工具。
license: MIT
---

# Manim 中文教学动画

## 先想清楚学生要观察什么

- 按用户给定的年级、时长、画幅和交付格式制作。只有一个概念时先用一个具体小例子，让学生猜结果，再动起来验证。一次只改变关键变量，画面最后留出能停下来讲的结论。
- 初学者先看变化，再看公式。说明量的含义和固定条件，避免把特例讲成通则。用真实计算驱动画面，方向、长度、数字和结论保持一致。算法例子可标出当前输入、刚变化的状态及输出。
- 讲解用简短中文。文字、符号、颜色始终对应同一对象。投影画面留出边缘，尽量直接标注。慢放关键一步，答案出现前给思考时间。按用户需要安排声音，普通课堂演示可用无声字幕版。
- 区分用户要的分镜、代码和成片。交付成片时实际渲染，保留可修改的源文件。若只要方案或用户要求暂不执行，遵守范围。

## 本机制作

使用 `from manim import *`。中文用 `Text("夹角", font="Microsoft YaHei")`，公式用 `MathTex`，两者按基线或中心对齐。避免把中文送入默认 LaTeX。用 `ValueTracker` 和 updater 联动对象，数字边界和正负号要预留空间。

本技能附带 [渲染脚本](scripts/render.py)，使用独立 Python 环境及系统 FFmpeg。仅运行自己编写或已经审查的场景。把脚本路径解析到当前技能目录，以下命令适用于默认安装位置。在项目目录中运行，源文件和场景类名按实际替换。

```powershell
$render = Join-Path $HOME '.codex\skills\manim\scripts\render.py'
python -X utf8 $render .\lesson.py Lesson .\预览.mp4 --preview
python -X utf8 $render .\lesson.py Lesson .\教学动画.mp4
```

默认横屏 1080p、30 帧。先用当前 Python 环境的 `python -m manim --version` 确认安装了社区版。渲染脚本默认使用当前解释器，也可以用环境变量 `MANIM_PYTHON` 指向已装 Manim 的 Python 程序。需能在 PATH 中找到 ffprobe 和 FFmpeg。中文字体按系统选择。用 MathTex 时还需 TeX 和 dvisvgm。

## 按需查阅与验收

- [上游规则索引](upstream.md)列出全部示例和规则。需要时选读[文字排版](rules/text.md)、[公式](rules/latex.md)、[动态更新](rules/updaters.md)、[坐标轴](rules/axes.md)、[节奏](rules/timing.md)或[注意力示例](examples/attention/scenes.py)。上游示例按当前安装的社区版核对 API。
- 先预览，再按需出成片。用 FFmpeg 抽取讲解开始、关键变化、过渡和结尾帧，目检中文、公式、遮挡和边缘。复算至少一个中间状态与终值，核对分辨率、时长、解码及要求的音轨。发现问题修正并复测。
- 回复给出视频、源码、简短的课堂用法和真实测试范围。自动选择、技能被读取、影片渲染成功分别说明。

改编自 [adithya-s-k/manim_skill 的社区版技能](https://github.com/adithya-s-k/manim_skill/tree/cef045011722d285692e3381d12d4d637da56e18/skills/manimce-best-practices)，保留 [MIT 许可](LICENSE.txt)。
