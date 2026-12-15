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
