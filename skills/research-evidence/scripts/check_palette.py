"""按 sRGB 计算白底或自选底色的对比度和两色间的 CIE L* 差。"""
import argparse
import itertools
import re
import json


def luminance(h):
    def linear(k):
        x=int(h[k:k+2],16)/255
        return x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4
    return sum(w*linear(i) for i,w in zip([1,3,5],[0.2126,0.7152,0.0722]))


def light(y):
    return 116*y**(1/3)-16 if y>(6/29)**3 else (29/3)**3*y


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("colors",nargs="+",help="各系列颜色，如 '#285DA2' '#15796E'")
    p.add_argument("--background",default="#FFFFFF")
    p.add_argument("--text",action="store_true",help="按普通文字的 4.5 而非图形的 3 筛查")
    p.add_argument("--delta",type=float,default=10)
    a=p.parse_args()
    if not 0<a.delta<=100 or len(a.colors)>64 or not all(
            re.fullmatch(r"#[\da-fA-F]{6}",v,re.ASCII) for v in [a.background,*a.colors]):
        p.error("用 #RRGGBB 输入最多 64 色，明度差提醒值大于 0 且不超过 100")
    bg=luminance(a.background)
    threshold=4.5 if a.text else 3
    details,issues,pairs=[],[],[]
    for i,h in enumerate(a.colors,1):
        v=luminance(h)
        ratio=(max(bg,v)+0.05)/(min(bg,v)+0.05)
        details.append({"序号":i,"颜色":h,"对比度":round(ratio,3),"明度":round(light(v),3)})
        if ratio<threshold:
            issues.append({"序号":i,"问题":"与底色对比偏低"})
    for (i,x),(j,y) in itertools.combinations(enumerate(a.colors,1),2):
        delta=abs(light(luminance(x))-light(luminance(y)))
        pairs.append({"组合":[i,j],"明度差":round(delta,3)})
        if delta<a.delta:
            issues.append({"组合":[i,j],"问题":"灰度接近"})
    print(json.dumps({"底色":a.background,"对比阈值":threshold,"明度差阈值":a.delta,
                      "各色":details,"配对":pairs,"待复核":issues,
                      "说明":"仅作颜色初筛。保留文字、点型或线型，按实际版心复看。未验证整图或印刷。"},ensure_ascii=False,indent=2))
    return int(bool(issues))


if __name__=="__main__":
    raise SystemExit(main())
