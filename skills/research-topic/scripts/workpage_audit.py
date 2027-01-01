"""检查《研究工作页》v1 备份的材料编号、层级和明显缺项，不回显记录内容。"""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

SHARED = 'project scene known question person searchlog gap metric'.split()
PAPER = 'pTarget pTitle pMain pResults pOutline pLimit pAbstract pKeywords rule aiLog reply next'.split()
GRANT = 'gCall gTitle gIntro gGap gWork gRisk gBase gPlan g_rule g_aiLog g_reply g_next'.split()
LEVELS = ('待查线索','仅题名或摘要','稿件记载','已核原件','示例或模拟','计划获取')
KINDS = ('项目材料','文献','已立项目','通知或规则','数据与程序','拟采材料')


def unique(pairs):
    data = {}
    for k,v in pairs:
        if k in data:
            raise ValueError('重复键')
        data[k]=v
    return data


def valid(ok):
    if not ok:
        raise ValueError('备份版本或字段需要核对')


def inspect(file):
    path=Path(file)
    valid(path.stat().st_size<=190000000)
    data=json.loads(path.read_text(encoding='utf-8-sig'),object_pairs_hook=unique)
    valid(isinstance(data,dict) and data.get('format')=='practice-journal-v1')
    m, demo, seq, rows, fields = [data[k] for k in ('mode','demo','seq','rows','fields')]
    valid(m in ('paper','grant') and type(demo) is int and -1<=demo<=2)
    valid(type(seq) is int and 1<=seq<=1000000 and isinstance(rows,list) and len(rows)<=300)
    valid(isinstance(fields,dict) and all(isinstance(fields.get(k),str) for k in SHARED+PAPER+GRANT))
    valid(type(data['step']) is int and 0<=data['step']<=3)
    for key,length in [('common',4),('paper',3),('grant',3)]:
        a=data['checks'][key]
        valid(isinstance(a,list) and len(a)==length and all(type(v) is bool for v in a))
    groups={lev:[] for lev in LEVELS}
    kinds=Counter()
    missing={}
    seen=set()
    issues=[]
    for r in rows:
        valid(isinstance(r,dict) and type(r['id']) is int and 1<=r['id']<seq and r['id'] not in seen)
        valid(r['kind'] in KINDS and r['level'] in LEVELS)
        seen.add(r['id'])
        tag='E'+str(r['id']).zfill(2)
        groups[r['level']].append(tag)
        kinds[r['kind']]+=1
        absent=[]
        for k in ('title','loc','fact','limit'):
            valid(isinstance(r[k],str))
            if not r[k].strip():
                absent.append(k)
        if absent:
            missing[tag]=absent
        if r['level']=='已核原件' and (r['kind']=='拟采材料' or any(k in absent for k in ('title','loc','fact'))):
            issues.append(tag)
    keys=SHARED+(PAPER if m=='paper' else GRANT)
    return {'路线':'论文' if m=='paper' else '课题', '全份按演练处理':demo>=0,
            '当前路线已填字段':[k for k in keys if fields[k].strip()],
            '材料总数':len(rows),'材料类别':dict(kinds),'自报层级与编号':{k:v for k,v in groups.items() if v},
            '材料空栏_按用途核对':missing,'已核标记存在疑点':issues,
            '限制':'备份可能含另一条路线，按授权分别处理。程序只看结构和自报状态，不打印内容，不核真，不推断计划已完成。演练中的已核标记同样只作演示。'}


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('backup')
    try:
        print(json.dumps(inspect(cli.parse_args().backup),ensure_ascii=False,indent=2))
    except (KeyError,TypeError,ValueError,RecursionError,OSError):
        sys.exit('未完成检查。请核对备份格式、版本、材料编号与字段，保留原件。')
