"""Observed documentation and declared runtime surfaces, no claim of production maturity."""
from pathlib import Path
import json

DOCS=['README.md','LICENSE.md','docs/01-architecture/00-architecture-overview.md','docs/02-domain/02-form-blueprints.md','docs/02-domain/03-block-library.md','docs/02-domain/04-field-dictionary.md','docs/02-domain/05-lexicon.md','docs/MULTILINGUE_ARCHITECTURE.md']
RUNTIME=['package.json','launcher.py','web/index.html','web/app.mjs','web/engine.mjs','web/registry.json','web/sample.json','tests/engine.test.mjs','docs/IMPLEMENTATION_STATUS.md']

def run(cfg,report):
    root=Path(cfg['_target_root'])
    requirements=DOCS if report.level_id=='N07' else RUNTIME
    missing=[p for p in requirements if not (root/p).is_file()]
    if report.level_id=='N07':
        report.add('keyflow.documentation.present','FAIL' if missing else 'PASS','contracts','KeyFlow original documentation inventory.',evidence={'missing':missing,'present':len(requirements)-len(missing)})
        return
    report.add('keyflow.runtime.present','BLOCKED' if missing else 'PASS','contracts','Local Web implementation files checked.',evidence={'missing':missing})
    if missing:return
    try:
        package=json.loads((root/'package.json').read_text(encoding='utf-8'))
        registry=json.loads((root/'web/registry.json').read_text(encoding='utf-8'))
        blueprint=json.loads((root/'web/sample.json').read_text(encoding='utf-8'))
        correct=(package.get('name')=='keyflow' and isinstance(registry.get('fields'),list) and isinstance(registry.get('blocks'),list) and blueprint.get('blueprint_version')=='1.0')
        report.add('keyflow.runtime.identity','PASS' if correct else 'FAIL','contracts','Local candidate identity and JSON files checked.')
    except (OSError,ValueError,AttributeError) as e:
        report.add('keyflow.runtime.json','FAIL','contracts','Malformed runtime metadata.',evidence=type(e).__name__)
