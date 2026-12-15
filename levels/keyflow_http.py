"""Ephemeral loopback HTTP exercise. Never starts a persistent service."""
from pathlib import Path
import subprocess,sys,queue,threading,time,json,urllib.request,urllib.error,re
def run(cfg,report):
    target=Path(cfg['_target_root'])
    p=subprocess.Popen([sys.executable,'-B',str(target/'launcher.py'),'--port','0','--no-browser'],cwd=target,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf-8')
    lines=queue.Queue()
    def read():
        for line in p.stdout:lines.put(line.strip())
    threading.Thread(target=read,daemon=True).start()
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        try:line=lines.get(timeout=8)
        except queue.Empty:line=''
        match=re.fullmatch(r'KeyFlow preview: http://127\.0\.0\.1:(\d+)/',line)
        if not match:report.add('keyflow.http.start','FAIL','runtime','Local preview did not advertise an ephemeral loopback port.');return
        url='http://127.0.0.1:'+match.group(1)
        for path,expected in [('/','text/html'),('/engine.mjs','text/javascript'),('/sample.json','application/json'),('/registry.json','application/json')]:
            with opener.open(url+path,timeout=3) as response:
                content=response.read(1048577)
                good=response.status==200 and expected in response.headers.get('Content-Type','') and response.headers.get('X-Content-Type-Options')=='nosniff' and 0<len(content)<=1048576
                if path.endswith('.json'):json.loads(content)
                report.add('keyflow.http.'+(path[1:] or 'index'), 'PASS' if good else 'FAIL','runtime','HTTP asset verified.',evidence={'path':path,'status':response.status})
        try:
            with opener.open(url+'/../LICENSE.md',timeout=3):status=200
        except urllib.error.HTTPError as exc:status=exc.code
        report.add('keyflow.http.source_boundary','PASS' if status==404 else 'FAIL','runtime','Repository license outside web root is not served.',evidence={'status':status})
    except (OSError,ValueError) as e:
        report.add('keyflow.http.probe','FAIL','runtime','HTTP smoke test failed.',evidence=type(e).__name__)
    finally:
        if p.poll() is None:p.terminate()
        try:p.wait(timeout=5)
        except subprocess.TimeoutExpired:p.kill();p.wait()
