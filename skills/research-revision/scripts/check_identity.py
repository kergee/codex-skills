"""只读核对匿名与署名恢复清单。仅输出编号、问题与候选段号。"""
import argparse
import csv
from itertools import islice
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

sys.dont_write_bytecode = True
from cn_io import compact, paragraphs, read_rows
from docx_parts import ERRORS

HEAD = ('编号', '项目', '定位', '原稿段号', '匿名替代', '录用处理')


def locations(lines, text):
    # 只需区分零、一、多次，保留前八个位置。一个段内也可能重复。
    if not text:
        return []
    hits = (i for i, s in lines.items() for _ in range(s.count(text)))
    return list(islice(hits, 8))


def same_file(z, item, path):
    if item.file_size != path.stat().st_size:
        return False
    with z.open(item) as packed, path.open('rb') as disk:
        while data := packed.read(65536):
            if data != disk.read(len(data)):
                return False
        return not disk.read(1)


def check(args):
    rows = read_rows(args.manifest, HEAD, ('核查片段',))
    docs, issues, results = {}, [], []
    for label, path in [('原稿', args.source), ('匿名稿', args.blind), ('定稿', args.final)]:
        if path:
            lines, notes = paragraphs(path)
            docs[label] = {i: compact(s) for i, s in lines}
            if not any(docs[label].values()):
                raise ValueError('正文为空')
            issues.extend(label + ' ' + msg for msg in notes if msg.startswith(('含未决', '有待核')))
    seen = set()
    for r in rows:
        key, action = r['编号'], r['录用处理']
        if (not re.fullmatch(r'A[0-9]{2,5}', key) or key in seen
                or not r['项目'] or not r['定位']
                or action not in {'恢复', '继续隐去', '人工核对'}):
            raise ValueError('清单字段有误')
        seen.add(key)
        if action == '人工核对':
            issues.append(key + ' 需人工对照原件和交付件')
            continue
        index = int(r['原稿段号'])
        source = docs['原稿'].get(index, '')
        needle = compact(r.get('核查片段', '')) or source
        alias = compact(r['匿名替代'])
        if not needle or needle not in source or alias == needle:
            raise ValueError('原文或替代有误')
        record = {'编号': key}
        for label, lines in docs.items():
            original_hits = locations(lines, needle)
            alias_hits = locations(lines, alias)
            record[label] = {'原文段号': original_hits, '替代段号': alias_hits}
            hidden = label == '匿名稿' or (label == '定稿' and action == '继续隐去')
            def flag(message):
                issues.append(f'{key} {label} {message}')
            if hidden:
                if original_hits:
                    flag('原文仍可检出，核对是否应隐去')
                if alias and len(alias_hits) != 1:
                    flag('匿名替代缺失或不唯一')
            else:
                if len(original_hits) != 1:
                    flag('原文缺失或不唯一')
                if alias_hits:
                    flag('存在替代文字，核对残留或定位冲突')
        results.append(record)

    if args.package:
        manifest = Path(args.manifest)
        with ZipFile(args.package) as z:
            for i, item in enumerate(z.infolist(), 1):
                if item.is_dir():
                    continue
                name = item.filename.replace('\\', '/').split('/')[-1].casefold()
                if name == manifest.name.casefold() or same_file(z, item, manifest):
                    issues.append(f'ZIP 第{i}项疑含内部清单，移出并重打包')
                elif args.blind and same_file(z, item, Path(args.source)):
                    issues.append(f'ZIP 第{i}项与实名基线内容相同，核对可见范围')
                elif name.startswith(('~$', '.~')) or name.endswith(('.zip', '.7z', '.rar', '.bak', '.tmp')):
                    issues.append(f'ZIP 第{i}项含临时件、备份或嵌套包，需另核')
    return {'已读版本': list(docs), '登记数': len(rows), '正文定位': results,
            '检查ZIP': bool(args.package), '待复核': issues,
            '范围': '仅查登记的连续文字，段内忽略空白及全半角差异，各列前八处。未验证身份、顺序、上下文、隐藏部件或图片。ZIP 仅查清单、部分可疑条目及送审时逐字节相同的实名基线。'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('manifest')
    ap.add_argument('--source', required=True)
    ap.add_argument('--blind')
    ap.add_argument('--final')
    ap.add_argument('--package')
    args = ap.parse_args()
    if not (args.blind or args.final):
        ap.error('至少提供 --blind 或 --final')
    try:
        report = check(args)
    except ERRORS + (csv.Error, OverflowError, EOFError) as exc:
        print('检查未完成。请核对文件版本、类型、清单列、编号、段号、核查片段及处置。'
              + type(exc).__name__, file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False))
    return 1 if report['待复核'] else 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
