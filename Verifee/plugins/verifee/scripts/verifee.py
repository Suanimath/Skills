#!/usr/bin/env python3
"""Verifee local runner. No model API, no implicit network or installs."""
import argparse, hashlib, json, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, time, zipfile, xml.etree.ElementTree as ET
P=pathlib.Path
HOME=P.home()/'.verifee'
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def read(p,default=None):
    return json.loads(p.read_text()) if p.exists() else default
def save(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=p.parent,delete=False) as f:
        json.dump(obj,f,indent=2,ensure_ascii=False); tmp=f.name
    os.replace(tmp,p)
def text(p,s):
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding='utf8')
def root(p):
    p=P(p).expanduser().resolve()
    for q in (p,*p.parents):
        if (q/'lean-toolchain').is_file() and any((q/x).is_file() for x in ('lakefile.toml','lakefile.lean')): return q
    raise ValueError('No Lake project found; specify --project explicitly.')
def within(base,name):
    p=(base/name).resolve()
    if not p.is_relative_to(base.resolve()): raise ValueError('Path escapes project: '+str(name))
    return p
def fingerprint(p):
    return {x:digest(p/x) for x in ('lean-toolchain','lakefile.toml','lakefile.lean','lake-manifest.json') if (p/x).is_file()}
def run(cmd,cwd,timeout,log=None):
    start=time.monotonic(); proc=subprocess.Popen(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace',start_new_session=os.name!='nt',creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name=='nt' else 0)
    timed=False
    try: out,_=proc.communicate(timeout=timeout)
    except (subprocess.TimeoutExpired,KeyboardInterrupt) as e:
        timed=True
        if os.name=='nt': subprocess.run(['taskkill','/T','/F','/PID',str(proc.pid)],capture_output=True)
        else:
            try: os.killpg(proc.pid,signal.SIGKILL)
            except ProcessLookupError: pass
        out,_=proc.communicate()
        if isinstance(e,KeyboardInterrupt): raise
    r={'command':cmd,'cwd':str(cwd),'exit_code':proc.returncode,'timeout':timed,'seconds':round(time.monotonic()-start,3),'output':out}
    if log: text(log,out)
    return r
def event(out,r):
    p=out/'logs/events.jsonl'; p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a',encoding='utf8') as f: f.write(json.dumps(r,ensure_ascii=False)+'\n')
def environment(project,full=False):
    t=time.monotonic(); p=root(project); fp=fingerprint(p); cache=HOME/'environment-cache.json'; data=read(cache,{})
    bins={x:shutil.which(x) for x in ('lean','lake','elan')}
    math=p/'.lake/packages/mathlib'; ole=math/'.lake/build/lib/lean/Mathlib.olean'
    info={'project':str(p),'fingerprint':fp,'executables':bins,'mathlib_default_path':str(math),'mathlib_present':math.is_dir(),'umbrella_olean_present':ole.is_file()}
    old=data.get(str(p),{}); hit=all(old.get(k)==v for k,v in info.items())
    if full:
        if not bins['lake']: raise ValueError('lake not on PATH')
        # May cause elan to install a missing toolchain: explicit doctor only.
        info['versions']={x:run(cmd,p,30) for x,cmd in [('lean',['lake','env','lean','--version']),('lake',['lake','--version'])]}
    elif hit and 'versions' in old: info['versions']=old['versions']
    data[str(p)]=info; save(cache,data)
    return {**info,'cache_hit':hit,'seconds':round(time.monotonic()-t,3),'status':'ready_candidate' if bins['lake'] and bins['lean'] else 'missing_tools','note':'Quick check does not prove toolchain or package compatibility. Custom Mathlib paths may differ.'}
def extract(src):
    ext=src.suffix.lower()
    if ext in ('.tex','.md','.txt','.lean'): return src.read_text(encoding='utf8')
    if ext=='.pdf':
        if not shutil.which('pdftotext'): raise ValueError('PDF extraction requires pdftotext (Poppler); alternatively use Codex PDF reading.')
        r=run(['pdftotext','-layout',str(src),'-'],src.parent,120)
        if r['exit_code'] or not r['output'].strip(): raise ValueError('PDF text extraction failed or empty; inspect page images.')
        return r['output']
    if ext=='.docx':
        with zipfile.ZipFile(src) as z: tree=ET.fromstring(z.read('word/document.xml'))
        return '\n'.join(''.join(n.text or '' for n in p.iter() if n.tag.endswith('}t')) for p in tree.iter() if p.tag.endswith('}p'))
    raise ValueError('Unsupported input; use TeX, Markdown, text, PDF or DOCX')
def init(a):
    src=P(a.source).expanduser().resolve(); out=P(a.output).expanduser().resolve(); project=root(a.project)
    if not src.is_file(): raise ValueError('Source file missing')
    state=out/'.state/run.json'; old=read(state)
    current={'source':str(src),'source_sha256':digest(src),'project':str(project),'environment':fingerprint(project),'mode':a.mode}
    if old and any(old.get(k)!=v for k,v in current.items()): raise ValueError('Existing run differs; use a new output directory or explicit agent-managed revision. No overwrite.')
    if not old and out.exists() and any(out.iterdir()): raise ValueError('Output directory not empty; choose a new directory.')
    for d in ('lean','reports','blueprint','logs','.state'): (out/d).mkdir(parents=True,exist_ok=True)
    if not old:
        save(state,current); text(out/'blueprint/source.txt',extract(src)); save(out/'.state/theorems.json',[])
        text(out/'PROGRESS.md','# Progress\n\nNo proofs verified yet.\n')
    env=environment(project); save(out/'.state/environment.json',env); event(out,{'kind':'environment','seconds':env['seconds'],'cache_hit':env['cache_hit']})
    return current
NAME=re.compile(r"[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)*")
def build(a):
    out=P(a.output).resolve(); st=read(out/'.state/run.json'); project=root(st['project']); f=within(out/'lean',a.file)
    if not f.is_file() or f.suffix!='.lean': raise ValueError('Lean file missing')
    if fingerprint(project)!=st['environment']: raise ValueError('Project configuration changed; start a revision')
    if digest(P(st['source']))!=st['source_sha256']: raise ValueError('Source changed; start a revision')
    # Source file outside project may be compiled via Lake environment. Multi-module imports require explicit build setup by agent.
    before=digest(f); r=run(['lake','env','lean',str(f)],project,a.timeout)
    r.update(kind='compile',file=str(f),sha256=before,unchanged=(before==digest(f)))
    event(out,r); text(out/'logs/build.log',r['output']); return r
def audit(a):
    out=P(a.output).resolve(); st=read(out/'.state/run.json'); project=root(st['project']); f=within(out/'lean',a.file)
    if fingerprint(project)!=st['environment'] or digest(P(st['source']))!=st['source_sha256']: raise ValueError('Source or project changed; start revision')
    if not a.names or any(not NAME.fullmatch(n) for n in a.names): raise ValueError('Use fully qualified ASCII declaration names')
    original=f.read_text(encoding='utf8'); before=digest(f)
    # Append to original source so no unverified import of the target is required.
    fd,tmp=tempfile.mkstemp(prefix='VerifeeAudit_',suffix='.lean',dir=out/'lean'); os.close(fd); tmp=P(tmp)
    try:
        text(tmp,original+'\n\n'+ '\n'.join(f'#print axioms {n}' for n in a.names)+'\n')
        r=run(['lake','env','lean',str(tmp)],project,a.timeout)
    finally: tmp.unlink(missing_ok=True)
    axioms={}; allow={'propext','Classical.choice','Quot.sound'}
    for n in a.names:
        pattern=r"['‘]"+re.escape(n)+r"['’] (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)"
        m=re.search(pattern,r['output']); axioms[n]=[x.strip() for x in (m.group(1) or '').split(',') if x.strip()] if m else None
    clean=r['exit_code']==0 and not r['timeout'] and before==digest(f) and all(v is not None and set(v)<=allow for v in axioms.values())
    r.update(kind='audit',file=str(f),sha256=before,axioms=axioms,axiom_allowlist=sorted(allow),kernel_audit_pass=clean)
    event(out,r); save(out/'.state/last-audit.json',r); return r
def report(a):
    out=P(a.output).resolve(); st=read(out/'.state/run.json'); rows=read(out/'.state/theorems.json',[]); log=out/'logs/events.jsonl'; events=[json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    builds=[e for e in events if e['kind']=='compile']; audits=[e for e in events if e['kind']=='audit']; lines=['# Verifee run report','',f"Source: `{st['source']}`",f"Source SHA-256: `{st['source_sha256']}`",f"Mode: {st['mode']}",'', '## Theorem inventory (agent-authored; not a certificate)','']
    for row in rows: lines.append('- '+json.dumps(row,ensure_ascii=False))
    if not rows: lines.append('No theorem inventory supplied.')
    lines+=['','## Recorded compiler and axiom evidence','']
    for e in builds+audits: lines.append(f"- {e['kind']} `{e['file']}`: exit={e['exit_code']}, timeout={e['timeout']}, sha256={e['sha256']}, audit_pass={e.get('kernel_audit_pass','n/a')}")
    lines+=['','## Limitations','Compiler success alone does not certify semantic fidelity or source-proof fidelity. Historical evidence is not current unless hashes and dependencies match. Review individual audit logs. No automatic VERIFIED claim is issued.']
    text(out/'reports/REPORT.md','\n'.join(lines)+'\n'); text(out/'reports/PERFORMANCE.md',f'# Performance\n\n- Recorded compile calls: {len(builds)}\n- Audit calls: {len(audits)}\n- Compiler time (seconds): {sum(e["seconds"] for e in builds+audits):.3f}\n- Environment checks: {sum(e["kind"]=="environment" for e in events)}\n- Peak memory / CPU / LSP metrics: not instrumented in this release.\n'); return {'report':str(out/'reports/REPORT.md')}
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    for name in ('check','doctor'):
        q=sub.add_parser(name); q.add_argument('--project',default='.')
    q=sub.add_parser('init'); q.add_argument('--source',required=True); q.add_argument('--output',required=True); q.add_argument('--project',required=True); q.add_argument('--mode',choices=['full','conditional','selective'],default='full')
    for name in ('compile','audit'):
        q=sub.add_parser(name); q.add_argument('--output',required=True); q.add_argument('--file',required=True); q.add_argument('--timeout',type=int,default=120)
        if name=='audit': q.add_argument('names',nargs='+')
    q=sub.add_parser('report'); q.add_argument('--output',required=True)
    a=p.parse_args()
    try:
        if a.cmd in ('check','doctor'): r=environment(a.project,a.cmd=='doctor')
        else: r={'init':init,'compile':build,'audit':audit,'report':report}[a.cmd](a)
        print(json.dumps(r,ensure_ascii=False,indent=2)); return 1 if r.get('timeout') or r.get('exit_code',0)!=0 or r.get('kernel_audit_pass') is False else 0
    except (ValueError,OSError,KeyError,TypeError) as e: print(str(e),file=sys.stderr); return 2
if __name__=='__main__': sys.exit(main())
