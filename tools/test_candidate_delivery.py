#!/usr/bin/env python3
"""Test the manual-only prerelease delivery guards without network/publication."""
import copy
import json
from pathlib import Path
import subprocess
import textwrap
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / '.github/workflows/build.yml').read_text()
VERIFY = textwrap.dedent(WORKFLOW.split("python3 - <<'PYVERIFY'\n", 1)[1].split('          PYVERIFY', 1)[0])
SHA = '87f1d97a7003a7969754e22b46ee8fea58b69d09'


class CandidateDelivery(unittest.TestCase):
    def verify(self, run=None, artifact=None):
        run = run or {'status': 'completed', 'conclusion': 'success', 'head_sha': SHA}
        artifact = artifact or {'expired': False, 'name': 'GripeVerde-jar',
                               'workflow_run': {'id': 46315703190, 'head_sha': SHA}}
        with patch.dict('os.environ', {'GH_REPO': 'Santi-PdR/GripeVerde'}), patch(
                'subprocess.check_output', side_effect=[json.dumps(run).encode(), json.dumps(artifact).encode()]):
            exec(compile(VERIFY, '<workflow-guard>', 'exec'), {})

    def test_approved_build(self):
        self.verify()

    def test_failed_pending_and_foreign_commit_rejected(self):
        approved = {'status': 'completed', 'conclusion': 'success', 'head_sha': SHA}
        for key, value in [('status', 'in_progress'), ('conclusion', 'failure'), ('head_sha', 'different')]:
            run = dict(approved, **{key: value})
            with self.subTest(key=key), self.assertRaises(SystemExit):
                self.verify(run=run)

    def test_expired_or_foreign_artifact_rejected(self):
        approved = {'expired': False, 'name': 'GripeVerde-jar',
                    'workflow_run': {'id': 46315703190, 'head_sha': SHA}}
        for key, value in [('expired', True), ('name', 'other'), ('id', 1), ('head_sha', 'different')]:
            artifact = copy.deepcopy(approved)
            if key in ('id', 'head_sha'):
                artifact['workflow_run'][key] = value
            else:
                artifact[key] = value
            with self.subTest(key=key), self.assertRaises(SystemExit):
                self.verify(artifact=artifact)

    def test_manual_opt_in_only_and_not_stable(self):
        job = WORKFLOW.split('  deliver-verified-candidate:', 1)[1]
        self.assertIn("github.event_name == 'workflow_dispatch' && inputs.deliver_verified_candidate == true && inputs.publish_release != true", job)
        self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/arena/48be547c-gripeverde' && startsWith(github.event.head_commit.message, '[deliver verified candidate 87f1d97]')", job)
        self.assertIn("not release['prerelease'] or release['draft']", job)
        self.assertIn('gh release upload candidate-87f1d97', job)
        self.assertIn('refusing to overwrite it', job)
        self.assertNotIn('--clobber', job)
        self.assertNotIn('gh release delete', job)
        self.assertIn('jar.stat().st_size != 157429092', job)
        self.assertIn('822d700e500184e51c3a9304b67a35b681ace706885c5a2771e5f8c997092672', job)
        self.assertIn('github-token: ${{ github.token }}', job)
        self.assertIn('run-id: 46315703190', job)

    def test_publication_shell_and_python_syntax(self):
        for block in WORKFLOW.split("python3 - <<'PYVERIFY'\n")[1:]:
            compile(textwrap.dedent(block.split('          PYVERIFY')[0]), '<verification>', 'exec')
        script = WORKFLOW.split('      - name: Publish standalone JAR as prerelease without replacing stable\n        run: |\n', 1)[1]
        subprocess.run(['bash', '-n'], input=textwrap.dedent(script), text=True, check=True)


if __name__ == '__main__':
    unittest.main()
