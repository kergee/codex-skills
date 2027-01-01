# 来源与本次修改

公开整理版 v1.2.0，2027 年 1 月 1 日。各子目录沿用各自的许可与署名。本合集没有为不同来源的代码统一更换许可证。第三方名称和图标归各自权利人所有。

## 个人整理

- `de-ai-writing` 的写作、改稿和审读流程。用通用参考页替代个人旧稿索引，编辑例句为练习。
- `research-*` 七项中文科研工作流程及辅助脚本。替换个人工具箱路径、专属审稿表和内部案例。`research-revision` 的中文预审参考页保留对 P-Accept v4.1 方法的说明。
- `install.py`、可合并的工作规则与示例。压缩包中不带用户配置文件、真实文库、原始业务材料和运行日志。

## v1.2.0 课题与论文工作方法

本次根据中文教改课题和期刊写作场景整理了五份专项指引。跨学科初读、方案取舍与路线图核对参考 Roxy 的教师科研实践分享。预试与停止条件参考 ZCZ’s Odyssey 的快科研复盘。分层阅读参考 Fred-New 的文献阅读经验。以上内容按实际任务重新编写，未附原帖、截图或第三方工具配置。

[中文期刊论文流程图](examples/journal-workflow.drawio)由本项目绘制，随附嵌入同一份图表的 PNG。公开示例不含真实稿件、内部评审、个人判断记录或本机文件路径。

## v1.1.0 科研工具来源

- [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb) 的题录管理、数字一致性、配色和审稿方法。引文技能的 [BibTeX 解析与输出函数](skills/research-citations/scripts/bibtex_cn.py) 节选自该项目。三个目录分别保留 MIT 声明，见[引文](skills/research-citations/references/K-Dense-LICENSE.md)、[证据](skills/research-evidence/references/K-Dense-LICENSE.md)、[返修](skills/research-revision/references/K-Dense-LICENSE.md)。
- 图表独立阅读参考 [Zhuang Liu 团队的 Figure Guide](https://github.com/zlab-princeton-internal/figure-guide/blob/9efba2eb4b2bbfc72a6ae0563c2f147dbf2eee6e/README_CN.md) 和 [PaperDraw](https://github.com/xzx34/PaperDraw/blob/a35dad39ad33a7f6e1b14fcfeea69d45e2c4a09d/README.zh-CN.md)。匿名与署名恢复参考 [anonymize-paper](https://github.com/ShaishavMaisuria/research-paper-lifecycle-skills/blob/cf30d6452cc6fd0570dd760eb65696f4a3485398/skills/anonymize-paper/SKILL.md)。按中文期刊工作流程重新编写，无需安装这些项目。
- 本版使用通用核验示例。示例题录仅用于离线演练。内部恢复清单、真实稿件、私人文库及本地测试记录均不随包分发。

## 基于上游的八项改编

- [Lauren Tan 的 pstack](https://github.com/cursor/plugins/tree/af458a9b16b38f5777f6961c27cd628910380dfa/pstack) 对应 `impact-review`、`root-cause`、`prevent-repeat`、`teach-code`。从 blast-radius、bug-fix、correct、teach / how / why 等流程整理中文入口、任务分工和验证步骤。四个目录分别附带 MIT 许可证。
- [JGraph 的 Codex draw.io 技能](https://github.com/jgraph/drawio-mcp/tree/719bf5a72bc3c12e97c4c8c0aae10abab624ea4f/plugins/codex/drawio/skills/drawio) 增加中文触发说明和可编辑导出、回读脚本，保留转换脚本与许可。改编版按 [AGPL-3.0](skills/drawio/LICENSE) 分发，不含 Desktop。
- [Archify 3.5.0](https://github.com/tt-a1i/archify) 修改中文入口和任务分工，附配套渲染器、校验和示例。保留 [Apache-2.0](skills/archify/LICENSE)、[历史 MIT](skills/archify/LICENSE-MIT)、[NOTICE](skills/archify/NOTICE) 和 [第三方说明](skills/archify/THIRD_PARTY_NOTICES.md)。
- [ManimCE 社区版技能](https://github.com/adithya-s-k/manim_skill/tree/cef045011722d285692e3381d12d4d637da56e18/skills/manimce-best-practices) 增加中文课堂设计、渲染脚本与验收步骤，改为使用当前 Python 或指定的虚拟环境。保留 [MIT 许可证](skills/manim/LICENSE.txt) 和上游规则、示例。
- [auto-geogebra 1.10.0](https://github.com/zhjx19/auto-geogebra/tree/dcfefc6d7c0cb5a5ab401a00f9f8389572722e54) 调整教学入口和本地导出工具，增加滑块、构建和浏览器核验。通过命令行调用独立的 [GeoGebra Studio 0.6.2](https://github.com/YZDame/GeoGebra-Studio/tree/ff8839a4ca010a7e6b502b4aef68f584ad9ba038)。保留 [Apache-2.0](skills/auto-geogebra/LICENSE)、Studio 的 [GPL](skills/auto-geogebra/studio/LICENSE)、历史 MIT、Gikz 及相关声明，见[组件记录](skills/auto-geogebra/SOURCES.md)和[随包运行时源码](third-party/geogebra-studio/README.md)。不含 GeoGebra 在线引擎。
