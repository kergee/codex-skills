# 在解压目录做几个小实验

以下命令在含有 `install.py` 的目录中运行。所有人员和业务规则均为教学演示。

## 编辑论文流程图

[中文期刊论文写作与投稿流程](journal-workflow.drawio) · [PNG 预览](journal-workflow.drawio.png)

在解压后的 `examples` 目录里，用 draw.io Desktop 打开任一文件。选中“查明原因”，向左拖动少许，确认连线跟随。双击文字可修改标签。建议另存副本。

PNG 内嵌整张图。请从压缩包中取原文件，截图、聊天软件压缩或图片转存可能丢失可编辑内容。安装 draw.io Desktop 和 Python 后，也可在仓库根目录检查内嵌副本与源图是否一致。

~~~powershell
python skills/drawio/scripts/export_drawio.py examples/journal-workflow.drawio --verify examples/journal-workflow.drawio.png
~~~

## 看看哪张图片能修改

用 draw.io Desktop 的“文件 → 打开”分别选 A.png、B.png，试着移动“按设备类别派单”，观察连线。两张图在普通看图软件里的像素完全相同。B 保留了源图。把 B 单独复制到空目录，改个名字再打开，也能继续改图。

![设备报修示例](A.png)

生成自己的可编辑导出件。程序拒绝覆盖已有文件，请选空输出目录。

```powershell
python skills/drawio/scripts/export_drawio.py examples/repair.drawio --verify examples/B.png
python skills/drawio/scripts/export_drawio.py examples/repair.drawio -f pdf svg png --out-dir out
```

## 做一份点开看说明的审批流程

```powershell
node skills/archify/bin/archify.mjs validate workflow examples/approval.json
node skills/archify/bin/archify.mjs render workflow examples/approval.json approval.html
node skills/archify/bin/archify.mjs check approval.html
```

在浏览器里打开 `approval.html`，点击“办公室检查材料”。审批条件与学校实际制度无关。

## 备课

```powershell
python skills/manim/scripts/render.py examples/binary_carry.py BinaryCarry carry.mp4 --preview
python skills/auto-geogebra/scripts/build.py skills/auto-geogebra/examples/dot.json --format check
python skills/auto-geogebra/scripts/build.py skills/auto-geogebra/examples/dot.json dot-lesson
```

动画使用微软雅黑字体，缺少该字体时可在副本中替换。GeoGebra 第一条命令检查构图，第二条还会启动浏览器、联网加载数学引擎并回读课件。需要时先在当前工作目录安装 Playwright。调节两个单位向量的夹角，观察 60°、90°、120° 对应的点积。

## 对一下分母和小计

```powershell
python skills/research-evidence/scripts/score_audit.py examples/scores.csv
python skills/research-grant/scripts/budget_check.py examples/budget.csv --total 30
```

三行记录中两行已判，一行待复核。两行已判中，一行与独立参照同分。预算样例故意把 3 × 12 的小计填成了 30，差额为 −6。
