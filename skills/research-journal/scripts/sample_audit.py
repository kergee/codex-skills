"""查期刊样本的重复和可见层级。离线只读，输出不含文章题名。"""
import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote

COLS = ('期刊', '栏目', '年份', '题名', 'DOI', '阅读层级')
LEVEL = ('题名', '摘要', '全文')


def norm(s):
    return unicodedata.normalize('NFKC', s.strip())


def doi(s):
    s = unquote(norm(s)).strip().casefold()
    return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi\s*:\s*)', '', s)


def key(s):
    return re.sub(r'\s+', '', norm(s)).casefold()


def audit(path):
    by_doi, by_title = defaultdict(list), defaultdict(list)
    results, groups, levels, warnings = [], defaultdict(Counter), Counter(), []
    with Path(path).open('r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        head = reader.fieldnames or []
        if not set(COLS) <= set(head) or len(head) != len(set(head)):
            raise ValueError('缺少必要列或表头重名。需要 ' + ','.join(COLS))
        for i, row in enumerate(reader, 2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'第 {i} 条记录列数不符')
            j, section, y, title, raw, level = [norm(row[c]) for c in COLS]
            if not j or not title or not section or not re.fullmatch('[0-9]{4}', y) or level not in LEVEL:
                raise ValueError(f'第 {i} 条记录请核期刊、栏目、四位年份、题名与阅读层级')
            d = doi(raw)
            if raw and not re.fullmatch(r'10\.[0-9]{4,9}/\S+', d):
                warnings.append(i)
                d = ''
            item = (i, j, section, y, key(title), d, level)
            results.append(item)
            by_title[key(title)].append(item)
            if d:
                by_doi[d].append(item)
            levels[level] += 1
    if not results:
        raise ValueError('没有样本记录')
    clashes, duplicates, pending = [], [], []
    for batch in by_doi.values():
        if len(batch) > 1:
            ids = [r[0] for r in batch]
            duplicates.append(ids)
            if len({r[1:5] for r in batch}) > 1:
                clashes.append(ids)
    for batch in by_title.values():
        if len(batch) > 1 and (any(not r[5] for r in batch) or len({r[5] for r in batch}) > 1):
            pending.append([r[0] for r in batch])
    seen = set()
    for i, j, s, y, title, d, level in results:
        if d:
            if d in seen:
                continue
            seen.add(d)
            items = by_doi[d]
            if len({r[1:5] for r in items}) > 1:
                continue
            level = max((r[6] for r in items), key=LEVEL.index)
        groups[(j, s)][level] += 1
    return {'原始记录数': len(results), '原始自报阅读层级': dict(levels),
            '同DOI记录组': duplicates, '同DOI元数据冲突_整组暂不归栏': clashes,
            '同题需人工判重_暂保留': pending, 'DOI形态异常_按缺失处理': warnings,
            '样本暂计': [{'期刊': k[0], '栏目': k[1], '计数': sum(v.values()),
                         '层级': dict(v)} for k,v in sorted(groups.items())],
            '说明': '只合并同 DOI 且元数据一致的记录，取已声明的最高阅读层级。记录序号含表头。未联网核真，样本构成不表示录用率。'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv')
    try:
        print(json.dumps(audit(p.parse_args().csv), ensure_ascii=False, indent=2))
    except (OSError,ValueError,csv.Error) as e:
        sys.exit('未完成样本核查。'+str(e))
