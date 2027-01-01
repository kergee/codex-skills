# 来源和许可

- 中文教学资料、指令库、校验器、样例和原生导出工具取自张敬信的 [auto-geogebra 1.10.0](https://github.com/zhjx19/auto-geogebra/tree/dcfefc6d7c0cb5a5ab401a00f9f8389572722e54)，见根目录 LICENSE。Codex 版改写入口，保留教学参考和命令示例，省略上游图片和预制二进制课件。tools/export_ggb.mjs 限制本机调试来源、保护文件、延长等待并核对回读对象名。
- 独立的 [GeoGebra Studio 0.6.2](https://github.com/YZDame/GeoGebra-Studio/tree/ff8839a4ca010a7e6b502b4aef68f584ad9ba038) 网页工具以原运行时和 CLI 放在 studio 下。许可证和第三方声明见 studio/LICENSE、studio/LICENSE-MIT 和 studio/THIRD_PARTY_NOTICES.md。通过本机子进程调用，未注册第二个技能。
- 2027-01-01 公开适配版调整了入口和运行环境定位。新增 Codex 中文入口、构建和浏览器核验脚本、可选的中文滑块面板及双格式示例。在线引擎从 GeoGebra 官方站点加载，备份不含浏览器、引擎、Python、Node 或 Playwright。
