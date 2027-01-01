---
name: auto-geogebra
description: "制作、修改或验证 GeoGebra 动态数学课件、.ggb 文件和交互式数学网页。即使没提软件名，用户想让学生拖动点、调滑块、改变参数看函数图像或向量联动、旋转立体看截面，或做可操作的动态几何实验时也用。适用于平面几何、函数、微积分、线性代数和三维数学演示。纯解题、静态插图、只要视频或非数学交互页面不选。"
metadata:
  upstream: "auto-geogebra 1.10.0"
  web: "GeoGebra Studio 0.6.2"
---

# GeoGebra 中文教学实验

先确定学生要改变哪个量、观察哪个量、用什么关系核对。按用户指定格式工作。要求“先给方案”时只给方案。信息足够就直接做，缺省值采用可解释的课堂例子。只有缺失条件会改变数学结论或交付目标时才问，不要求填写确认单。

## 做课件

1. 设计一个先猜后验的问题。用真正的依赖关系建模，保留自由点，避免画死坐标或把每个状态做成截图。优先可拖动对象或一个有界滑块。中文标签短，预留投影空间，颜色之外再用位置、线型或数值区分对象。检查垂直、共线、零值、重合和边界的数学含义。
2. 在任务目录写 UTF-8 JSON。先看 [输入和验证示例](references/codex.md)。可从 [向量点积](examples/dot.json) 或 [空间截面](examples/sphere.json) 改写。给关键变量加入独立计算的 checks，先运行静态检查，再构建。需要双格式或未指定格式的交互课件默认交付可编辑 GGB、Studio 网页和源文件。只要某种格式时用相应选项。
3. 用本文件所在目录下的脚本。以下 PowerShell 路径按用户级默认目录举例，安装在别处时按本文件实际位置调整。

~~~powershell
$s = Join-Path $HOME '.codex\skills\auto-geogebra'
python -X utf8 "$s\scripts\build.py" .\lesson.json --format check
python -X utf8 "$s\scripts\build.py" .\lesson.json .\课堂实验
~~~

4. 查看 report.json 和 preview.png。核实实际数值、图形比例、字体、遮挡以及拖动前后的变化。对需要拖动的任务，再实际拖动一次确认可用。构图或验证失败就修正并重跑，避免无意义重试。通过后给本地成品链接、一个操作提示、一个可核对的结果，说明未验证部分。网页每次冷启动需联网加载官方引擎。文件回读、桌面离线使用和教室投影是不同的验证范围。

## 按需查阅

- 高校主题查 [课程索引](references/course-routing.md)，中学查 [中学索引](references/k12-routing.md)。示例指令在 examples，具体模式查 [创作模式](references/patterns.md) 和 [交互模式](references/interaction-patterns.md)。
- 指令拼写与类型查 [校验规则](references/command-validation.md)、[常见失误](references/anti-patterns.md) 与 data/commands-index.json。网页版构图与标签查 [Studio 参数](studio/references/construction.md)，需要其它格式时查 [导出限制](studio/references/exports.md)。参考资料中的旧版入口和流程仅供查资料，以当前脚本和用户要求为准。
- 检查已有 GGB 先保留原件，查看归档内的 geogebra.xml、对象依赖及绑定脚本，不执行来历不明的脚本。按需读 [故障索引](references/qa-diagnosis.md)，用 `python -X utf8 "$s\scripts\diagnose.py" "滑块拖不动" --md` 查线索，再按实际文件验证。涉及系统故障时遵守工作区已有排障规则。
- 用户明确要求手写数学网页、其它引擎或视频时尊重指定技术。原 GeoGebra MCP 可继续操作既有画布，创建新课件无需依赖或清空它。不要把作品上传至第三方平台。
