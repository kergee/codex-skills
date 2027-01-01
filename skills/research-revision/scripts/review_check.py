"""预审检查主张与证据索引，返修检查旧稿、新稿及回复信文字锚点。"""
import argparse
import re
from collections import Counter
from cn_io import compact, read_rows, paragraphs, run

CLAIMS = "编号 位置 主张 指标 分析集 证据号 支持程度 问题 处理".split()
SOURCES = "证据号 版本 定位 指标 分析集 核验".split()
REPLIES = "编号 意见 决定 原文锚点 新文锚点 回复锚点 理由".split()
SUPPORT = {"支持","部分支持","不支持","相反","待核","未见材料"}
DECISIONS = {"采纳","部分采纳","新增","删除","说明保留","待处理"}


def index(rows,key):
    out={}
    for i,r in enumerate(rows,2):
        k=compact(r[key])
        if not k or k in out:
            raise ValueError(f"记录 {i} 的{key}缺失或重复")
        out[k]=r
    return out


def claims(a):
    rows=index(read_rows(a.table,CLAIMS),"编号")
    sources=index(read_rows(a.sources,SOURCES),"证据号") if a.sources else {}
    checks=[]
    for key,row in rows.items():
        notes=[]
        support=row["支持程度"]
        if support not in SUPPORT:
            raise ValueError("未知支持程度，请核表内取值")
        if any(not row[x] for x in ("位置","主张","指标","分析集")):
            notes.append("主张、位置或口径未登记完整")
        ref=[compact(x) for x in re.split(r"[;,；，、]",row["证据号"]) if compact(x)]
        if len(ref)!=len(set(ref)):
            notes.append("重复引用同一证据号")
        if support in {"支持","部分支持","相反"} and not ref:
            notes.append("支撑或反证缺编号")
        if support!="支持":
            notes.append("主张仍需处置")
            if not row["问题"] or not row["处理"]:
                notes.append("需补问题与处理办法")
        elif row["问题"] and row["问题"] not in ("无","不适用"):
            notes.append("声明支持但仍有问题")
        if re.search(r"准确率|正确率|一致率|完全同分",row["主张"]) and re.search(r"覆盖率|完成率",row["指标"]):
            notes.append("主张出现正确或一致，登记的指标为覆盖或完成，需区分")
        if re.search(r"提高了|降低了|导致|使得|促进了|改善了|归因于|显著提升",row["主张"]):
            notes.append("因果或效果用语需复核设计与替代解释")
        if ref and not a.sources:
            notes.append("仅有编号，未提供独立证据索引")
        for r in dict.fromkeys(ref):
            if not a.sources:
                break
            source=sources.get(r)
            if not source:
                notes.append(r+" 未在索引中找到")
                continue
            if not source["版本"] or not source["定位"]:
                notes.append(r+" 缺少版本或定位")
            if source["核验"]!="已核原件":
                notes.append(r+" 未登记为已核原件")
            for field in ("指标","分析集"):
                if not source[field] or compact(row[field])!=compact(source[field]):
                    notes.append(r+" "+field+"不一致或缺项")
        checks.append({"编号":key,"证据号":ref,"待查":notes})
    return {"记录":checks,"待复核":[x["编号"] for x in checks if x["待查"]],
            "范围":"核对登记的关联和口径，不读取证据原件。无缺项也要复算并判断材料能否支撑结论。"}


