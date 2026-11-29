#!/usr/bin/env python3
"""Pinned candidate contract and real PowerShell transactions with offline fake gh.

No GitHub requests, Minecraft process or actual executable payloads are used.
CI Windows requires both the native script and its sibling artifact installer.
"""
from pathlib import Path
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / 'tools/install-music-candidate.ps1').read_text(encoding='utf-8')
HASH = '2788a7ac260bc27caf2dd24366910a27e65f4c4d2283ce95a7c466c77c24163d'
COMMIT = '2a3da6ee0a39ecebbcebf337c7ddbdfb12a8aef8'
RUN = '46232847035'
ARTIFACT = '15299185748'
# The function shadows gh in the child PowerShell process only. It never calls a
# real gh executable and sets LASTEXITCODE exactly like a native invocation.
HARNESS = r'''
$ErrorActionPreference = 'Stop'
function gh {
    $global:LASTEXITCODE = 0
    if ($env:GV_CASE -like 'offline*') { throw 'Offline path called gh' }
    switch ($args[0]) {
        'auth' {
            if ($env:GV_CASE -eq 'auth') { $global:LASTEXITCODE = 1 }
        }
        'api' { Get-Content -LiteralPath (Join-Path $env:GV_WORK 'artifact.json') -Raw }
        'run' {
            if ($args[1] -eq 'view') {
                if ($env:GV_CASE -eq 'apierror') { $global:LASTEXITCODE = 1; return 'not json' }
                Get-Content -LiteralPath (Join-Path $env:GV_WORK 'run.json') -Raw
            } elseif ($args[1] -eq 'download') {
                if ($env:GV_CASE -eq 'download') { $global:LASTEXITCODE = 1; return }
                $target = $args[[Array]::IndexOf($args, '--dir') + 1]
                New-Item -ItemType Directory -Path $target | Out-Null
                Copy-Item -LiteralPath (Join-Path $env:GV_WORK 'gripeverde-0.401.0.jar') -Destination $target
                if ($env:GV_CASE -eq 'duplicate') {
                    Copy-Item -LiteralPath (Join-Path $env:GV_WORK 'gripeverde-0.401.0.jar') -Destination (Join-Path $target 'extra.jar')
                }
            } else { throw 'Unexpected gh run command' }
        }
        default { throw 'Unexpected gh command' }
    }
}
try {
    $arguments = @{ Mods = (Join-Path $env:GV_WORK 'mods') }
    if ($env:GV_CASE -like 'offline*') { $arguments.ArtifactZip = Join-Path $env:GV_WORK 'manual.zip' }
    & (Join-Path $env:GV_WORK 'install-music-candidate.ps1') @arguments
} catch {
    Write-Error $_ -ErrorAction Continue
    exit 1
}
'''


class CandidateContract(unittest.TestCase):
    def test_pins_match_documented_verified_candidate(self):
        doc = (ROOT / 'docs/CANDIDATA_PUBLICA.md').read_text(encoding='utf-8')
        for value in (HASH, COMMIT, RUN, ARTIFACT, '157400050'):
            self.assertIn(value, SCRIPT)
            self.assertIn(value, doc)
        self.assertNotIn('releases/latest', SCRIPT)
        self.assertNotIn('gh auth token', SCRIPT)
        self.assertNotIn('Invoke-Expression', SCRIPT)
        self.assertIn("$PSScriptRoot 'install-artifact.ps1'", SCRIPT)

    def test_checks_precede_install_and_cleanup_is_finally(self):
        install = SCRIPT.index('& $installer -ArtifactZip')
        for token in ('$build.headSha -ne $commit', "$build.conclusion -ne 'success'",
                      '$artifact.expired -ne $false', '$artifact.workflow_run.id -ne $run',
                      '$jars.Count -ne 1', '$jar.Length -ne $expectedSize',
                      'Algorithm SHA256).Hash -ne $expectedHash'):
            self.assertLess(SCRIPT.index(token), install)
        self.assertIn('} finally {', SCRIPT)
        self.assertGreater(SCRIPT.index('Remove-Item -LiteralPath $temp'), install)


