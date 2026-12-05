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
SHA = 'cdb26498d7dc06d13c3da66018decf5ef64affc2'


class CandidateDelivery(unittest.TestCase):
    def verify(self, run=None, artifact=None):
        run = run or {'status': 'completed', 'conclusion': 'success', 'head_sha': SHA}
        artifact = artifact or {'expired': False, 'name': 'GripeVerde-jar',
                               'workflow_run': {'id': 46781523939, 'head_sha': SHA}}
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
                    'workflow_run': {'id': 46781523939, 'head_sha': SHA}}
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
        self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/arena/48be547c-gripeverde' && startsWith(github.event.head_commit.message, '[deliver verified candidate cdb2649]')", job)
        self.assertIn("not release['prerelease'] or release['draft']", job)
        self.assertIn('gh release upload candidate-cdb2649', job)
        self.assertIn('refusing to overwrite it', job)
        self.assertNotIn('--clobber', job)
        self.assertNotIn('gh release delete', job)
        self.assertIn('jar.stat().st_size != 118632728', job)
        self.assertIn('4b65ba8b0b7e1b4d87d0a28ee95e07addf66c6c6292a99f692326fb28db6d1da', job)
        self.assertIn('github-token: ${{ github.token }}', job)
        self.assertIn('run-id: 46781523939', job)

    def test_explicit_delivery_reuses_build_instead_of_recompiling(self):
        for name in ('build', 'candidate-installer-windows'):
            job = WORKFLOW.split('  ' + name + ':', 1)[1].split('    runs-on:', 1)[0]
            self.assertIn('inputs.deliver_verified_candidate != true', job)
            self.assertIn("!(github.event_name == 'push' && github.ref == 'refs/heads/arena/48be547c-gripeverde' && startsWith(github.event.head_commit.message, '[deliver verified candidate cdb2649]'))", job)

    def test_current_delivery_requires_tested_build_and_explicit_branch_opt_in(self):
        job = WORKFLOW.split('  deliver-current-candidate:', 1)[1].split('  deliver-verified-candidate:', 1)[0]
        self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/arena/48be547c-gripeverde'", job)
        self.assertIn("startsWith(github.event.head_commit.message, '[build candidate jar]')", job)
        self.assertIn('needs: [build, embedded-runtime-windows, candidate-installer-windows]', job)
        self.assertIn('name: GripeVerde-jar', job)
        self.assertIn('TAG="candidate-${GITHUB_SHA:0:12}"', job)
        self.assertIn('--target "$GITHUB_SHA" --prerelease --latest=false', job)
        self.assertIn('archive.testzip()', job)
        self.assertIn("hashlib.file_digest(source, 'sha256')", job)
        for unsafe in ('--clobber', 'release delete', 'git push', './gradlew'):
            self.assertNotIn(unsafe, job)
        script = textwrap.dedent(job.split('        run: |\n', 1)[1])
        subprocess.run(['bash', '-n'], input=script, text=True, check=True)
        compile(script.split("python3 - <<'PYCURRENT'\n", 1)[1].split('\nPYCURRENT', 1)[0], '<current-delivery>', 'exec')

    def test_publication_shell_and_python_syntax(self):
        for block in WORKFLOW.split("python3 - <<'PYVERIFY'\n")[1:]:
            compile(textwrap.dedent(block.split('          PYVERIFY')[0]), '<verification>', 'exec')
        script = WORKFLOW.split('      - name: Publish standalone JAR as prerelease without replacing stable\n        run: |\n', 1)[1]
        subprocess.run(['bash', '-n'], input=textwrap.dedent(script), text=True, check=True)


if __name__ == '__main__':
    unittest.main()
