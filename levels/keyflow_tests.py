from pathlib import Path
import shutil,re
from levelupdiag_core.commands import run_command

def run(cfg,report):
    target=Path(cfg['_target_root'])
    node=shutil.which('node')
    if not node:
        report.add('keyflow.node.available','BLOCKED','runtime','Node.js 20+ is needed for the declared test campaign.');return
    result=run_command([node,'--version'],cwd=target,timeout_seconds=10)
    match=re.search(r'v(\d+)\.',result['stdout_tail'])
    if result['exit_code']!=0 or not match or int(match.group(1))<20:
        report.add('keyflow.node.version','BLOCKED','runtime','Node.js 20+ is needed.');return
    for name in ['web/engine.mjs','web/app.mjs']:
        r=run_command([node,'--check',name],cwd=target,timeout_seconds=15)
        report.add('keyflow.syntax.'+Path(name).stem,'INFRA_ERROR' if r['timed_out'] else 'PASS' if r['exit_code']==0 else 'FAIL','tests','JavaScript syntax checked.',evidence=r)
    # Explicit canonical test file; no auto-install or guessed npm scripts.
    r=run_command([node,'--test','--test-reporter=tap','tests/engine.test.mjs'],cwd=target,timeout_seconds=60,capture_limit_kb=128)
    tests=re.search(r'^# tests (\d+)',r['stdout_tail'],re.M)
    success=bool(tests and int(tests.group(1))>0 and r['exit_code']==0)
    verdict='INFRA_ERROR' if r['timed_out'] else 'PASS' if success else 'FAIL'
    report.add('keyflow.engine.tests',verdict,'tests','Executed declared local engine tests; zero tests cannot pass.',evidence=r)
