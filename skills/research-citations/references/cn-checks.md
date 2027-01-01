# 中文期刊题录批量核查

按实际资料选一种输入。Python 3.10+ 标准库，从技能目录运行。默认离线。由助手把获准的题录整理成输入，避免要求作者为脚本重录。保留稿次和参考文献编号。只读任务不修改原件、Zotero 库、引文域或投稿系统。

~~~powershell
python -X utf8 scripts/doi_audit.py 论文.docx
python -X utf8 scripts/doi_audit.py 待查.csv --source 已核题录.json --source 原刊页.html
python -X utf8 scripts/doi_audit.py 公开题录.bib --online --bib-out 候选.bib
~~~

- DOCX 模式只定位可见 DOI 及主文档段号，禁止直接联网。可能漏掉域、图片、非标准字符、跨段记录。文末编号和 Zotero 域另用 citation_inventory.py。不要把段号当页码。
- 输入支持 UTF-8 CSV、普通 BibTeX、Zotero 导出的 CSL JSON 数组、保存的期刊详情页 HTML 或每行一条纯 DOI 的 TXT。只有 CSV 的 DOI 列必需，可留空。不要将整篇文章或整行引文塞入该列。作者按原顺序用中文分号分隔，英文姓名建议姓在前。页码写起止范围或文章号。
- --source 可重复，提供独立取得的题录 CSV、BibTeX、CSL JSON 或含 citation_doi 和 citation_title 等元数据的期刊 HTML。可从 Zotero 导出或从原页摘录。选用能确认来源的版本，不能用待核稿复制出的条目自证。对照库缺题名或有效 DOI 的项另列来源和记录序号，不参与匹配。多条对照命中时先判断版本。同名文章、不同 DOI、译名、姓名缩写、先行出版与卷期年份差异都要人工核实。
- 仅在允许公开查询时用 --online。只按经确认的公开 DOI 查询，其他字段在本地比较。不传稿件内容、作者列表、评审意见和账号信息。固定站点为 Crossref、DataCite，以及适配的《软件学报》和华东师大教育科学版详情页。按 DOI 匹配本地对照优先，已命中不再发请求。HTTP 412、登录限制、无元数据等均列待核。不要绕过访问限制。真实考题或未公开标识不得外查。
- --bib-out 仅新建候选文件，不覆盖同名文件。候选按 DOI 去重，包含可能和原稿冲突的来源记录。不要直接导入或替换正式参考文献。BibTeX 宏、拼接、TeX 转义、中文团体作者、外文姓名顺序和嵌套标记需复看。没有 DOI 时保留原号，按题名、作者、刊期和页码查原刊，不判假。

下面是虚构的离线测试题录，示例 DOI 不用于联网查询或正式引用。

~~~csv
编号,DOI,题名,作者,年份,期刊,卷,期,页码
文献1,10.98765/demo.ref,课堂观察记录示例,示例作者甲；示例作者乙,2025,示例刊物,1,2,10-13
~~~

输出分别记录候选、已比字段、缺项、字段差异、重复和未命中。返回 0 表示此次筛查没有待复核项，1 表示有待复核项，2 表示输入或执行错误。仅给 DOI 时即使取回题录，通常也返回 1。期刊要求另查当期投稿须知和指定参考文献规范。逐条回到原文核对实际被引主张、页码、二手转引及勘误撤稿情况。没有原文，明确标注未核。

[《软件学报》公开题录页示例](https://www.jos.org.cn/jos/article/abstract/7599) · [K-Dense 题录管理](https://github.com/K-Dense-AI/scientific-agent-skills/tree/cf1d86a151032053f89089b79f24642240b754cb/skills/citation-management) · [上游许可](K-Dense-LICENSE.md)。bibtex_cn.py 节选上游 _common.py 的解析与输出函数，核对逻辑单独实现。
