"""DOCX 主文档只读扫描。主文档之外的部分需另行检查。"""
from collections import Counter
import json
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
STRICT = '{http://purl.oclc.org/ooxml/wordprocessingml/main}'
ERRORS = (OSError, ValueError, KeyError, RuntimeError, BadZipFile, ET.ParseError,
          LookupError, RecursionError, NotImplementedError)


def read_xml(z, name):
    info = z.getinfo(name)
    if info.file_size > 60*1024*1024:
        raise ValueError('XML 部件过大，请分件检查')
    data = z.read(info)
    if re.search(br'<!(?:DOCTYPE|ENTITY)\b', data.replace(b'\x00',b''), re.I):
        raise ValueError('拒绝读取含外部定义的 XML')
    root = ET.fromstring(data)
    if root.tag.startswith(STRICT):
        for node in root.iter():
            node.tag = node.tag.replace(STRICT, W, 1)
            node.attrib = {k.replace(STRICT,W,1):v for k,v in node.attrib.items()}
    return root


def open_main(z):
    names = z.namelist()
    if len(names) > 15000 or len(names) != len(set(names)):
        raise ValueError('文件包异常，需另行确认')
    root = read_xml(z,'word/document.xml')
    if root.tag != W+'document' or root.find(W+'body') is None:
        raise ValueError('未找到可解析的 DOCX 正文')
    return root


def wt(n):
    return n.tag[len(W):] if n.tag.startswith(W) else ''


def flag(node):
    return node is not None and node.get(W+'val','1').lower() not in {'0','false','off','no'}


def stats(root):
    counts = Counter(wt(node) for node in root.iter())
    return {
        '插入':counts['ins'], '删除':counts['del'], '移入':counts['moveTo'], '移出':counts['moveFrom'],
        '属性及表格修订':sum(v for k,v in counts.items() if k.endswith('PrChange')
                          or k in {'sectPrChange','tblGridChange','numberingChange','cellIns','cellDel','cellMerge'}),
    }


def source(item):
    if not isinstance(item, dict):
        return None
    uris = item.get('uris')
    if isinstance(uris, list) and uris and isinstance(uris[0],str) and uris[0].strip():
        return 'URI:'+uris[0].strip()
    if isinstance(item.get('uri'),str) and item['uri'].strip():
        return 'URI:'+item['uri'].strip()
    if isinstance(item.get('id'),(int,str)) and str(item['id']).strip():
        return 'ID:'+str(item['id'])
    return None


def scan(root):
    texts, markers, stack = [], [], []
    counts, cites, groups = Counter(), [], []
    warnings = set()
    number = 0
    def finish(code, paragraph):
        code = code.strip()
        if re.search(r'\bZOTERO_BIBL\b|\bCSL_BIBLIOGRAPHY\b',code,re.I):
            counts['文献表域'] += 1
        elif re.search(r'\bZOTERO_ITEM\b',code,re.I):
            counts['Zotero引文域'] += 1
            markers.append(paragraph)
            try:
                items = json.JSONDecoder().raw_decode(code[code.index('{'):])[0]['citationItems']
                if not isinstance(items,list) or not items:
                    raise ValueError
                group = [source(it) for it in items]
                if not all(group):
                    raise ValueError
                if any(k.startswith('ID:') for k in group):
                    counts['仅有本地域ID的条目出现次数'] += sum(k.startswith('ID:') for k in group)
                groups.append(tuple(group))
                cites.extend(group)
            except (ValueError, IndexError, TypeError, KeyError, RecursionError):
                counts['条目未完整解析的引文域'] += 1
                warnings.add(paragraph)
        elif re.search(r'\b(?:CITATION|CSL_CITATION|BIBLIOGRAPHY)\b',code,re.I):
            counts['其他引文或文献表域'] += 1
    def visit(node, idx=0):
        nonlocal number
        tag = wt(node)
        if tag in {'del','moveFrom'}:
            return
        if tag == 'p':
            number += 1
            idx = number
            texts.append([])
        if tag == 'fldSimple':
            finish(node.get(W+'instr',''),idx)
        elif tag == 'fldChar':
            kind = node.get(W+'fldCharType')
            if kind=='begin':
                stack.append([idx,[],False])
            elif kind=='separate' and stack:
                stack[-1][2] = True
            elif kind=='end' and stack:
                start, code, separated = stack.pop()
                finish(''.join(code),start)
            else:
                warnings.add(idx)
        elif tag == 'instrText':
            if stack and not stack[-1][2]:
                stack[-1][1].append(node.text or '')
            else:
                warnings.add(idx)
        elif tag in {'t','tab','br','cr'} and idx and all(f[2] for f in stack):
            texts[idx-1].append((node.text or '') if tag=='t' else ' ')
        for child in node:
            visit(child,idx)
    visit(root)
    warnings.update(i for i,_,_ in stack)
    data = {k: counts[k] for k in ('Zotero引文域','文献表域','其他引文或文献表域',
                                '条目未完整解析的引文域','仅有本地域ID的条目出现次数')}
    data.update({'已解析条目出现次数':len(cites), '按首个URI或域ID暂去重':len(set(cites)),
                 '引文域所在段':markers, '域结构或解析待查段':sorted(warnings)})
    return [''.join(t) for t in texts], data, groups
