"""核对中文稿件中的重复指标、百分数及待查用语。仅处理显式给出的口径。"""
import argparse
from collections import defaultdict
from decimal import Decimal, localcontext
from itertools import combinations
from pathlib import Path
import re
from cn_io import clean, compact, read_rows, paragraphs, run

BASE = "编号 指标 位置 分析集 数值 单位".split()
MORE = "分子 分母 样本量 证据号 分子含义".split()
PCT = {"%", "percent", "百分比", "百分率", "百分数"}
DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)")
PATTERN = re.compile(r"(?<![\d./])(\d{1,12})\s*/\s*(\d{1,12})(?![\d/])\s*(?:[（(,，=]|为|即|约为|≈|占)\s*([\d]+(?:\.\d+)?)\s*%")
REVERSED = re.compile(r"(?<![\d.])(\d{1,12}(?:\.\d{1,12})?)\s*%\s*\(\s*(\d{1,12})\s*/\s*(\d{1,12})\s*\)")
TRIGGERS = {
    "因果或效果用语": r"导致|促使|使得|归因于|提升了|提高了|降低了|改善了|缩短了|带来|显著(?:提高|减少|改善|提升)|\b(?:causes?|reduces?|improves?|leads? to)\b",
    "口径可能混用": r"(?:准确率|正确率|一致率).{0,30}(?:已判|完成判分|覆盖率)|(?:已判|完成判分|覆盖率).{0,30}(?:准确率|正确率|一致率)",
}


def number(raw):
    s = clean(raw).replace("−", "-")
    if not DECIMAL.fullmatch(s) or len(s) > 25:
        raise ValueError("数值须为不含分组符的有限十进制数")
    return Decimal(s)


def tolerance(value):
    return Decimal(5).scaleb(value.as_tuple().exponent - 1)


def check_share(num, den, value):
    if den <= 0:
        return "分母非正"
    if num < 0 or num > den or not 0 <= value <= 100:
        return "占比超出范围"
    with localcontext() as ctx:
        ctx.prec = 60
        if abs(num * 100 / den - value) > tolerance(value):
            return "百分数与分子分母不符"


def audit(rows):
    keys, issues, groups = set(), [], defaultdict(list)
    for i, row in enumerate(rows, 2):
        key = compact(row["编号"])
        if not key or key in keys:
            raise ValueError(f"记录 {i} 编号为空或重复")
        keys.add(key)
        def flag(msg):
            issues.append({"编号": key, "问题": msg})
        if not all(row[k] for k in BASE[1:]):
            flag("关键字段缺失，未作比较")
            continue
        try:
            unit = compact(row["单位"]).lower()
            val = clean(row["数值"])
            if unit in PCT:
                unit = "%"
                val = val.removesuffix("%")
            v = number(val)
            nums = [number(row[k]) if row.get(k) else None for k in MORE[:3]]
        except ValueError as e:
            flag(str(e))
            continue
        num, den, size = nums
        if size is not None and (size <= 0 or size != int(size)):
            flag("样本量应为正整数")
        if not row.get("证据号"):
            flag("未登记证据号，来源待查")
        if (num is None) != (den is None):
            flag("分子分母须成对")
        elif num is not None:
            if unit == "%":
                problem = check_share(num, den, v)
                if problem:
                    flag(problem)
            elif den <= 0:
                flag("分母非正")
            else:
                flag("非占比单位，未做百分数复算")
        elif unit == "%":
            flag("缺分子与分母，无法复算占比")
        label = compact(row["指标"])
        meaning = compact(row.get("分子含义", ""))
        if re.search("准确率|正确率|一致率|同分率", label):
            if not meaning:
                flag("需核分子含义及参照独立性")
            elif re.search(r"已判|判分完成|完成评分|覆盖", meaning) and not re.search("同分|一致|符合|正确|匹配", meaning):
                flag("分子疑似已判数，不能据此推断正确或一致")
        groups[(label, compact(row["分析集"]))].append((key, unit, v, num, den, size, meaning))

    for entries in groups.values():
        for a,b in combinations(entries,2):
            diff = []
            if a[1] != b[1]:
                diff.append("单位")
            elif a[2] != b[2]:
                rounded = (a[2].as_tuple().exponent != b[2].as_tuple().exponent and
                           abs(a[2]-b[2]) <= max(tolerance(a[2]), tolerance(b[2])))
                diff.append("显示精度待核" if rounded else "数值")
            for j, field in enumerate(["分子","分母","样本量","分子含义"],3):
                if a[j] != b[j]:
                    diff.append(field)
            if diff:
                issues.append({"编号":[a[0],b[0]],"问题":"同指标同分析集需核对","差异":diff})
    return {"记录数":len(rows),"待复核":issues,
            "范围":"按指标和分析集分组。百分数以显示精度的半个末位作容差。仅核已登记项目，证据内容、显著性和因果关系另核。"}


def screen(path):
    lines, warnings = paragraphs(path)
    hits, flags = [], []
    for n,raw in lines:
        text = clean(raw)
        if re.search(r"\d", text):
            hits.append(n)
        for name,pattern in TRIGGERS.items():
            if re.search(pattern,text,re.I):
                flags.append({"段或行":n,"问题":name})
        ratios=[m.groups() for m in PATTERN.finditer(text)]
        ratios.extend((m[2],m[3],m[1]) for m in REVERSED.finditer(text))
        for part in ratios:
            why = check_share(*(number(v) for v in part))
            if why:
                flags.append({"段或行":n,"问题":why})
    return {"含数字段或行":hits,"待复核":flags,"文档提示":warnings,
            "范围":"只定位数字与用语线索，复算只识别 2/3（66.7%）或 66.7%（2/3）等紧邻写法。跨段、跨单元格和省略分母的数字另建 CSV。命中不直接判错。"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path,help="CSV 或 DOCX/MD/TXT")
    path=p.parse_args().file
    if path.suffix.lower()==".csv":
        rows=read_rows(path, BASE, MORE)
        if len(rows)>1000:
            raise ValueError("同一批最多 1000 行，请按指标分批")
        return audit(rows)
    return screen(path)


if __name__=="__main__":
    raise SystemExit(run(main))
