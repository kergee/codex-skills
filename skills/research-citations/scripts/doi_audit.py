"""批量核公开 DOI、中文题录、BibTeX 和期刊原页。默认离线，绝不上传稿件。"""
import argparse
from collections import defaultdict
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
from urllib import request, error, parse
from bibtex_cn import parse_bibtex, render_entry
from cn_io import clean, read_rows, paragraphs, run

COLS = ["DOI","题名","作者","年份","期刊","卷","期","页码"]
BIB = dict(zip(COLS, "doi title author year journal volume number pages".split()))
PAT = r"10\.\d{4,9}/[-A-Za-z0-9_.;()/:+]+"
LIMIT = 4_000_000


def doi(s):
    v = clean(s)
    if re.match(r"(?i)^https?://(?:dx\.)?doi\.org/",v):
        v = parse.unquote(parse.urlsplit(v).path[1:])
    v = re.sub(r"^doi\s*:\s*","",v,flags=re.I).rstrip(".,。")
    while v.endswith(")") and v.count(")")>v.count("("):
        v=v[:-1]
    return v.lower() if len(v)<=255 and re.fullmatch(PAT,v,re.ASCII) else ""


def norm(s):
    # Preserve signs, decimal points and case-independent letters. Flag translations for review.
    return re.sub(r"""[\s{}，,。:：、"“”'‘’《》]""","",clean(unescape(s)).casefold().replace("–","-").replace("—","-").replace("--","-"))


def authors(s):
    return [norm(x) for x in re.split(r"(?i)\s+and\s+|[;；、]|(?<=[一-鿿])[,，]\s*",s) if x.strip()]


def mismatch(field, a, b):
    if field=="作者":
        return authors(a)!=authors(b)
    if field=="页码":
        return clean(a).replace('–','-').replace('—','-').replace('--','-').replace(' ','') != clean(b).replace('–','-').replace('—','-').replace('--','-').replace(' ','')
    return norm(a)!=norm(b)


def html_meta(text):
    groups=defaultdict(list)
    class Reader(HTMLParser):
        def handle_starttag(self,tag,attrs):
            if tag=="meta":
                vals=dict(attrs)
                k=(vals.get("name") or "").lower()
                v=(vals.get("content") or "").strip()
                if v:
                    groups[k].append(v)
    Reader().feed(text)
    def get(*names):
        return next((groups[k][0] for k in names if groups[k]),"")
    codes={doi(s) for s in groups["citation_doi"]+groups["dc.identifier"] if doi(s)}
    if len(codes)!=1:
        raise ValueError("期刊页没有唯一 DOI")
    first,last=get("citation_firstpage"),get("citation_lastpage")
    names=groups["citation_author"] or groups["citation_authors"] or groups["dc.creator"]
    date=get("citation_publication_date","citation_date","dc.date")
    return dict(zip(COLS,[codes.pop(),get("citation_title","dc.title")," and ".join(names),
                          date[:4],get("citation_journal_title"),get("citation_volume"),
                          get("citation_issue"),first+("-"+last if first and last and first!=last else "")]))


def csl_row(item):
    if not isinstance(item, dict):
        raise ValueError("CSL JSON 条目格式错误")
    def text(key):
        v=item.get(key)
        if isinstance(v,list):
            v=v[0] if v else ""
        return str(v or "")
    names=[]
    for who in item.get("author") or []:
        parts=[str(who.get(k) or "") for k in ("family","given")]
        names.append(who.get("literal") or ", ".join(x for x in parts if x))
    dates=(item.get("issued") or {}).get("date-parts") or []
    year=str(dates[0][0]) if dates and dates[0] else ""
    return dict(zip(COLS,[text("DOI"),text("title")," and ".join(names),year,
                          text("container-title"),text("volume"),text("issue"),text("page")]))


