"""核对已去标识的单一版本评分点 CSV，只在本地计算。"""
import argparse
import csv
from decimal import Decimal, localcontext
import json
from pathlib import Path
import re
import sys
import unicodedata

FIELDS = ('卷号','评分点','满分','状态','初评分','独立参照分','汇总待核额度')


def score(x, record, name, maximum=None):
    if not x:
        return None
    if not re.fullmatch(r'[0-9]{1,18}(?:\.[0-9]{1,12})?',x):
        raise ValueError(f'记录 {record} 的{name}需要非负十进制数或留空')
    val = Decimal(x)
    if maximum is not None and val > maximum:
        raise ValueError(f'记录 {record} 的{name}超过满分')
    return val


def ratio(n,d):
    return {'分子':n,'分母':d,'比例':round(n/d,6) if d else None}


def run(file):
    ids, works, diff, review_diff = {}, set(), [], []
    n = done = valid = same = pending = unknown = refs = checked = 0
    expected_total = actual_total = Decimal(0)
    with Path(file).open('r',encoding='utf-8-sig',newline='') as f, localcontext() as ctx:
        ctx.prec = 70
        reader = csv.DictReader(f)
        head = reader.fieldnames or []
        if not set(FIELDS).issubset(head) or len(head) != len(set(head)):
            raise ValueError('请核对表头，不可重名。需要 '+','.join(FIELDS))
        for i,row in enumerate(reader,2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'记录 {i} 列数不符')
            uid, point, full, state, raw, ref, report = [
                unicodedata.normalize('NFKC',row[k].strip()) for k in FIELDS]
            if not uid or not point:
                raise ValueError(f'记录 {i} 缺少卷号或评分点')
            if (uid,point) in ids:
                raise ValueError(f'记录 {ids[(uid,point)]} 与 {i} 的卷号和评分点重复，先核对版本和评分轮次')
            ids[(uid,point)] = i
            works.add(uid)
            maximum = score(full,i,'满分')
            if maximum is None or maximum<=0:
                raise ValueError(f'记录 {i} 的满分必须大于零')
            given = score(raw,i,'初评分',maximum)
            baseline = score(ref,i,'独立参照分',maximum)
            amount = score(report,i,'汇总待核额度',maximum)
            n += 1
            refs += baseline is not None
            if state == '已判':
                if given is None:
                    raise ValueError(f'记录 {i} 已判但缺少初评分')
                done += 1
                if baseline is not None:
                    valid += 1
                    if given == baseline:
                        same += 1
                    else:
                        diff.append(i)
            elif state == '待复核':
                pending += 1
            elif state == '未判':
                if given is not None:
                    raise ValueError(f'记录 {i} 未判但填写了初评分，请核对状态和占位值')
                unknown += 1
            else:
                raise ValueError(f'记录 {i} 状态未知，请确认状态映射')
            if amount is not None:
                checked += 1
                expected = maximum if state == '待复核' else Decimal(0)
                expected_total += expected
                actual_total += amount
                if expected != amount:
                    review_diff.append(i)
    if not n:
        raise ValueError('未提供评分点行，不能判断覆盖情况')
    return {
        '去重卷数':len(works),'提交的评分点行数':n,'待复核行数':pending,'未判行数':unknown,
        '已判覆盖':ratio(done,n),'给出参照的行占比':ratio(refs,n),'已判且有参照的行占已判':ratio(valid,done),
        '已判且有参照的完全同分':ratio(same,valid),'不同分记录序号':diff,
        '待核额度对账':{'可核行数':checked,'缺失行数':n-checked,
                    '可核行应计':str(expected_total) if checked else None,
                    '可核行汇总':str(actual_total) if checked else None,
                    '差异记录序号':review_diff},
        '限制':'表头计为第一条。额度只按待复核计满分、其余为零的规则核对。额度差不等于考生分数损失。未验证抽样、参照独立性、缺行或实际公平性。'
    }


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('csv')
    try:
        print(json.dumps(run(a.parse_args().csv),ensure_ascii=False,indent=2))
    except (ValueError,csv.Error,OSError) as exc:
        sys.exit('终止评分点汇总。'+str(exc))
