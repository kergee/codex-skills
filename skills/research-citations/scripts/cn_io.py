"""UTF-8 只读输入和结构化输出。脚本只输出核验所需的定位信息。"""
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata
from zipfile import ZipFile
from docx_parts import ERRORS, open_main, scan, stats


def clean(s):
    return unicodedata.normalize("NFKC", s).strip()


def compact(s):
    return re.sub(r"\s+", "", clean(s))


def read_rows(path, required, optional=()):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f, strict=True)
        headers = [clean(c) for c in next(rd, [])]
        missing = set(required) - set(headers)
        other = set(headers) - set(required) - set(optional)
        if missing or other or len(headers) != len(set(headers)) or not headers:
            raise ValueError("CSV 表头缺列、重名或有多余列。必需列为 " + ",".join(required))
        rows = []
        for index, values in enumerate(rd, 2):
            if not values:
                continue
            if len(values) != len(headers):
                raise ValueError(f"记录 {index} 列数与表头不同")
            rows.append(dict(zip(headers, (v.strip() for v in values))))
    if not rows:
        raise ValueError("没有记录")
    return rows


def paragraphs(path):
    path = Path(path)
    warnings = []
    if path.suffix.lower() == ".docx":
        if path.name.startswith("~$"):
            raise ValueError("这是 Office 临时文件，请选择实际稿件。")
        with ZipFile(path) as z:
            doc = open_main(z)
            lines, fields, _ = scan(doc)
            if any(stats(doc).values()):
                warnings.append("含未决修订，仅筛主文档可见候选文字，需核定稿。")
            if fields.get("域结构或解析待查段"):
                warnings.append("有待核文档域。")
            warnings.append("DOCX 段号含表格和空段，非页码。脚注、页眉页脚、图片等另核。")
    elif path.suffix.lower() in {".md", ".txt"}:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    else:
        raise ValueError("正文只支持 DOCX、UTF-8 Markdown 或 TXT")
    return list(enumerate(lines, 1)), warnings


def run(main):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        report = main()
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
        return 1 if report.get("待复核") else 0
    except ERRORS + (csv.Error, ArithmeticError) as e:
        print(f"未完成检查。{type(e).__name__} {e}", file=sys.stderr)
        return 2
