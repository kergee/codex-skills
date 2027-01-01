"""Codex classroom build. Python 3.10+, Node 22.12+, Chrome/Edge and Playwright for verification."""
from pathlib import Path
import argparse, json, os, re, shutil, subprocess, sys, tempfile, zipfile, math
import xml.etree.ElementTree as ET
from html import escape
sys.dont_write_bytecode = True
from validate_commands import validate_commands
from validate_types import check
BASE=Path(__file__).resolve().parent.parent
STUDIO=BASE/'studio/scripts/geogebra-studio.cjs'
def save(file, data):
    file.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n','utf8')
def need(cond, msg):
    if not cond: raise ValueError(msg)
def run(cmd, timeout=60):
    p=subprocess.run(cmd,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=timeout)
    if p.returncode:raise RuntimeError((p.stderr or p.stdout or '程序退出码 '+str(p.returncode))[-1500:])
    return p.stdout
def number(v):
    return type(v) in (int,float) and math.isfinite(v)
def field(s):
    return isinstance(s,str) and re.fullmatch(r'[\w\u0370-\u03ff{}]+',s)
def read_src(src):
    text=src.read_text('utf-8-sig')
    if src.suffix.lower()=='.json':
        spec=json.loads(text)
    else:
        spec={'commands':[s.strip() for s in text.splitlines() if s.strip() and not s.lstrip().startswith(('#','//'))]}
    need(isinstance(spec,dict),'需要构图 JSON 对象或每行一条命令的 TXT')
    cmds=spec.get('commands')
    need(isinstance(cmds,list) and 0<len(cmds)<=2000 and all(isinstance(s,str) and s.strip() and '\n' not in s and '\r' not in s for s in cmds),'commands 需要 1 到 2000 条非空单行指令')
    need('ggbBase64' not in spec,'请使用可审查的 commands 指令。已有 .ggb 先在副本中检查 XML 和脚本。')
    for i,s in enumerate(cmds,1):
        if re.search(r'(?i)\b(?:Execute|RunClickScript|RunUpdateScript|SetClickScript|SetUpdateScript|OpenWindow|LoadImage|ImportData|StartLogging|ReadText|PlaySound|InsertImage)\s*[\[(]|(?:https?|file|javascript|data):',s):
            raise ValueError(f'第 {i} 条涉及外部资源或执行脚本，先单独检查')
    checks=spec.pop('checks',[])
    need(isinstance(checks,list),'checks 需要数组')
    for c in checks:
        need(isinstance(c,dict) and set(c)<= {'set','expect'} and c.get('expect'),'每个检查点需要 expect')
        for o in [c.get('set',{}),c['expect']]:
            need(isinstance(o,dict) and all(field(k) and number(v) for k,v in o.items()),'检查点需要对象名与有限数值')
    panel=spec.pop('panel',None)
    if panel is not None:
        need(isinstance(panel,dict) and set(panel)=={'slider','label','min','max','step','readout','unitLabel'},'panel 参数不完整')
        need(all(field(panel[k]) for k in ['slider','readout']) and all(isinstance(panel[k],str) for k in ['label','unitLabel']),'面板需要有效变量和标题')
        need(all(number(panel[k]) for k in ['min','max','step']) and panel['min']<panel['max'] and panel['step']>0,'滑块范围有误')
    spec['filename']='lesson.html'
    spec.setdefault('title',src.stem)
    cmds_text='\n'.join(cmds)+'\n'
    l1=validate_commands(cmds_text)
    errors=l1['errors']+check(cmds_text)
    need(not errors,json.dumps(errors[:6],ensure_ascii=False))
    return spec,checks,panel,l1['warnings']
