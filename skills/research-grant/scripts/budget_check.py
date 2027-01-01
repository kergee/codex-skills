"""课题预算明细的本地算术核对。不判断科目、限额或报销资格。"""
import argparse
import csv
import json
import sys
from decimal import Decimal, localcontext
from pathlib import Path
import re
import unicodedata

FIELDS=('条目ID','任务','科目','数量','单价','申报小计','单价依据')


def decimal(raw, where):
    s=unicodedata.normalize('NFKC',raw.strip())
    if not s:
        return None
    if not re.fullmatch(r'[0-9]{1,18}(?:\.[0-9]{1,12})?',s):
        raise ValueError(where+'须为同单位的非负十进制数或空白')
    return Decimal(s)


def show(value):
    return format(value,'f') if value is not None else None


def check(file,total=None):
    items={}
    missing=[]
    differences=[]
    with Path(file).open('r',encoding='utf-8-sig',newline='') as f, localcontext() as context:
        context.prec=80
        expected_total=decimal(total,'申报总额') if total is not None else None
        reader=csv.DictReader(f)
        head=reader.fieldnames or []
        if not set(FIELDS)<=set(head) or len(head)!=len(set(head)):
            raise ValueError('请核对表头，不可重名。需要 '+','.join(FIELDS))
        computed=[]
        declared=[]
        for i,row in enumerate(reader,2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'记录 {i} 的列数与表头不符')
            tag=unicodedata.normalize('NFKC',row['条目ID'].strip())
            if not tag:
                raise ValueError(f'记录 {i} 的条目ID为空')
            if tag in items:
                raise ValueError(f'记录 {items[tag]} 与 {i} 的条目ID重复，请先核对版本')
            items[tag]=i
            absent=[c for c in FIELDS[1:] if not row[c].strip()]
            if absent:
                missing.append({'记录':i,'待补':absent})
            n,price,sub=[decimal(row[k],f'记录 {i} 的{k}') for k in ('数量','单价','申报小计')]
            if sub is not None:
                declared.append(sub)
            if n is not None and price is not None:
                amount=n*price
                computed.append(amount)
                if sub is not None and amount!=sub:
                    differences.append({'记录':i,'复算':show(amount),'申报':show(sub),'申报减复算':show(sub-amount)})
        if not items:
            raise ValueError('明细为空')
        c=sum(computed,Decimal(0)) if len(computed)==len(items) else None
        d=sum(declared,Decimal(0)) if len(declared)==len(items) else None
        return {
            '总行数':len(items),'可复算行数':len(computed),'缺项':missing,'小计差异':differences,
            '全表复算合计':show(c),'全表申报小计之和':show(d),'申报总额':show(expected_total),
            '申报总额减复算合计':show(expected_total-c) if c is not None and expected_total is not None else None,
            '申报总额减小计之和':show(expected_total-d) if d is not None and expected_total is not None else None,
            '说明':'记录号含表头。null 表示不可计算或未提供。逐行差异可能相抵。未检查计价单位、舍入规定、限额或单价依据真伪。'
        }


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv')
    p.add_argument('--total')
    args=p.parse_args()
    try:
        print(json.dumps(check(args.csv,args.total),ensure_ascii=False,indent=2))
    except (OSError,ValueError,csv.Error) as e:
        sys.exit('终止预算核对。'+str(e))
