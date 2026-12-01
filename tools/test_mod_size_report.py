#!/usr/bin/env python3
"""Size-report checks with tiny ZIP fixtures; not native runtime benchmarks."""
from pathlib import Path
import json
import tempfile
import unittest
import zipfile
from report_mod_size import inspect


class SizeReport(unittest.TestCase):
    def make_jar(self, path, stale=False, mismatch=False):
        prefix = 'gripeverde/music-runtime/'
        payload = b'compressed fixture'
        report = dict(upstream_bytes=100, packaged_bytes=30,
                      archives=[dict(name='ffmpeg.zip', packaged_bytes=1 if mismatch else len(payload))])
        with zipfile.ZipFile(path, 'w') as jar:
            jar.writestr(prefix + 'compression-report.json', json.dumps(report))
            jar.writestr(prefix + 'ffmpeg.zip.xz', payload)
            if stale:
                jar.writestr(prefix + 'ffmpeg.zip', b'obsolete duplicated payload')

    def test_actual_jar_byte_count_and_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            jar = Path(temp) / 'mod.jar'
            self.make_jar(jar)
            result = inspect(jar)
            self.assertEqual(result['jar_bytes'], jar.stat().st_size)
            self.assertEqual(len(result['sha256']), 64)
            self.assertEqual(result['packaged_bytes'], 30)

    def test_rejects_stale_upstream_zip(self):
        with tempfile.TemporaryDirectory() as temp:
            jar = Path(temp) / 'mod.jar'
            self.make_jar(jar, stale=True)
            with self.assertRaisesRegex(ValueError, 'retained'):
                inspect(jar)

    def test_rejects_misreported_payload_size(self):
        with tempfile.TemporaryDirectory() as temp:
            jar = Path(temp) / 'mod.jar'
            self.make_jar(jar, mismatch=True)
            with self.assertRaisesRegex(ValueError, 'does not match'):
                inspect(jar)


if __name__ == '__main__':
    unittest.main()
