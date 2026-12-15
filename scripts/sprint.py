#!/usr/bin/env python3
"""Offline source index, evidence validator and single-file course builder. Python >=3.9."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, unicodedata, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT = Path(__file__).resolve().parent.parent
SUPPORT = {'.pdf','.txt','.md','.docx','.pptx'}
def tidy(s):
    s=re.sub(r'(?<=[\u3400-\u9fff，。！？]) *\n *(?=[\u3400-\u9fff])','',s)
    return re.sub(r'\s+', ' ',unicodedata.normalize('NFC',s)).strip()
def dump(p,data):
    Path(p).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def tag(x):return x.tag.rsplit('}',1)[-1]
def office(z,n):
    if z.getinfo(n).file_size > 64*1024*1024: raise ValueError('单个 XML 超过 64MB，请先分卷')
    root=ET.fromstring(z.read(n))
    return '\n'.join(''.join(y.text or '' for y in x.iter() if tag(y)=='t') for x in root.iter() if tag(x)=='p')
def pdf(p):
    try:
        import pymupdf as fitz
    except ImportError:
        try:import fitz
        except ImportError:fitz=None
    if fitz is not None and hasattr(fitz,'open'):
        with fitz.open(p) as doc:
            if doc.needs_pass:raise ValueError('加密 PDF，请先解密')
            for page in doc:
                text=page.get_text('text',sort=True)
                notes=[(a.info.get('content') or '').strip() for a in page.annots() or []]
                yield text+'\n'+'\n'.join(n for n in notes if n)
        return
    try:
        from pypdf import PdfReader
    except ImportError:
        if not shutil.which('pdftotext'):raise ValueError('需要 PyMuPDF、pypdf 或 pdftotext。也可先用阅读器逐页导出文字，以换页符分隔。')
        pages=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(p),'-']).decode('utf8').split('\f')
        yield from pages[:-1] if pages[-1]=='' else pages
        return
    for page in PdfReader(p).pages:
        notes=[str(a.get_object().get('/Contents','')) for a in page.get('/Annots') or []]
        yield (page.extract_text() or '')+'\n'+'\n'.join(notes)
def extract(p):
    ext=p.suffix.lower()
    if ext=='.pdf':return list(pdf(p)),'页'
    if ext in ['.docx','.pptx']:
        with zipfile.ZipFile(p) as z:
            if ext=='.pptx':
                names=sorted((x for x in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$',x)),key=lambda x:int(re.search(r'(\d+)\.xml',x)[1]))
                return [office(z,n) for n in names],'幻灯片文件'
            text='\n'.join(office(z,n) for n in ['word/document.xml','word/footnotes.xml','word/endnotes.xml','word/comments.xml'] if n in z.namelist())
    else:
        raw=p.read_bytes()
        for codec in ['utf-8-sig','utf-16' if raw[:2] in (b'\xff\xfe',b'\xfe\xff') else 'gb18030']:
            try:text=raw.decode(codec);break
            except UnicodeError:pass
        else:raise ValueError('请先转为 UTF-8')
        if '\f' in text:return text.rstrip('\f').split('\f'),'分页'
    chunks=[];buf=''
    for line in text.splitlines():
        if len(buf)+len(line)>2400 and buf.strip():chunks.append(buf);buf=''
        buf+=line+'\n'
    if buf.strip():chunks.append(buf)
    return chunks,'段组'
def scan(paths,dest):
    dest.mkdir(exist_ok=True,parents=True)
    files=set()
    for p in paths:
        if not p.exists():raise ValueError('找不到 '+str(p))
        if p.is_file() and p.suffix.lower() not in SUPPORT:raise ValueError('暂不支持 '+p.name)
        for f in ([p] if p.is_file() else p.rglob('*')):
            if any(x.startswith('.') for x in f.relative_to(p.parent if p.is_file() else p).parts) or f.name.startswith('~$') or f.is_symlink():continue
            if f.is_file() and f.suffix.lower() in SUPPORT and (p.is_file() or dest.resolve() not in f.resolve().parents):files.add(f.resolve())
    if not files:raise ValueError('未找到 PDF、DOCX、PPTX、TXT 或 Markdown 文件。输出目录请与资料目录分开。')
    docs=[];outline=[];warn=[];seen={}
    for f in sorted(files,key=lambda x:(x.name,str(x))):
        did='D%02d'%(len(docs)+1)
        hashkey=hashlib.sha256(f.read_bytes()).hexdigest()
        if hashkey in seen:
            warn.append(f.name+' 与 '+seen[hashkey]+' 内容相同，已去重');continue
        pages,unit=extract(f)
        if not pages:raise ValueError(f.name+' 没有可读内容')
        seen[hashkey]=f.name
        doc=dict(id=did,name=f.name,unit=unit,pages=[],sha256=hashkey)
        outline.append('\n## '+did+' · '+f.name+' · '+str(len(pages))+unit+'\n')
        for j,raw in enumerate(pages,1):
            ref=did+':'+str(j)
            text='\n'.join(tidy(x) for x in raw.splitlines() if tidy(x))
            if len(tidy(text))<24 or text.count('�')>3:
                warn.append(ref+' 文字短或异常，请检查扫描件、OCR 及手写批注')
            doc['pages'].append(text)
            s=tidy(text)
            outline.append(ref+'  '+s[:168]+(' … '+s[-68:] if len(s)>168 else ''))
        docs.append(doc)
    data=dict(docs=docs,warnings=warn)
    dump(dest/'sources.json',data)
    summary=f"{len(docs)} 份资料，{sum(len(d['pages']) for d in docs)} 个定位单元，{len(warn)} 条提醒"
    (dest/'index.md').write_text('\n'.join([summary,*warn,*outline]),encoding='utf8')
    print(summary)
    if warn:print('\n'.join(warn[:10]))
def check_sources(data):
    seen=set()
    for d in data['docs']:
        if not re.fullmatch(r'D[0-9]+',d['id']) or d['id'] in seen or d['unit'] not in {'页','段组','幻灯片文件','分页'} or not d['pages'] or not all(isinstance(s,str) for s in d['pages']):
            raise ValueError('索引异常，请从原文件重新扫描')
        seen.add(d['id'])
def pages(data):
    return {d['id']+':'+str(i+1):s for d in data['docs'] for i,s in enumerate(d['pages'])}
def read(data,term,refs):
    rows=pages(data);selected=[]
    for ref in refs:
        if '-' in ref:
            f,a,b=re.fullmatch(r'(D\d+):(\d+)-(\d+)',ref).groups()
            selected.extend(f+':'+str(i) for i in range(int(a),int(b)+1))
        else:selected.append(ref)
    for ref in selected or rows:
        if ref not in rows:raise ValueError(ref+' 不在资料范围内')
        if term.casefold() in rows[ref].casefold():print('\n── '+ref+' ──\n'+rows[ref])
def validate(data,lesson):
    p=pages(data);ts=lesson['topics'];used=set()
    def req(cond,msg):
        if not cond:raise ValueError(msg)
    def string(s):return isinstance(s,str) and s.strip()
    req(isinstance(ts,list) and ts,'topics 至少要有一项')
    req(string(lesson['title']),'缺少课名')
    req(lesson.get('mode','english') in ('english','general'),'mode 应为 english 或 general')
    req(type(lesson['focus'])==int and 1<=lesson['focus']<=len(ts),'focus 越界')
    req(type(lesson.get('demo',False))==bool,'demo 必须是布尔值')
    for i,t in enumerate(ts,1):
        prefix='考点 '+str(i)+' '
        for key in ['title','section','rule','trap','translation','sentence']:
            req(string(t.get(key)),prefix+'缺少 '+key)
        req(isinstance(t['parents'],list) and all(type(a)==int and 0<a<i for a in t['parents']),prefix+'parents 只能指向前面的考点')
        req(isinstance(t['evidence'],list) and t['evidence'],prefix+'缺少原文')
        for e in t['evidence']:
            r=e['ref'];req(r in p,prefix+'页码不存在 '+r)
            used.add(r.split(':')[0])
            q=tidy(e['quote'])
            req(len(q)>=4 and q in tidy(p[r]),prefix+r+' 引文未逐字命中 '+q[:100])
            req('mark' not in e or (string(e['mark']) and tidy(e['mark']) in q),prefix+r+' 标记必须是引文片段')
            e['quote']=q
            if 'mark' in e:e['mark']=tidy(e['mark'])
        req(isinstance(t['parts'],list) and len(t['parts'])>=2,prefix+'请拆分至少 2 个片段')
        for part in t['parts']:
            req(isinstance(part,list) and len(part)==4 and all(map(string,part)) and part[2] in ['s','v','o','m','c','x'],prefix+'片段格式错误')
        req(t.get('join',' ') in [' ',''],prefix+'join 只能为空格或空字符串')
        sentence=tidy(t.get('join',' ').join(b[0] for b in t['parts']))
        req(sentence==tidy(t['sentence']),prefix+'拆分后无法还原原句 '+sentence)
        req(type(t.get('created',False))==bool,prefix+'created 必须是布尔值')
        req(t.get('created') or any(sentence in tidy(p[e['ref']]) for e in t['evidence']),prefix+'例句未命中引用页。自拟例句应标 created 为 true')
        a=t['quiz'];opts=a['options']
        req(isinstance(opts,list) and 2<=len(opts)<=5 and len(set(opts))==len(opts) and all(map(string,opts)) and type(a['answer'])==int and 0<=a['answer']<len(opts) and all(string(a.get(k)) for k in ('question','why','hint')),prefix+'自测题不完整或答案越界')
    req(len(lesson['rules'])==3 and all(string(r['text']) and type(r['topic'])==int and 1<=r['topic']<=len(ts) for r in lesson['rules']),'需要三条规律并关联有效考点')
    missed=[d['name'] for d in data['docs'] if d['id'] not in used]
    print('通过逐字核对，%d 个考点，%d 处引文，覆盖 %d/%d 份材料'%(len(ts),sum(len(x['evidence']) for x in ts),len(used),len(data['docs'])))
    if missed:print('未被引用的材料：'+'、'.join(missed))
def export_pdf(page,out):
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as engine:
            browser=engine.chromium.launch(headless=True,executable_path=os.environ.get('SPRINT_CHROME') or None)
            tab=browser.new_page()
            tab.goto(page.resolve().as_uri(),wait_until='load')
            tab.emulate_media(media='print')
            tab.evaluate('document.fonts.ready')
            if not tab.locator('.sheet').count():raise ValueError('未生成可打印的复习单')
            tab.pdf(path=str(out),prefer_css_page_size=True,print_background=True)
            browser.close()
            print(out);return
    except Exception as e:
        print('Playwright 不可用，尝试系统 Chromium。',str(e).split('\n')[0][:120])
    chrome=next((x for x in [shutil.which(n) for n in ['chromium','google-chrome','chrome','msedge']]+['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'] if x and Path(x).is_file()),None)
    if not chrome:raise ValueError('课件已生成。请用浏览器打开 HTML，选择「复习单 → 打印 / 存为 PDF」。')
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([chrome,'--headless','--disable-extensions','--no-pdf-header-footer','--user-data-dir='+d,'--print-to-pdf='+str(out.resolve()),page.resolve().as_uri()],check=True,timeout=90)
    if not out.is_file():raise ValueError('PDF 未导出，请从复习单打印')
def build(data,lesson,path,pdfout):
    validate(data,lesson)
    data['course']=lesson
    data['fingerprint']=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:24]
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    template=(ROOT/'assets'/'desk.html').read_text(encoding='utf-8')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(template.replace('@@DATA@@',raw),encoding='utf-8')
    print(path)
    if pdfout:
        pdfout.parent.mkdir(parents=True,exist_ok=True)
        export_pdf(path,pdfout)
def main():
    m=argparse.ArgumentParser(description='临时抱佛脚 · 考前资料工具')
    s=m.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('scan');a.add_argument('inputs',nargs='+',type=Path);a.add_argument('-o',required=True,type=Path)
    a=s.add_parser('read');a.add_argument('index');a.add_argument('refs',nargs='*');a.add_argument('--find',default='')
    for name in ('check','build'):
        a=s.add_parser(name);a.add_argument('index');a.add_argument('course')
        if name=='build':a.add_argument('-o',required=True,type=Path);a.add_argument('--pdf',type=Path)
    a=m.parse_args()
    if a.cmd=='scan':return scan(a.inputs,a.o)
    data=load(a.index)
    check_sources(data)
    if a.cmd=='read':return read(data,a.find,a.refs)
    lesson=load(a.course)
    if a.cmd=='check':return validate(data,lesson)
    build(data,lesson,a.o,a.pdf)
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit(type(e).__name__+' · '+str(e))
