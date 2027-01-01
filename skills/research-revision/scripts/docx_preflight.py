"""只读扫描 DOCX 修订与匿名线索。可比较两稿，不输出姓名、批注、正文或具体数值。"""
import argparse
from collections import Counter
import json
import re
import sys
import unicodedata
from zipfile import ZipFile
sys.dont_write_bytecode = True
from docx_parts import W, ERRORS, flag, open_main, read_xml, scan, stats

NUM = re.compile(r'[-+−]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[Ee][+-]?\d+)?(?:\s*%)?')


def summary(file):
    with ZipFile(file) as z:
        names = set(z.namelist())
        doc = open_main(z)
        texts, fields, groups = scan(doc)
        current_numbers = [tuple(NUM.findall(unicodedata.normalize('NFKC',line))) for line in texts]
        tracked = None
        if 'word/settings.xml' in names:
            settings = read_xml(z,'word/settings.xml')
            tracked = flag(settings.find(W+'trackRevisions'))
        properties = []
        for filename in ('docProps/core.xml','docProps/app.xml','docProps/custom.xml'):
            if filename not in names:
                continue
            root = read_xml(z,filename)
            for item in root:
                key = item.tag.rsplit('}',1)[-1]
                if key in ('creator','lastModifiedBy','Company','Manager','Template','title','subject','description','keywords') and (item.text or '').strip():
                    properties.append(key)
            if filename.endswith('custom.xml') and len(root):
                properties.append('自定义属性')
        def num_files(pattern):
            return sum(bool(re.fullmatch(pattern,name)) for name in names)
        comments = 0
        if 'word/comments.xml' in names:
            comments = sum(1 for _ in read_xml(z,'word/comments.xml').iter(W+'comment'))
        external = 0
        if 'word/_rels/document.xml.rels' in names:
            rels = read_xml(z,'word/_rels/document.xml.rels')
            external = sum(el.get('TargetMode') == 'External' for el in rels)
        result = {
            '主文档段落':len(texts), '跟踪修订开关':tracked, '主文档修订标记':stats(doc),
            '批注条目':comments, '主文档批注引用':len(list(doc.iter(W+'commentReference'))),
            '非空属性字段':properties,
            '主文档带作者属性的元素数':sum(W+'author' in n.attrib for n in doc.iter()),
            '主文档显式隐藏标记':sum(flag(n) for n in doc.iter() if n.tag in {W+'vanish',W+'webHidden'}),
            '另查部件数量':{'页眉页脚':num_files(r'word/(?:header|footer)\d*\.xml'),
                           '脚注尾注':num_files(r'word/(?:footnotes|endnotes)\.xml'),
                           '批注相关':num_files(r'word/(?:comments\w*|people)\.xml'),
                           '媒体':num_files(r'word/media/.+'),'嵌入对象':num_files(r'word/embeddings/.+'),
                           '宏':num_files(r'word/vbaProject\.bin'),'主文档外部关系':external,
                           '文本框':len(list(doc.iter(W+'txbxContent')))},
            '引文域':fields,'正文数字出现次数':sum(map(len,current_numbers))}
        return result, current_numbers, groups


def compare(a,b):
    old, x, oldg = a
    new, y, newg = b
    left = Counter(v for row in x for v in row)
    right = Counter(v for row in y for v in row)
    diff = {'数字增加次数':sum((right-left).values()),'数字减少次数':sum((left-right).values()),
            '数字出现顺序变化':[v for r in x for v in r]!=[v for r in y for v in r],
            '两稿段数相同':len(x)==len(y)}
    if len(x)==len(y):
        diff['同序段数字不同_需核对锚点'] = [i for i,(u,v) in enumerate(zip(x,y),1) if u!=v]
    if not any(data['引文域']['Zotero引文域'] for data in (old,new)):
        diff['引文目标核对'] = '未检测到可比的 Zotero 引文域'
    elif any(data['引文域']['域结构或解析待查段'] for data in (old,new)):
        diff['引文目标核对'] = '存在未完整解析的域，不作一致性判断'
    else:
        l = Counter(key for group in oldg for key in group)
        r = Counter(key for group in newg for key in group)
        diff['已解析条目标识增加次数'] = sum((r-l).values())
        diff['已解析条目标识减少次数'] = sum((l-r).values())
        diff['引文目标或分组顺序变化'] = oldg!=newg
        diff['引文目标核对'] = '按首个 URI 或域内 ID 比对，需复查版本、具体位置、页码和文末显示'
    return diff


def preflight(old,new=None):
    before = summary(old)
    result = {'原稿':before[0]}
    if new:
        after = summary(new)
        result.update({'对照稿':after[0],'对照稿相对原稿':compare(before,after)})
    result['范围'] = ('只扫描所列 DOCX 结构。开关与实际修订分别统计，null 表示未见设置部件。'
                     '数字取主文档文本，略过删除与移出，包含引文序号、年月和显式隐藏内容，未计算域、公式或图片。'
                     'XML 段号含空段及表格。顺序变化可能来自移段。同数值也可能换了对象。'
                     '不能证明匿名、逐条回应完成、排版正确或 WPS 重开正常。')
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('docx')
    cli.add_argument('--compare',metavar='NEW_DOCX')
    args=cli.parse_args()
    try:
        print(json.dumps(preflight(args.docx,args.compare),ensure_ascii=False,indent=2))
    except ERRORS as exc:
        sys.exit('无法可靠核验。请确认是可读的未加密 DOCX 并另行检查。'+type(exc).__name__)