def replies(a):
    table=index(read_rows(a.table,REPLIES),"编号")
    issued=index(read_rows(a.issues,["编号","意见"]),"编号") if a.issues else {}
    docs,warnings,global_checks={},[],[]
    for label,path in (("旧稿",a.old),("新稿",a.new),("回复信",a.reply)):
        ps,ws=paragraphs(path)
        docs[label]=[(idx,compact(s)) for idx,s in ps]
        warnings.extend(label+" · "+w for w in ws)
        if not any(t for _,t in docs[label]):
            raise ValueError(label+"没有可核正文")
    if not a.issues:
        global_checks.append("未给独立意见清单，无法判断整条漏登")
    if any("未决修订" in w or "待核文档域" in w for w in warnings):
        global_checks.append("文档含修订或异常域，需核最终显示版本")
    counts=[Counter(compact(r[f]) for r in table.values() if compact(r[f]))
            for f in ("新文锚点","回复锚点")]
    checks=[]
    for key,row in table.items():
        notes=[]
        decision=row["决定"]
        if decision not in DECISIONS:
            raise ValueError("未知决定，请核对返修表")
        if a.issues and key not in issued:
            notes.append("独立意见清单中没有该编号")
        elif a.issues and compact(issued[key]["意见"])!=compact(row["意见"]):
            notes.append("意见文本有变化，核对轮次和原意")
        if not row["意见"]:
            notes.append("缺意见")
        if decision=="待处理":
            notes.append("仍在计划中")
        if decision in ("部分采纳","说明保留","删除") and not row["理由"]:
            notes.append("缺理由或未落实部分说明")
        old,new,resp=[compact(row[k]) for k in ("原文锚点","新文锚点","回复锚点")]
        def find(label,text):
            return [i for i,s in docs[label] for _ in range(s.count(text))] if text else []
        locations={}
        def verify(label,phrase):
            loc=find(label,phrase)
            locations[label]=sorted(set(loc))
            if not phrase:
                notes.append(label+"缺锚点")
            elif not loc:
                notes.append(label+"未找到锚点")
            elif len(loc)>1:
                notes.append(label+"锚点不唯一")
            elif len(phrase)<5:
                notes.append(label+"锚点过短，需人工确认")
            return loc
        if decision!="新增":
            verify("旧稿",old)
        elif old:
            notes.append("新增项有旧文锚点，需区分改写与新增")
        answer=verify("回复信",resp)
        if counts[1][resp]>1:
            notes.append("多条意见共用回复锚点，核是否逐项答复")
        contexts=[resp]
        if resp:
            for i,text in docs["回复信"]:
                if i not in answer:
                    continue
                for part in re.split(r"[。！？；;!?]", text):
                    if resp.rstrip("。！？；;!?") in part:
                        contexts.append(part)
        surrounding="\n".join(contexts)
        if decision!="待处理" and re.search(r"拟修改|计划(?:在|于|修改|补充)|后续将|待修改|将(?:于|在|修改|补充)|拟于|拟在|拟补充|准备(?:在|于|补充|修改)",surrounding):
            notes.append("回复仍含计划语气")
        if decision in ("采纳","新增","删除") and re.search(r"(?:尚未|没有|暂未|未)(?:修改|调整|说明|更改|补|新增|删除|采纳|落实)",surrounding):
            notes.append("回复否定措辞与决定可能不符")
        left=find("新稿",old)
        if decision=="删除":
            if left:
                notes.append("声明删除但旧文仍在")
            if new:
                notes.append("删除项填了新文锚点，核是否实为改写")
        elif decision!="待处理":
            found=verify("新稿",new)
            if decision=="说明保留":
                if old and not left:
                    notes.append("声明保留但原锚点消失")
                if re.search("已修|已改|已补|已删",resp):
                    notes.append("保留决定与回复表述可能矛盾")
            else:
                if not found and answer:
                    notes.append("见回复，未定位到实际修改")
                if new and find("旧稿",new):
                    notes.append("新锚点旧稿已有，不能证明改动")
                if old and left:
                    notes.append("旧锚点仍在新稿，核对遗漏或局部保留")
                if counts[0][new]>1:
                    notes.append("多条意见指向同一修改，逐项核对")
        if left:
            locations["旧锚点在新稿"]=sorted(set(left))
        checks.append({"编号":key,"定位":locations,"待查":notes})
    absent=sorted(set(issued)-set(table))
    return {"漏登意见":absent,"记录":checks,"文档提示":warnings,
            "待复核":global_checks+absent+[x["编号"] for x in checks if x["待查"]],
            "范围":"仅核主文档单段或文本单行的文字对应。不能证明意见已充分解决，插图、格式、匿名和最终页行号另核。"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    c=sub.add_parser("claims",help="主张与证据")
    c.add_argument("table")
    c.add_argument("--sources",help="独立证据索引 CSV")
    r=sub.add_parser("replies",help="对照返修台账与三份文档")
    r.add_argument("table")
    for flag in ("--old","--new","--reply"):
        r.add_argument(flag,required=True)
    r.add_argument("--issues",help="从原审稿意见单独整理的 CSV")
    a=p.parse_args()
    return claims(a) if a.mode=="claims" else replies(a)


if __name__=="__main__":
    raise SystemExit(run(main))