def records(p):
    ext=p.suffix.lower()
    if ext==".csv":
        return read_rows(p,["DOI"],COLS[1:]+["编号"])
    if p.stat().st_size>32*1024*1024:
        raise ValueError("请把题录分成不超过 32 MiB 的小批次")
    s=p.read_text(encoding="utf-8-sig")
    if ext==".json":
        items=json.loads(s)
        if not isinstance(items,list) or not items:
            raise ValueError("需非空的 Zotero CSL JSON 数组")
        try:
            return [csl_row(item) for item in items]
        except (IndexError,AttributeError,TypeError,KeyError) as exc:
            raise ValueError("请核对 CSL JSON 的作者和日期字段") from exc
    if ext in (".html",".htm"):
        return [html_meta(s)]
    if ext==".txt":
        return [{"DOI":x.strip()} for x in s.splitlines() if x.strip()]
    if ext!=".bib":
        raise ValueError("需 CSV、每行一个 DOI 的 TXT、BibTeX、CSL JSON 或期刊原页 HTML")
    items=parse_bibtex(s)
    if not items or len(items)!=len(re.findall(r"(?im)@(?!comment\b|string\b|preamble\b)[a-z]+\s*[{(]",s)):
        raise ValueError("BibTeX 条数异常或有未闭合记录，请先核对")
    return [{"编号":x["key"],**{cn:x["fields"].get(en,"") for cn,en in BIB.items()}} for x in items]


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def fetch(url):
    # URLs are built exclusively from validated identifiers and fixed HTTPS endpoints.
    op=request.build_opener(NoRedirect)
    req=request.Request(url,headers={"User-Agent":"BibliographyCheck/1.0",
                         "Accept":"application/json" if "://api." in url else "text/html"})
    with op.open(req,timeout=12) as r:
        raw=r.read(LIMIT+1)
        if len(raw)>LIMIT:
            raise ValueError("响应过大")
        return raw.decode(r.headers.get_content_charset() or "utf-8",errors="replace")


def registry(data,site):
    if site=="Crossref":
        m=data["message"]
        names=[", ".join(filter(None,(x.get("family"),x.get("given")))) or x.get("name","") for x in m.get("author",[])]
        date=next((m[k]["date-parts"][0][0] for k in ("published-print","published","issued","published-online")
                   if m.get(k,{}).get("date-parts") and m[k]["date-parts"][0]),"")
        vals=[m["DOI"],m["title"][0]," and ".join(names),date,(m.get("container-title") or [""])[0],
              m.get("volume",""),m.get("issue",""),m.get("page") or m.get("article-number","")]
    else:
        m=data["data"]["attributes"]
        names=[x.get("name","") for x in m.get("creators",[])]
        vals=[m["doi"],m["titles"][0]["title"]," and ".join(names),m.get("publicationYear","")]
    return {k:str(v or "") for k,v in zip(COLS,vals)}


def lookup(code):
    escaped=parse.quote(code,safe="")
    # A journal-specific URL is a candidate only. Always match the DOI in its metadata.
    jos=re.fullmatch(r"10\.13328/j\.cnki\.jos\.(\d{6})",code)
    if jos:
        sources=[("软件学报","https://www.jos.org.cn/jos/article/abstract/"+str(int(jos[1])))]
    elif re.fullmatch(r"10\.16382/j\.cnki\.1000-5560\.\d{4}\.\d{2}\.\d{3}",code):
        sources=[("华东师大教育科学版","https://xbjk.ecnu.edu.cn/CN/"+code)]
    else:
        sources=[("Crossref","https://api.crossref.org/works/"+escaped),
                 ("DataCite","https://api.datacite.org/dois/"+escaped)]
        if code.startswith("10.48550/"):
            sources.reverse()
    tried=[]
    for site,url in sources:
        try:
            raw=fetch(url)
            rec=registry(json.loads(raw),site) if site in ("Crossref","DataCite") else html_meta(raw)
            if doi(rec["DOI"])!=code or not rec.get("题名"):
                raise ValueError("标识不符或无题名")
            return rec,url
        except error.HTTPError as ex:
            tried.append(f"{site} HTTP {ex.code}")
            if ex.code in (403,412,429):
                break
        except (OSError,ValueError,KeyError,AttributeError,TypeError,IndexError,LookupError) as ex:
            tried.append(f"{site} 未能提取 {type(ex).__name__}")
    return None," / ".join(tried)


