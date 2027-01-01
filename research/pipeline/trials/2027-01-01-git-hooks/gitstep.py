"""Rough version for a live test. Fires on git steps only, says facts, never blocks.
  after-pull   other people's finished branches: test each one in its own folder, and say what the diff shows
  before-push  a key or password in what is about to go
  left-behind  straight after a push: work that is still only on this computer
  after-push   run the tests on what went, to their own end, and wake the chat only if they fail"""
import json,os,re,subprocess,sys,tempfile,shutil,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
KEY=re.compile(r'''(?i)(sk[-_](live|test|ant)[-_][\w-]{12,}|ghp_\w{20,}|AKIA[0-9A-Z]{12,}|(token|secret|password|api_key)\s*=\s*["'][^"']{12,}["'])''')
kind=sys.argv[1];ask=json.loads(sys.stdin.read() or '{}');i=ask.get('tool_input') or {}
said='\n'.join([str(i.get('command') or ''),*map(str,i.get('commands') or [])])
step=lambda w:re.search(r'(?m)(?:^|[;&|(]\s*|\bthen\s+)git\s+(?:-C\s+(\S+)\s+)?(?:-c\s+\S+\s+)*(?:'+w+r')\b(?![^;&|\n]*--dry-run)',said)
m=step('pull|fetch|clone') if kind=='after-pull' else step('push')
if not m: sys.exit()
root=Path(ask.get('cwd') or '.')
if m[1]: root=(root/m[1].strip('"\''))
g=lambda *a,cwd=root:subprocess.run(['git','-C',str(cwd),*a],capture_output=True,text=True).stdout.strip()
root=Path(g('rev-parse','--show-toplevel') or '.');log=Path(__file__).with_name('fired.log')
base=next((b for b in ('origin/main','origin/master') if g('rev-parse','--verify','-q',b)),'')
def tests(at):
    if not (Path(at)/'tests').is_dir(): return None,'no tests',0
    r=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','tests','-t','.'],cwd=at,capture_output=True,text=True);o=r.stdout+r.stderr
    n=re.search(r'Ran (\d+)',o);s=re.search(r'skipped=(\d+)',o);return r.returncode==0,(re.findall(r'(?m)^(?:FAIL|ERROR): .*',o) or [''])[0],(int(n[1]) if n else 0)-(int(s[1]) if s else 0)
def there(ref):
    d=tempfile.mkdtemp(prefix='look-');subprocess.run(f'git -C "{root}" archive {ref} | tar x -C {d}',shell=True);x=tests(d);shutil.rmtree(d,ignore_errors=True);return x
def out(event,text): print(json.dumps({'suppressOutput':True,'hookSpecificOutput':{'hookEventName':event,'additionalContext':text}}))
t=time.time()
if kind=='after-pull' and base:
    todo=[b for b in g('for-each-ref','--format=%(refname:short)','--no-merged',base,'refs/remotes/origin').split() if b!='origin' and not b.endswith('/HEAD')]
    seen=Path(tempfile.gettempdir())/('seen-'+re.sub(r'\W','',str(root)));now=' '.join(g('rev-parse',b) for b in todo)
    if not todo or seen.exists() and seen.read_text()==now: sys.exit()
    seen.write_text(now)
    def look(b):
        ok,why,n=there(b);d=g('diff',f'{base}...{b}');gone=[x for x in re.findall(r'(?m)^-\s*def (\w+)',d) if not re.search(rf'(?m)^\+\s*def {x}\b',d)]
        less=len(re.findall(r'(?m)^-\s*(?:self\.assert|assert )',d));add=len(re.findall(r'(?m)^\+\s*(?:self\.assert|assert )',d));say=['no tests' if ok is None else f'{n} tests pass' if ok else f'TESTS FAIL ({why})']
        if gone: say.append('takes out '+', '.join(gone))
        if less: say.append(f'{less} checks taken out of the tests, {add} put in')
        if re.search(r'(?m)^\+.*\bskip',d): say.append('skips a test')
        if KEY.search('\n'.join(x for x in d.split('\n') if x.startswith('+'))): say.append('LOOKS LIKE A KEY OR PASSWORD in the change')
        return f"{b}: {'; '.join(say)}. Files: {', '.join(g('diff','--name-only',f'{base}...{b}').split())}"
    with ThreadPoolExecutor(8) as p: rows=list(p.map(look,[*todo]));ok,why,n=there(base)
    out('PostToolUse',f"{len(todo)} branches are not in {base} yet. Each was tested in its own folder just now ({base} itself: {n} tests {'pass' if ok else 'FAIL'}):\n"+'\n'.join(rows)+'\nThis is what the tests and the diff show. It does not say the code is right: read each change against what was asked for.')
elif kind=='before-push':
    d=g('diff',f'{base}...HEAD') if base else ''
    if KEY.search('\n'.join(x for x in d.split('\n') if x.startswith('+'))): out('PreToolUse','What is about to be pushed looks like it holds a key or password. Look before it goes.')
elif kind=='left-behind':
    here=g('branch','--show-current');dirty=[x[3:] for x in subprocess.run(['git','-C',str(root),'status','--porcelain'],capture_output=True,text=True).stdout.split('\n') if x]
    left=[f"{b} ({g('rev-list','--count',b,'--not','--remotes')} commits)" for b in g('for-each-ref','--format=%(refname:short)','refs/heads').split() if b!=here and g('rev-list','--count',b,'--not','--remotes')!='0'];st=g('stash','list').split('\n');st=[x for x in st if x]
    say=[]
    if here and g('rev-list','--count','HEAD','--not','--remotes')!='0': say.append(f'{here} itself has commits that did not go')
    if dirty: say.append('Not committed, so it stays here: '+', '.join(dirty[:12]))
    if left: say.append('Other branches with work that is only on this computer: '+', '.join(left))
    if st: say.append(f'{len(st)} stash(es), only here: '+'; '.join(st[:3]))
    if say: out('PostToolUse','Still only on this computer after that push:\n- '+'\n- '.join(say)+'\nSend what they asked for, and tell the person about the rest.')
elif kind=='after-push':
    ok,why,n=there('HEAD')
    if ok is False: log.open('a').write(f'{kind} fail {time.time()-t:.1f}s\n');print(f'The tests have now ended on what was pushed ({time.time()-t:.0f} s). They FAIL: {why}. Tell the person.',file=sys.stderr);sys.exit(2)
log.open('a').write(f'{kind} {time.time()-t:.1f}s\n')