class PowerShellTransactions(unittest.TestCase):
    def test_online_offline_and_rejected_candidates(self):
        hosts = list(dict.fromkeys(p for name in ('pwsh', 'powershell') if (p := shutil.which(name))))
        if not hosts:
            if '--require-powershell' in sys.argv:
                self.fail('PowerShell required; script was not executed')
            self.skipTest('PowerShell unavailable; Windows CI executes transaction fixtures')
        for host in hosts:
            for case in ('online', 'offline', 'offlinehash', 'hash', 'size', 'failedbuild',
                         'commit', 'expired', 'artifact', 'wrongrun', 'auth', 'apierror', 'download', 'duplicate'):
                with self.subTest(host=host, case=case), tempfile.TemporaryDirectory(prefix='gv candidate 100% ') as tmp:
                    work = Path(tmp)
                    mods = work / 'mods'
                    mods.mkdir()
                    # Same-name replacement, previous version, unrelated mods and
                    # non-versioned backups must all be handled independently.
                    old = mods / 'gripeverde-0.401.0.jar'
                    old.write_bytes(b'old same-name jar')
                    previous = mods / 'gripeverde-0.400.0.jar'
                    previous.write_bytes(b'previous version')
                    preserved = ('darkesthoursFymserveron-1.0.0.jar', 'ceda-dispatch.jar',
                                 'gripeverde-backup.jar', 'notes.txt')
                    for name in preserved:
                        (mods / name).write_bytes(name.encode())
                    buffer = io.BytesIO()
                    with zipfile.ZipFile(buffer, 'w') as jar:
                        jar.writestr('META-INF/mods.toml', 'modId="gripeverde"\nversion="0.401.0"\n')
                        jar.writestr('META-INF/MANIFEST.MF', 'Manifest-Version: 1.0\nImplementation-Version: 0.401.0\n')
                    payload = buffer.getvalue()
                    fixture = work / old.name
                    fixture.write_bytes(payload)
                    digest = hashlib.sha256(payload).hexdigest()
                    # Only the fixture's size/hash are substituted, never the
                    # production pin, run/commit checks or installer behavior.
                    source = SCRIPT.replace('157400050L', str(len(payload)) + 'L').replace(HASH, digest)
                    if case in ('hash', 'offlinehash'):
                        source = source.replace(digest, '0' * 64)
                    if case == 'size':
                        source = source.replace(str(len(payload)) + 'L', str(len(payload) + 1) + 'L')
                    (work / 'install-music-candidate.ps1').write_text(source, encoding='utf-8-sig')
                    shutil.copyfile(ROOT / 'tools/install-artifact.ps1', work / 'install-artifact.ps1')
                    (work / 'harness.ps1').write_text(HARNESS, encoding='utf-8-sig')
                    with zipfile.ZipFile(work / 'manual.zip', 'w') as archive:
                        archive.write(fixture, fixture.name)
                    build = dict(headSha=COMMIT, status='completed', conclusion='success')
                    artifact = dict(id=int(ARTIFACT), name='GripeVerde-jar', expired=False,
                                    workflow_run=dict(id=int(RUN)))
                    if case == 'failedbuild':
                        build['conclusion'] = 'failure'
                    if case == 'commit':
                        build['headSha'] = '0' * 40
                    if case == 'expired':
                        artifact['expired'] = True
                    if case == 'artifact':
                        artifact['id'] = 1
                    if case == 'wrongrun':
                        artifact['workflow_run']['id'] = 1
                    (work / 'run.json').write_text(json.dumps(build))
                    (work / 'artifact.json').write_text(json.dumps(artifact))
                    # GitHub's pwsh job exports its PSModulePath to Python. A
                    # .NET Framework PowerShell 5.1 child must discover its own
                    # modules, not import PowerShell 7's Archive/Utility modules.
                    env = {key: value for key, value in os.environ.items() if key.lower() != 'psmodulepath'}
                    env.update(GV_WORK=tmp, GV_CASE=case, TEMP=tmp, TMP=tmp)
                    result = subprocess.run([host, '-NoProfile', '-ExecutionPolicy', 'Bypass',
                                             '-File', str(work / 'harness.ps1')],
                                            env=env,
                                            text=True, capture_output=True, timeout=45)
                    success = case in ('online', 'offline')
                    if (result.returncode == 0) != success:
                        detail = (Path(host).name + '/' + case + ': ' + result.stdout + '\n' + result.stderr)[-5500:]
                        escaped = detail.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
                        print('::error title=Candidate installer transaction::' + escaped, flush=True)
                    self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
                    if not success:
                        reason = {'offlinehash': 'SHA-256', 'hash': 'SHA-256', 'size': 'tamano',
                                  'failedbuild': 'build no coincide', 'commit': 'build no coincide',
                                  'expired': 'artefacto no coincide', 'artifact': 'artefacto no coincide',
                                  'wrongrun': 'artefacto no coincide', 'auth': 'sesion',
                                  'apierror': 'consultar la build', 'download': 'Fallo la descarga',
                                  'duplicate': 'unico JAR'}[case]
                        # Error formatters may wrap a sentence across lines.
                        message = ' '.join((result.stdout + result.stderr).split()).lower()
                        self.assertIn(reason.lower(), message, result.stdout + result.stderr)
                    self.assertEqual(old.read_bytes(), payload if success else b'old same-name jar')
                    self.assertEqual(previous.exists(), not success)
                    for name in preserved:
                        self.assertEqual((mods / name).read_bytes(), name.encode())
                    self.assertFalse(list(mods.glob('.gripeverde-*')))
                    self.assertFalse(list(work.glob('gripeverde-candidate-*')))


class AnnotatedResult(unittest.TextTestResult):
    @staticmethod
    def annotate(test, err):
        detail = (str(test) + '\n' + ''.join(traceback.format_exception(*err)))[-6000:]
        escaped = detail.replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
        print('::error title=Candidate installer fixture::' + escaped, flush=True)

    def addError(self, test, err):
        super().addError(test, err)
        self.annotate(test, err)

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.annotate(test, err)

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err:
            self.annotate(subtest, err)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-powershell'],
                  testRunner=unittest.TextTestRunner(resultclass=AnnotatedResult))