def to_bib(row,i):
    fields={k:row.get(k,"") for k in COLS}
    fields["作者"]=" and ".join(re.split(r"[、;；]|(?<=[一-鿿])[,，]\s*",fields["作者"]))
    def escaped(s):
        return "".join("\\"+c if c in "#%&_{}$" else " " if c in "\r\n" else c for c in s.replace("\\",""))
    typ="article" if fields["期刊"] else "misc"
    return render_entry(typ,f"Ref{i:03d}",{en:escaped(fields[k]) for k,en in BIB.items()})

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path,help="CSV / BibTeX / CSL JSON / TXT 或仅离线定位的 DOCX")
    p.add_argument("--source",type=Path,action="append",default=[],help="独立的期刊 HTML 或已核题录 CSV，可重复")
    p.add_argument("--online",action="store_true",help="按公开 DOI 向固定站点请求题录")
    p.add_argument("--bib-out",type=Path,help="仅导出候选题录，新建文件，绝不覆盖")
    a=p.parse_args()
    if a.file.suffix.lower()==".docx":
        if a.online or a.source or a.bib_out:
            p.error("DOCX 只做本地定位，请另选允许公开的 DOI 清单")
        lines,warnings=paragraphs(a.file)
        hits=defaultdict(list)
        for i,line in lines:
            for text in re.findall(PAT,clean(line),re.ASCII):
                if doi(text):
                    hits[doi(text)].append(i)
        return {"候选DOI及段号":dict(hits),"文档提示":warnings,"范围":"仅可见字符串，正文与文末同号不一定重复。未核题录。"}
    rows=records(a.file)
    if not rows:
        raise ValueError("空输入")
    local=defaultdict(list)
    skipped=[]
    for j,path in enumerate(a.source,1):
        if path.resolve()==a.file.resolve():
            raise ValueError("不能以输入本身为对照来源")
        for seq,x in enumerate(records(path),1):
            code=doi(x["DOI"])
            if not code or not x.get("题名"):
                skipped.append([j,seq])
                continue
            local[code].append((x,f"本地来源{j}"))
    seen=defaultdict(list)
    titles=defaultdict(list)
    cache,report,bib={},[],[]
    needs=[]
    for i,r in enumerate(rows,1):
        code=doi(r["DOI"])
        if code:seen[code].append(i)
        if norm(r.get("题名","")):
            titles[norm(r["题名"])].append(i)
        info={"序号":i,"编号":r.get("编号",""),"DOI":code}
        report.append(info)
        if not code:
            info["状态"]="无 DOI，按题名作者查原刊" if not r["DOI"] else "格式待核，未联网"
        elif len(local[code])>1:
            info["状态"]="本地来源多条，需择定版本"
        else:
            if code not in cache:
                if local[code]:
                    cache[code]=local[code][0]
                elif a.online:
                    if cache:time.sleep(0.4)
                    cache[code]=lookup(code)
                else:cache[code]=(None,"离线，未提供对应来源")
            ref,origin=cache[code]
            info["来源"]=origin
            if ref is None:
                info["状态"]="待查期刊原页或题录导出，不能判无效"
            else:
                info["候选题录"]=ref
                both=[k for k in COLS[1:] if r.get(k) and ref.get(k)]
                info["冲突或写法差异"]=[k for k in both if mismatch(k,r[k],ref[k])]
                info["已比对"]=both
                info["缺项"]=[k for k in COLS[1:] if k not in both and
                           (k in ("题名","作者","年份") or ref.get(k) or r.get(k))]
                if info["冲突或写法差异"]:
                    info["状态"]="字段差异"
                elif info["缺项"] or not both:
                    info["状态"]="已取候选，核对不全"
                else:
                    info["状态"]="所列字段相符"
                if a.bib_out and len(seen[code])==1:
                    bib.append(to_bib(ref,i))
        if info["状态"]!="所列字段相符":needs.append(i)
    groups=[[v for v in index.values() if len(v)>1] for index in (seen,titles)]
    for group in groups:
        for rr in group:needs.extend(rr)
    if a.bib_out and bib:
        if a.bib_out.suffix.lower()!=".bib":
            p.error("输出必须用新 .bib 文件")
        with a.bib_out.open("x",encoding="utf8") as f:
            f.write("\n\n".join(bib)+"\n")
    return {"条数":len(rows),"跳过的对照来源及序号":skipped,"结果":report,"重复DOI序号":groups[0],"同题待判序号":groups[1],
            "导出候选数":len(bib),"待复核":sorted(set(needs)),
            "范围":"字段比对不等同原文支持。未核引文页码、更正、撤回和撤稿。候选题录按 DOI 去重，保留原始输入。"}


if __name__=="__main__":
    raise SystemExit(run(main))
