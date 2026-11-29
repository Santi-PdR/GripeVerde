#!/usr/bin/env python3
"""Source-level transaction guards; does not execute PowerShell/Windows IO."""
from pathlib import Path
import unittest

SCRIPT = (Path(__file__).resolve().parents[1] / 'tools/install-artifact.ps1').read_text()


class ArtifactInstallerSafety(unittest.TestCase):
    def test_stage_and_hash_before_replace(self):
        tokens = ['Copy-Item -LiteralPath $jar.FullName -Destination $staged',
                  'if ($stagedHash -ne $hash)',
                  'Move-Item -LiteralPath $staged -Destination $destination -Force',
                  'if ($installedHash -ne $hash)',
                  "Get-ChildItem -LiteralPath $Mods -File -Filter 'gripeverde-*.jar'",
                  'Remove-Item -LiteralPath $old.FullName -Force']
        positions = [SCRIPT.index(token) for token in tokens]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('Where-Object { $_.Name -match $pattern -and $_.Name -ne $jar.Name }', SCRIPT)
        self.assertNotIn('$_.FullName -ne $destination', SCRIPT)
        self.assertNotIn('Copy-Item -LiteralPath $jar.FullName -Destination $destination', SCRIPT)

    def test_identity_checks_precede_staging(self):
        stage = SCRIPT.index('Copy-Item -LiteralPath $jar.FullName')
        for token in ('^[0-9a-fA-F]{64}$', 'if ($candidates.Count -gt 1)',
                      'if ($hash -ne $expected)', 'modId\\s*=\\s*"gripeverde"',
                      'Implementation-Version:', 'Fail "mods.toml no declara la version'):
            self.assertLess(SCRIPT.index(token), stage)
        self.assertNotIn("0.173.0", SCRIPT)

    def test_temp_is_same_volume_not_a_jar_and_cleaned(self):
        self.assertIn("$staged = Join-Path $Mods ('.gripeverde-stage-'", SCRIPT)
        self.assertIn("+ '.tmp')", SCRIPT)
        self.assertGreater(SCRIPT.rindex('Remove-Item -LiteralPath $staged'), SCRIPT.rindex('} finally {'))
        self.assertIn("D:\\Minecraft\\SKLauncher\\sklauncher-data-v4\\instances\\test-1\\mods", SCRIPT)


if __name__ == '__main__':
    unittest.main()
