"""只读清点 DOCX 主文档中的动态引文域与顺序编码线索。"""
import argparse
from collections import Counter
import json
import re
import sys
import unicodedata
from zipfile import ZipFile
sys.dont_write_bytecode = True
from docx_parts import W, ERRORS, open_main, scan, stats

DASH = r'[-‐‑–—~至−]'
N = r'[1-9][0-9]{0,2}'
BLOCK = re.compile(r'[\[【]\s*('+N+r'(?:\s*(?:[,、;]|'+DASH+r')\s*'+N+r')*)\s*[\]】]')
ENTRY = re.compile(r'^\s*[\[【]\s*('+N+r')\s*[\]】]')
HEAD = re.compile(r'(?:参考文献(?:与注释)?|references?|bibliography):?',re.I)
STOP = re.compile(r'^(?:致谢|附录|作者简介|基金项目|作者信息|补充材料|收稿日期|acknowledg(?:e)?ments?|appendix|supplementarymaterial)',re.I)


def numbered(texts, dynamic, numbered_lists):
    norm = [unicodedata.normalize('NFKC',line) for line in texts]
    compact = [re.sub(r'\s+','',line) for line in norm]
    heads = [i for i, line in enumerate(compact) if HEAD.fullmatch(line)]
    end = len(norm)
    if heads:
        end = next((n for n in range(heads[0]+1,len(norm)) if STOP.match(compact[n])),len(norm))
    refs, used, suspect = [], {}, set()
    for i,line in enumerate(norm,1):
        if heads and i-1 >= heads[0]:
            if i-1 < end and (m:=ENTRY.match(line)):
                refs.append(int(m.group(1)))
            continue
        for m in BLOCK.finditer(line):
            for part in re.split(r'[,、;]',m.group(1)):
                nums = list(map(int,re.split(DASH,part)))
                if len(nums)>2 or nums[-1] < nums[0] or nums[-1]-nums[0]>100:
                    suspect.add(i)
                    continue
                for num in range(nums[0],nums[-1]+1):
                    used.setdefault(num,[]).append(i)
    report = {'参考文献标题候选段':[n+1 for n in heads],'正文方括号候选号_按首次出现':list(used),
              '文末显式编号_按出现':[n for n in refs],'范围可疑段':sorted(suspect)}
    why = []
    if dynamic: why.append('动态域或异常域')
    if len(heads)!=1: why.append('文献表边界不明确')
    if not refs: why.append('缺少可见的逐条编号')
    if not used: why.append('未识别正文方括号引文')
    if numbered_lists: why.append('文献表可能使用自动编号')
    if suspect: why.append('有待查范围')
    if not why:
        missing = sorted(set(used)-set(refs))
        report['手工编号初筛'] = {
            '正文有号文末未见_号与段':{n:sorted(set(used[n])) for n in missing},
            '文末有号正文未见':sorted(set(refs)-set(used)),
            '文末重号':sorted(n for n,c in Counter(refs).items() if c>1),
            '正文首次出现顺序从1起连续':list(used)==list(range(1,len(used)+1)),
            '文末编号从1起连续':refs==list(range(1,len(refs)+1))}
    else:
        report['跳过编号差集的原因'] = why
    return report


def audit(file):
    with ZipFile(file) as z:
        doc = open_main(z)
        txt, fields, _ = scan(doc)
        counts = stats(doc)
        extra = [name for name in ('footnotes','endnotes','comments') if 'word/'+name+'.xml' in z.namelist()]
        # Auto-numbered lists after a bibliography heading may supply numbers absent in XML text.
        paragraphs = list(doc.iter(W+'p'))
        start = next((i for i,s in enumerate(txt) if HEAD.fullmatch(
            re.sub(r'\s+','',unicodedata.normalize('NFKC',s)))),len(paragraphs))
        auto = any(p.find('./'+W+'pPr/'+W+'numPr') is not None for p in paragraphs[start+1:])
        dynamic = any(fields[k] for k in ('Zotero引文域','文献表域','其他引文或文献表域','域结构或解析待查段'))
        return {'段落数':len(txt),'引文域':fields,'主文档修订标记':counts,
                '文本框数量':len(list(doc.iter(W+'txbxContent'))),'另存部件未核':extra,
                '编号线索':numbered(txt,dynamic,auto),
                '范围':'主文档 XML 顺序含空段和表格，略去删除与移出，未计算域或渲染版面。手工差集仅供定位，不含上标纯数字、四位年份及著者年份制。数组、图号、样式和文本框可能误判。题录、条目身份、页码和原文支持需另核。'}


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('docx')
    try:
        print(json.dumps(audit(cli.parse_args().docx),ensure_ascii=False,indent=2))
    except ERRORS as e:
        sys.exit('无法可靠清点。请确认是可读的未加密 DOCX 并另行检查。'+type(e).__name__)
