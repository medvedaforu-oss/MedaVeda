"""Manifest admission regressions; no sockets, database calls or source mutations."""
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('lane_runner', Path(__file__).with_name('run-play-lane-checks.py'))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class ManifestSelectionTests(unittest.TestCase):
    def test_default_matches_canonical_checker_and_accepts_current_inputs(self):
        checker = (runner.ROOT / 'scripts/check-play-release-contracts.cjs').read_text()
        destination = re.search(r"const destination = '([^']+)'", checker).group(1)
        self.assertEqual(runner.MANIFEST, runner.ROOT / destination)
        with patch.object(runner.subprocess, 'run') as execute:
            manifest = runner.checked_manifest()
        self.assertEqual(manifest['status'], 'LOCAL_REVIEW_ONLY')
        execute.assert_not_called()

    def test_superseded_manifest_remains_rejected(self):
        old = runner.ROOT / 'docs/audit/play-production-readiness-final/play-remediation-manifest.json'
        with patch.object(runner, 'MANIFEST', old), \
                patch.object(runner.subprocess, 'run') as execute, \
                self.assertRaisesRegex(ValueError, 'Stale local review manifest'):
            runner.checked_manifest()
        execute.assert_not_called()

    def test_stale_hash_and_invalid_deployment_status_fail_closed(self):
        original = json.loads(runner.MANIFEST.read_text())
        with tempfile.TemporaryDirectory(prefix='medveda-manifest-', dir='/tmp') as directory:
            target = Path(directory) / 'manifest.json'
            for mutation, message in [
                (lambda m: m['input_sha256'].update({'supabase/config.toml': '0' * 64}), 'Stale local review manifest'),
                (lambda m: m.update(status='DEPLOYED'), 'Invalid local review manifest'),
                (lambda m: m.update(hosted_deployment_performed=True), 'Invalid local review manifest'),
            ]:
                manifest = json.loads(json.dumps(original))
                mutation(manifest)
                target.write_text(json.dumps(manifest))
                with patch.object(runner, 'MANIFEST', target), \
                        patch.object(runner.subprocess, 'run') as execute, \
                        self.assertRaisesRegex(ValueError, message):
                    runner.checked_manifest()
                execute.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