def main():
    ap=argparse.ArgumentParser(description='用同一构图生成可编辑的 GGB 和 GeoGebra Studio 交互网页。')
    ap.add_argument('source',type=Path)
    ap.add_argument('out',nargs='?',type=Path,help='新的输出目录，失败及同名时不覆盖')
    ap.add_argument('--format',choices=['both','ggb','html','check'],default='both')
    ap.add_argument('--generate-only',action='store_true',help='仅写 HTML，跳过联网验证')
    ap.add_argument('--timeout',type=int,default=150,help='每个页面加载的最长秒数')
    args=ap.parse_args()
    need(5<=args.timeout<=600,'--timeout 范围为 5 到 600 秒')
    need(not args.generate_only or args.format=='html','--generate-only 只能用于 HTML')
    out=args.out.absolute() if args.out else None
    if args.format!='check':
        need(out and not os.path.lexists(out),'请指定新的输出目录，已有文件夹不会被覆盖')
    spec,checks,panel,warnings=read_src(args.source)
    stats={'mode':spec.get('mode','2D'),'commands':len(spec['commands']),'warnings':warnings,'engine':False,'roundtrip':False}
    if warnings: print(json.dumps(warnings[:3],ensure_ascii=False),file=sys.stderr)
    node=shutil.which("node")
    need(node,'找不到 Node.js，需安装 22.12 或更新版本')
    with tempfile.TemporaryDirectory(prefix='geo-lesson-') as temp:
        t=Path(temp)
        save(t/'studio.json',spec)
        run([node,STUDIO,'generate','--input',t/'studio.json','--workspace',t])
        html=t/'lesson.html'
        page=html.read_text('utf8')
        page=re.sub(r'<title>.*?</title>',lambda m:'<title>'+escape(spec['title'])+'</title>',page,count=1,flags=re.S)
        # Studio's internal 60 s deadline otherwise fires before our configurable browser timeout.
        msg='window.failGeoGebra("GeoGebra load timed out. Check the network and refresh.");'
        page=re.sub(re.escape(msg)+r'(\s*\},\s*)6e4\);',lambda m: msg + m.group(1) + str(args.timeout*1000) + ');',page,count=1)
        html.write_text(page.replace('<html lang="en">','<html lang="zh-CN">',1),'utf8')
        if panel:
            patch=(BASE/'scripts/panel.html').read_text('utf8')
            patch=patch.replace('__PANEL_DATA__',json.dumps(panel,ensure_ascii=True).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026'))
            content=html.read_text('utf8')
            need('</header>' in content,'当前 Studio 模板缺少 header')
            html.write_text(content.replace('</header>','</header>\n'+patch,1),'utf8')
        if args.format=='check':
            print(json.dumps(stats,ensure_ascii=False));return
        save(t/'source.json',dict(spec,checks=checks,**({'panel':panel} if panel else {})))
        if not args.generate_only:
            report=run([node,BASE/'scripts/render.cjs',t,str(args.timeout*1000),str(int(args.format!='html'))],args.timeout*4+120)
            stats.update(json.loads(report))
            need(stats.get('engine') is True and (args.format=='html' or stats.get('roundtrip') is True),'未成功验证成品')
            if args.format!='html':
                with zipfile.ZipFile(t/'lesson.ggb') as z:
                    need(z.testzip() is None,'GGB 文件已损坏')
                    xml=ET.fromstring(z.read('geogebra.xml'))
                    need(xml.find('./construction/element') is not None,'空构图')
                    stats['xmlElements']=len(xml.findall('./construction/element'))
        files=['source.json','report.json']
        if args.format!='ggb':files.append('lesson.html')
        if args.format!='html':files.append('lesson.ggb')
        if not args.generate_only:files.append('preview.png')
        save(t/'report.json',dict(stats,files=files))
        out.mkdir(parents=True,exist_ok=False)
        for name in files:
            with (out/name).open('xb') as f:f.write((t/name).read_bytes())
        print(json.dumps({'output':str(out),'files':files,'engine':stats['engine'],'roundtrip':stats['roundtrip'],'checks':len(stats.get('values',[]))},ensure_ascii=False))
if __name__=='__main__':
    try: main()
    except Exception as e:
        print('生成失败',str(e),file=sys.stderr)
        sys.exit(1)
