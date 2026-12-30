import unittest, tempfile
from pathlib import Path
from levelupdiag_core.config import load_config,ConfigError
from levelupdiag_core.verdicts import campaign_verdict
from levelupdiag_core.manifest import load_manifest, resolve_selection

ROOT=Path(__file__).resolve().parents[1]
class DiagnosticsTests(unittest.TestCase):
    def test_standard_includes_runtime(self):
        m=load_manifest(ROOT)
        ids={x['id'] for x in resolve_selection(m,'standard')}
        self.assertTrue({'N00','N07','N08','N09','N10'}<=ids)
    def test_baseline_excludes_runtime(self):
        m=load_manifest(ROOT)
        ids={x['id'] for x in resolve_selection(m,'baseline')}
        self.assertNotIn('N09',ids)
    def test_required_blocked_is_not_pass(self):
        self.assertEqual(campaign_verdict([{'level_id':'N08','verdict':'BLOCKED'}],{'N08':True}),'BLOCKED')
    def test_non_nested(self):
        with self.assertRaises(ConfigError):load_config(ROOT,ROOT)
    def test_no_target_mutation(self):
        with tempfile.TemporaryDirectory() as folder:
            cfg=load_config(ROOT,folder)
            self.assertFalse(cfg['execution']['allow_target_mutation'])
            self.assertFalse(cfg['execution']['allow_network'])
            self.assertEqual(cfg['execution']['restore_generated_tracked_files'],[])

    def test_keyflow_default_target_matches_interface_and_readme(self):
        import ast
        import json
        config=json.loads((ROOT/'levelupdiag.config.json').read_text(encoding='utf-8'))
        expected='C:/mycode/KeyFlow/KeyFlow'
        self.assertEqual(config['target_repo_root'],expected)
        tree=ast.parse((ROOT/'KEYFLOW_DIAG.pyw').read_text(encoding='utf-8'))
        assignments=[n for n in tree.body if isinstance(n,ast.Assign)
                     and any(isinstance(t,ast.Name) and t.id=='target' for t in n.targets)]
        self.assertEqual(len(assignments),1)
        values=[kw.value for kw in assignments[0].value.keywords if kw.arg=='value']
        self.assertEqual(len(values),1)
        self.assertEqual(ast.literal_eval(values[0]),expected)
        readme=(ROOT/'README.md').read_text(encoding='utf-8')
        self.assertIn(expected.replace('/',chr(92)),readme)
        self.assertNotIn('KeyFlow(formulaires)',readme)
