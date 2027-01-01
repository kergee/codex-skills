# 构图与验收

## 从一份源文件开始

~~~json
{
  "title": "系数如何改变抛物线？",
  "mode": "2D",
  "showAxes": true,
  "commands": [
    "a=Slider(-2,2,0.1,1,240,false,true,false,false)",
    "SetValue(a,1)",
    "SetCaption(a,\"二次项系数\")",
    "f(x)=a*x^2",
    "B=(2,f(2))",
    "v=y(B)"
  ],
  "visibleLabels": ["B"],
  "checks": [
    {"set":{"a":-1},"expect":{"v":-4}},
    {"set":{"a":0},"expect":{"v":0}},
    {"set":{"a":1.5},"expect":{"v":6}}
  ]
}
~~~

让学生猜 a 变号会怎样。a 为零时图像与横轴重合，此时函数已经退化为常函数。可用短句或动态文字点明。在教室可同时用网页观察，再用原生文件改题。

- JSON 使用 Studio 的构图字段。可省略 filename，输出名固定为 lesson。命令用英文，中文文本用半角双引号。点用大写，向量用小写。先设非退化初值。上游纯文本示例也可直接作为输入，每行一条命令，三维例子请转成指定 mode 的 JSON。默认 2D。样式与 Math 对象分别处理。需要隐藏标签时优先设置 visibleLabels。网页默认处理网格，避免不兼容的显示命令。勿混用仅原生支持的按钮脚本。
- checks 各项从相同的初始值出发，set 写可变数值，expect 写依赖数值对象的预期结果，按绝对或相对误差 1e−7 核验。坐标先建 v=x(B) 等数值对象。用数学关系独立算预期值。没有 checks 只能证明生成和加载。读取源文件时先审核指令，避免加载外部资源和执行任意脚本。
- 3D 用 mode 为 3D 的 JSON。用 view3D 控制方向和视野，手动旋转看遮挡。三维图形视图可能隐藏原生滑块，可加 [截面示例](../examples/sphere.json) 中的 panel。slider 和 readout 分别指向可调数和结果，min、max、step 与构图一致。面板属于本地网页，原生文件中可在代数区修改同名参数。网页二次导出后注意复查自定义面板是否保留。

## 工具

- Python 3.10+，Node 22.12+。脚本从 Codex 桌面运行时或本地 Node 模块找 Playwright，使用本机 Chrome/Edge，必要时通过 CHROME_PATH 指定。浏览器使用临时会话，打开官方 GeoGebra 引擎。无需启动 MCP 或本地长期服务。
- build.py 源文件 输出新目录，支持 --format both、ggb、html。可用 --timeout 180 调整引擎等待秒数。--format check 只验静态规则和网页生成，不联网，无需输出目录。--format html --generate-only 可在无法联网时保留待验证的网页，明确提示还须联网打开。已有目录不会覆盖。
- 默认引擎渲染后导出 .ggb，再用独立空白引擎加载文件，核对对象名和数值，最后检查 ZIP 与 XML。preview.png 来自网页。report.json 中 engine 和 roundtrip 分别代表渲染和回读。只交网页时 roundtrip 为 false。修改用 source.json，换新目录构建。
- 对 Studio 暂不支持的原生命令，可单独运行下列工具。先用 scripts/validate_commands.py 和 scripts/validate_types.py 分别检查 TXT 的 JSON 输出。按钮注入只处理审核过的脚本和副本，参考 tools/example-buttons.scripts.json，运行 tools/ggb_patch.py --help。导出后看失败列表、未自动核验的命令、物件回读和画面。不要把未通过的临时文件当作成品。

~~~powershell
node "$s\tools\export_ggb.mjs" --page "$s\tools\page.html" --cmds .\commands.txt --out .\native.ggb --png .\native.png
python -X utf8 "$s\tools\verify_ggb.py" .\native.ggb
~~~

